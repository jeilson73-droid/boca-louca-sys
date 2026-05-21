from flask import Blueprint, request, jsonify, render_template, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import check_password_hash, generate_password_hash
from collections import Counter 
from models import db, Insumo, Produto, Pedido, Desperdicio, Usuario, Mesa, Kardex, FichaTecnica

bp = Blueprint('main', __name__)

# --- ROTAS DE AUTENTICAÇÃO E CADASTRO ---
@bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = Usuario.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            if user.role == 'admin':
                return redirect(url_for('main.pdv'))
            return redirect(url_for('main.cardapio'))
            
        flash('Usuário ou senha incorretos.')
    return render_template('login.html')

@bp.route('/cadastro', methods=['GET', 'POST'])
def cadastro():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if Usuario.query.filter_by(username=username).first():
            flash('Esse nome de usuário já existe. Escolha outro.')
            return redirect(url_for('main.cadastro'))
            
        senha_criptografada = generate_password_hash(password)
        novo_cliente = Usuario(username=username, password_hash=senha_criptografada, role='cliente')
        db.session.add(novo_cliente)
        db.session.commit()
        
        flash('Conta criada com sucesso! Faça o login para pedir.')
        return redirect(url_for('main.login'))
        
    return render_template('cadastro.html')

@bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('main.login'))

# --- ROTAS PÚBLICAS (CLIENTES) ---
@bp.route('/cardapio')
def cardapio():
    produtos = Produto.query.all()
    mesas = Mesa.query.all() 
    
    for p in produtos:
        p.esgotado = False
        for item in p.ingredientes:
            if item.insumo.quantidade_estoque < item.quantidade_usada:
                p.esgotado = True
                break
                
    return render_template('cardapio.html', produtos=produtos, mesas=mesas)

# --- ROTAS PROTEGIDAS (ADMIN BOCA LOUCA) ---

@bp.route('/')
@login_required
def pdv():
    if current_user.role != 'admin':
        return redirect(url_for('main.cardapio'))
    
    produtos = Produto.query.all()
    mesas = Mesa.query.all()
    
    for p in produtos:
        p.esgotado = False
        for item in p.ingredientes:
            if item.insumo.quantidade_estoque < item.quantidade_usada:
                p.esgotado = True
                break
                
    return render_template('pdv.html', produtos=produtos, mesas=mesas)

@bp.route('/admin_cardapio')
@login_required
def admin_cardapio():
    if current_user.role != 'admin':
        return redirect(url_for('main.cardapio'))
    produtos = Produto.query.all()
    # ==========================================================
    # ATUALIZADO: Puxa os insumos para aparecerem na lista de escolha
    # ==========================================================
    insumos = Insumo.query.all()
    return render_template('admin_cardapio.html', produtos=produtos, insumos=insumos)

@bp.route('/pedidos')
@login_required
def pedidos():
    if current_user.role != 'admin':
        return redirect(url_for('main.cardapio'))
    
    lista_pedidos = Pedido.query.filter_by(status='Pendente').order_by(Pedido.id.desc()).all()
    return render_template('pedidos.html', pedidos=lista_pedidos)

@bp.route('/estoque')
@login_required
def estoque():
    if current_user.role != 'admin':
        return redirect(url_for('main.cardapio'))
    insumos = Insumo.query.all()
    movimentacoes = Kardex.query.order_by(Kardex.id.desc()).limit(50).all()
    return render_template('estoque.html', insumos=insumos, movimentacoes=movimentacoes)


# ==============================================================
# --- ROTAS DE API (LÓGICA INVISÍVEL DE DADOS) ---
# ==============================================================

