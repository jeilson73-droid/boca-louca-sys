from flask import Blueprint, request, jsonify, render_template, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import check_password_hash, generate_password_hash
from models import db, Insumo, Produto, Pedido, Desperdicio, Usuario, Mesa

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
    return render_template('cardapio.html', produtos=produtos)

# --- ROTAS PROTEGIDAS (ADMIN BOCA LOUCA) ---
@bp.route('/')
@login_required
def pdv():
    if current_user.role != 'admin':
        return redirect(url_for('main.cardapio'))
    produtos = Produto.query.all()
    mesas = Mesa.query.all()
    return render_template('pdv.html', produtos=produtos, mesas=mesas)

# A ROTA DE PEDIDOS QUE ESTAVA FALTANDO!
@bp.route('/pedidos')
@login_required
def pedidos():
    if current_user.role != 'admin':
        return redirect(url_for('main.cardapio'))
    # Busca os pedidos do mais novo para o mais antigo
    lista_pedidos = Pedido.query.order_by(Pedido.id.desc()).all()
    return render_template('pedidos.html', pedidos=lista_pedidos)

@bp.route('/estoque')
@login_required
def estoque():
    if current_user.role != 'admin':
        return redirect(url_for('main.cardapio'))
    insumos = Insumo.query.all()
    return render_template('estoque.html', insumos=insumos)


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

    user_id = current_user.id if current_user.is_authenticated else None
    
    novo_pedido = Pedido(
        canal=dados.get('canal', 'Proprio'), 
        tipo_pedido=dados.get('tipo', 'Delivery'),
        mesa_id=dados.get('mesa_id'),
        usuario_id=user_id
    )
    db.session.add(novo_pedido)
    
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
                
                if insumo.quantidade_estoque < 2000 and 'batata' in insumo.nome.lower():
                    alertas.append(f"Atenção: Estoque de {insumo.nome} está acabando!")

    db.session.commit()
    return jsonify({"mensagem": "Venda registrada e estoque atualizado!", "alertas": alertas}), 201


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
    
    insumo.quantidade_estoque -= dados['quantidade']
    db.session.commit()
    
    return jsonify({"mensagem": "Perda registrada com sucesso!"}), 201


@bp.route('/api/ajustar_estoque', methods=['POST'])
def ajustar_estoque():
    dados = request.get_json()
    insumo = Insumo.query.get(dados['insumo_id'])
    
    if not insumo:
        return jsonify({"erro": "Insumo não encontrado"}), 404
        
    insumo.quantidade_estoque = dados['nova_quantidade']
    db.session.commit()
    
    return jsonify({"mensagem": f"Estoque de {insumo.nome} ajustado com sucesso!"}), 200