@bp.route('/api/vender', methods=['POST'])
def registrar_venda():
    dados = request.get_json()
    produtos_ids = dados.get('produtos_ids', [])
    
    if not produtos_ids:
        return jsonify({"erro": "Carrinho vazio"}), 400

    necessidade_insumos = {}
    
    for prod_id in produtos_ids:
        produto = Produto.query.get(prod_id)
        if produto:
            for item in produto.ingredientes:
                insumo_id = item.insumo_id
                if insumo_id in necessidade_insumos:
                    necessidade_insumos[insumo_id] += item.quantidade_usada
                else:
                    necessidade_insumos[insumo_id] = item.quantidade_usada

    itens_faltando = []
    for insumo_id, qtd_necessaria in necessidade_insumos.items():
        insumo = Insumo.query.get(insumo_id)
        if insumo.quantidade_estoque < qtd_necessaria:
            faltam = qtd_necessaria - insumo.quantidade_estoque
            itens_faltando.append(f"{insumo.nome} (Faltam {faltam}{insumo.unidade})")

    if itens_faltando:
        mensagem = "🚫 Venda Bloqueada! Estoque insuficiente de: " + ", ".join(itens_faltando)
        return jsonify({"erro": mensagem}), 400

    nomes_dos_produtos = []
    for p_id in produtos_ids:
        prod = Produto.query.get(p_id)
        if prod:
            nomes_dos_produtos.append(prod.nome)
            
    contagem = Counter(nomes_dos_produtos)
    texto_comanda = " | ".join([f"{qtd}x {nome}" for nome, qtd in contagem.items()])

    user_id = current_user.id if current_user.is_authenticated else None
    
    novo_pedido = Pedido(
        canal=dados.get('canal', 'Proprio'), 
        tipo_pedido=dados.get('tipo', 'Delivery'),
        status='Pendente', 
        mesa_id=dados.get('mesa_id'),
        usuario_id=user_id,
        itens_resumo=texto_comanda,
        forma_pagamento=dados.get('forma_pagamento', 'Pagamento Físico'),
        endereco_entrega=dados.get('endereco_entrega') 
    )
    db.session.add(novo_pedido)
    db.session.flush() 
    
    if dados.get('mesa_id'):
        mesa = Mesa.query.get(dados.get('mesa_id'))
        if mesa:
            mesa.status = 'Ocupada'
            
    alertas = []
    
    for prod_id in produtos_ids:
        produto = Produto.query.get(prod_id)
        if produto:
            for item in produto.ingredientes:
                insumo = item.insumo
                insumo.quantidade_estoque -= item.quantidade_usada
                
                nova_mov = Kardex(
                    insumo_id=insumo.id,
                    quantidade_movimentada=-item.quantidade_usada,
                    tipo_movimento='Venda',
                    detalhes=f'Pedido #{novo_pedido.id}'
                )
                db.session.add(nova_mov)
                
                if insumo.quantidade_estoque <= insumo.estoque_minimo:
                    alertas.append(f"⚠️ Atenção: O estoque de {insumo.nome} está baixo ({insumo.quantidade_estoque} {insumo.unidade} restantes).")

    db.session.commit()
    return jsonify({"mensagem": "Venda registrada com sucesso!", "alertas": alertas}), 201


@bp.route('/api/perda', methods=['POST'])
def registrar_perda():
    dados = request.get_json()
    insumo = Insumo.query.get(dados['insumo_id'])
    
    if not insumo:
        return jsonify({"erro": "Insumo não encontrado"}), 404
        
    nova_perda = Desperdicio(
        insumo_id=insumo.id,
        quantidade=dados['quantidade'],
        motivo=dados['motivo']
    )
    db.session.add(nova_perda)
    
    insumo.quantidade_estoque -= float(dados['quantidade'])
    
    nova_mov = Kardex(
        insumo_id=insumo.id,
        quantidade_movimentada=-float(dados['quantidade']),
        tipo_movimento='Perda',
        detalhes=dados['motivo']
    )
    db.session.add(nova_mov)
    
    db.session.commit()
    return jsonify({"mensagem": "Perda registrada com sucesso!"}), 201


@bp.route('/api/ajustar_estoque', methods=['POST'])
def ajustar_estoque():
    dados = request.get_json()
    insumo = Insumo.query.get(dados['insumo_id'])
    
    if not insumo:
        return jsonify({"erro": "Insumo não encontrado"}), 404
        
    qtd_antiga = insumo.quantidade_estoque
    nova_qtd = float(dados['nova_quantidade'])
    diferenca = nova_qtd - qtd_antiga
    
    insumo.quantidade_estoque = nova_qtd
    
    nova_mov = Kardex(
        insumo_id=insumo.id,
        quantidade_movimentada=diferenca,
        tipo_movimento='Ajuste Manual',
        detalhes=f'Alterado de {qtd_antiga} para {nova_qtd}'
    )
    db.session.add(nova_mov)
    
    db.session.commit()
    return jsonify({"mensagem": f"Estoque de {insumo.nome} ajustado com sucesso!"}), 200

@bp.route('/api/concluir_pedido/<int:pedido_id>', methods=['POST'])
@login_required
def concluir_pedido(pedido_id):
    pedido = Pedido.query.get(pedido_id)
    if pedido:
        pedido.status = 'Concluído'
        
        if pedido.mesa_id:
            mesa = Mesa.query.get(pedido.mesa_id)
            if mesa:
                mesa.status = 'Livre'
                
        db.session.commit()
        return jsonify({"mensagem": "Pedido finalizado com sucesso!"}), 200
    return jsonify({"erro": "Pedido não encontrado"}), 404

@bp.route('/api/cancelar_pedido/<int:pedido_id>', methods=['POST'])
@login_required
def cancelar_pedido(pedido_id):
    pedido = Pedido.query.get(pedido_id)
    if not pedido:
        return jsonify({"erro": "Pedido não encontrado"}), 404
        
    if pedido.status != 'Pendente':
        return jsonify({"erro": "Apenas pedidos pendentes podem ser cancelados."}), 400

    if pedido.itens_resumo:
        itens = pedido.itens_resumo.split(" | ")
        for item in itens:
            try:
                qtd_str, nome_produto = item.split("x ", 1)
                qtd = int(qtd_str)
                produto = Produto.query.filter_by(nome=nome_produto).first()
                
                if produto:
                    for ingrediente in produto.ingredientes:
                        insumo = ingrediente.insumo
                        qtd_devolvida = ingrediente.quantidade_usada * qtd
                        insumo.quantidade_estoque += qtd_devolvida
                        
                        nova_mov = Kardex(
                            insumo_id=insumo.id,
                            quantidade_movimentada=qtd_devolvida,
                            tipo_movimento='Cancelamento',
                            detalhes=f'Estorno do Pedido #{pedido.id}'
                        )
                        db.session.add(nova_mov)
            except Exception as e:
                pass 

    pedido.status = 'Cancelado'
    
    if pedido.mesa_id:
        mesa = Mesa.query.get(pedido.mesa_id)
        if mesa:
            mesa.status = 'Livre'
            
    db.session.commit()
    return jsonify({"mensagem": "Pedido cancelado e estoque estornado com sucesso!"}), 200

@bp.route('/meus_pedidos')
@login_required
def meus_pedidos():
    if current_user.role == 'admin':
        return redirect(url_for('main.pdv'))
    
    lista_meus_pedidos = Pedido.query.filter_by(usuario_id=current_user.id).order_by(Pedido.id.desc()).all()
    return render_template('meus_pedidos.html', pedidos=lista_meus_pedidos)


# ==========================================================
# NOVAS ROTAS: Gerir a Ficha Técnica do Cardápio
# ==========================================================
@bp.route('/api/adicionar_ingrediente', methods=['POST'])
@login_required
def adicionar_ingrediente():
    if current_user.role != 'admin':
        return jsonify({"erro": "Acesso negado"}), 403
        
    dados = request.get_json()
    novo_ingrediente = FichaTecnica(
        produto_id=dados['produto_id'],
        insumo_id=dados['insumo_id'],
        quantidade_usada=float(dados['quantidade'])
    )
    db.session.add(novo_ingrediente)
    db.session.commit()
    return jsonify({"mensagem": "Ingrediente adicionado!"}), 201

@bp.route('/api/remover_ingrediente/<int:id>', methods=['POST'])
@login_required
def remover_ingrediente(id):
    if current_user.role != 'admin':
        return jsonify({"erro": "Acesso negado"}), 403
        
    ingrediente = FichaTecnica.query.get(id)
    if ingrediente:
        db.session.delete(ingrediente)
        db.session.commit()
        return jsonify({"mensagem": "Ingrediente removido com sucesso!"}), 200
    return jsonify({"erro": "Ingrediente não encontrado"}), 404