from app import app
# ATUALIZADO: Importando Usuario, Mesa e o gerador de senhas
from models import db, Insumo, Produto, FichaTecnica, Usuario, Mesa
from werkzeug.security import generate_password_hash

with app.app_context():
    # ATENÇÃO: Isso apaga o banco atual e recria do zero
    db.drop_all()
    db.create_all()

    # ==========================================
    # PARTE NOVA: CRIANDO LOGIN E MESAS
    # ==========================================
    # 1. CRIANDO O SEU LOGIN DE DONO (ADMIN BOCA LOUCA)
    admin_senha_criptografada = generate_password_hash('bocalouca123')
    admin = Usuario(username='admin', password_hash=admin_senha_criptografada, role='admin')
    db.session.add(admin)

    # 2. CRIANDO AS MESAS DO SALÃO (1 a 10)
    mesas = [Mesa(numero=i) for i in range(1, 11)]
    db.session.add_all(mesas)
    
    db.session.commit()
    print("✅ Login Admin criado (Usuário: admin / Senha: bocalouca123) e Mesas geradas!")

    # ==========================================
    # 1. INSUMOS (O QUE VOCÊ COMPRA)
    # ==========================================
    # Pães e Carnes
    pao = Insumo(nome='Pão Brioche', quantidade_estoque=100, unidade='un')
    blend = Insumo(nome='Blend Bovino Artesanal', quantidade_estoque=10000, unidade='g') 
    burg_ind = Insumo(nome='Hambúrguer Industrializado', quantidade_estoque=5000, unidade='g')
    
    # Frios e Queijos
    cheddar = Insumo(nome='Creme de Cheddar', quantidade_estoque=3000, unidade='g') # 1 dose = 30g
    bacon_fatia = Insumo(nome='Bacon em Fatias', quantidade_estoque=100, unidade='un')
    bacon_cubo = Insumo(nome='Bacon em Cubos', quantidade_estoque=2000, unidade='g')
    mussa_empanada = Insumo(nome='Mussarela Empanada', quantidade_estoque=50, unidade='un')
    
    # Molhos e Complementos
    maionese = Insumo(nome='Maionese da Casa', quantidade_estoque=2000, unidade='g')
    barbecue = Insumo(nome='Barbecue', quantidade_estoque=2000, unidade='g')
    picles = Insumo(nome='Picles (Fatias)', quantidade_estoque=500, unidade='un')
    tomate = Insumo(nome='Tomate (Fatias)', quantidade_estoque=100, unidade='un')
    alface = Insumo(nome='Alface Americana (Folha)', quantidade_estoque=100, unidade='un')
    cebola_caram = Insumo(nome='Cebola Caramelizada', quantidade_estoque=1000, unidade='g') # 1 colher = 20g
    
    # Batata e Embalagens
    batata = Insumo(nome='Batata Palito', quantidade_estoque=15000, unidade='g')
    emb_lanche = Insumo(nome='Embalagem Lanche', quantidade_estoque=200, unidade='un')
    emb_batata = Insumo(nome='Embalagem Batata', quantidade_estoque=200, unidade='un')

    db.session.add_all([pao, blend, burg_ind, cheddar, bacon_fatia, bacon_cubo, mussa_empanada, 
                        maionese, barbecue, picles, tomate, alface, cebola_caram, batata, emb_lanche, emb_batata])
    db.session.commit()

    # ==========================================
    # 2. PRODUTOS (CARDÁPIO)
    # ==========================================
    loucura_classica = Produto(nome='Loucura Clássica', preco=25.00)
    x_doido = Produto(nome='X-Doido', preco=22.00)
    triplo_transtorno = Produto(nome='Triplo Transtorno', preco=38.00)
    x_surto_bacon = Produto(nome='X-Surto Bacon', preco=32.00)
    king_insano = Produto(nome='King Insano', preco=42.00)
    cheddar_insano = Produto(nome='Cheddar Insano', preco=28.00)
    
    frita_ind = Produto(nome='Fritas Psicóticas Individual (300g)', preco=15.00)
    frita_fam = Produto(nome='Fritas Psicóticas Família (400g)', preco=20.00)
    frita_lobo = Produto(nome='Fritas Lobotômicas', preco=28.00)

    db.session.add_all([loucura_classica, x_doido, triplo_transtorno, x_surto_bacon, king_insano, cheddar_insano, frita_ind, frita_fam, frita_lobo])
    db.session.commit()

    # ==========================================
    # 3. FICHA DE MONTAGEM (BAIXA DE ESTOQUE)
    # ==========================================
    fichas = [
        # --- LOUCURA CLÁSSICA ---
        FichaTecnica(produto_id=loucura_classica.id, insumo_id=pao.id, quantidade_usada=1),
        FichaTecnica(produto_id=loucura_classica.id, insumo_id=blend.id, quantidade_usada=100),
        FichaTecnica(produto_id=loucura_classica.id, insumo_id=cheddar.id, quantidade_usada=30), # 1 dose
        FichaTecnica(produto_id=loucura_classica.id, insumo_id=picles.id, quantidade_usada=4), # 4 fatias
        FichaTecnica(produto_id=loucura_classica.id, insumo_id=maionese.id, quantidade_usada=30),
        FichaTecnica(produto_id=loucura_classica.id, insumo_id=emb_lanche.id, quantidade_usada=1),

        # --- X - DOIDO ---
        FichaTecnica(produto_id=x_doido.id, insumo_id=pao.id, quantidade_usada=1),
        FichaTecnica(produto_id=x_doido.id, insumo_id=burg_ind.id, quantidade_usada=56),
        FichaTecnica(produto_id=x_doido.id, insumo_id=cheddar.id, quantidade_usada=30),
        FichaTecnica(produto_id=x_doido.id, insumo_id=picles.id, quantidade_usada=4),
        FichaTecnica(produto_id=x_doido.id, insumo_id=barbecue.id, quantidade_usada=30),
        FichaTecnica(produto_id=x_doido.id, insumo_id=maionese.id, quantidade_usada=30),
        FichaTecnica(produto_id=x_doido.id, insumo_id=emb_lanche.id, quantidade_usada=1),

        # --- TRIPLO TRANSTORNO ---
        FichaTecnica(produto_id=triplo_transtorno.id, insumo_id=pao.id, quantidade_usada=1),
        FichaTecnica(produto_id=triplo_transtorno.id, insumo_id=maionese.id, quantidade_usada=30),
        FichaTecnica(produto_id=triplo_transtorno.id, insumo_id=blend.id, quantidade_usada=300), # 3 blends de 100g
        FichaTecnica(produto_id=triplo_transtorno.id, insumo_id=cheddar.id, quantidade_usada=90), # 3 doses
        FichaTecnica(produto_id=triplo_transtorno.id, insumo_id=bacon_fatia.id, quantidade_usada=1),
        FichaTecnica(produto_id=triplo_transtorno.id, insumo_id=emb_lanche.id, quantidade_usada=1),

        # --- X - SURTO BACON ---
        FichaTecnica(produto_id=x_surto_bacon.id, insumo_id=pao.id, quantidade_usada=1),
        FichaTecnica(produto_id=x_surto_bacon.id, insumo_id=blend.id, quantidade_usada=200), # 2 blends
        FichaTecnica(produto_id=x_surto_bacon.id, insumo_id=cheddar.id, quantidade_usada=60), # 2 doses
        FichaTecnica(produto_id=x_surto_bacon.id, insumo_id=bacon_fatia.id, quantidade_usada=2), # 2 fatias
        FichaTecnica(produto_id=x_surto_bacon.id, insumo_id=barbecue.id, quantidade_usada=30),
        FichaTecnica(produto_id=x_surto_bacon.id, insumo_id=emb_lanche.id, quantidade_usada=1),

        # --- KING INSANO ---
        FichaTecnica(produto_id=king_insano.id, insumo_id=pao.id, quantidade_usada=1),
        FichaTecnica(produto_id=king_insano.id, insumo_id=maionese.id, quantidade_usada=30),
        FichaTecnica(produto_id=king_insano.id, insumo_id=alface.id, quantidade_usada=1),
        FichaTecnica(produto_id=king_insano.id, insumo_id=tomate.id, quantidade_usada=1),
        FichaTecnica(produto_id=king_insano.id, insumo_id=mussa_empanada.id, quantidade_usada=1),
        FichaTecnica(produto_id=king_insano.id, insumo_id=blend.id, quantidade_usada=200),
        FichaTecnica(produto_id=king_insano.id, insumo_id=cheddar.id, quantidade_usada=30),
        FichaTecnica(produto_id=king_insano.id, insumo_id=picles.id, quantidade_usada=4),
        FichaTecnica(produto_id=king_insano.id, insumo_id=emb_lanche.id, quantidade_usada=1),

        # --- CHEDDAR INSANO ---
        FichaTecnica(produto_id=cheddar_insano.id, insumo_id=pao.id, quantidade_usada=1),
        FichaTecnica(produto_id=cheddar_insano.id, insumo_id=cheddar.id, quantidade_usada=60), # 2 doses (uma na base, uma na coroa)
        FichaTecnica(produto_id=cheddar_insano.id, insumo_id=blend.id, quantidade_usada=100),
        FichaTecnica(produto_id=cheddar_insano.id, insumo_id=cebola_caram.id, quantidade_usada=20), # 1 colher
        FichaTecnica(produto_id=cheddar_insano.id, insumo_id=emb_lanche.id, quantidade_usada=1),

        # --- BATATAS ---
        FichaTecnica(produto_id=frita_ind.id, insumo_id=batata.id, quantidade_usada=300),
        FichaTecnica(produto_id=frita_ind.id, insumo_id=emb_batata.id, quantidade_usada=1),
        
        FichaTecnica(produto_id=frita_fam.id, insumo_id=batata.id, quantidade_usada=400),
        FichaTecnica(produto_id=frita_fam.id, insumo_id=emb_batata.id, quantidade_usada=1),

        FichaTecnica(produto_id=frita_lobo.id, insumo_id=batata.id, quantidade_usada=400),
        FichaTecnica(produto_id=frita_lobo.id, insumo_id=cheddar.id, quantidade_usada=90), # 3 doses de creme
        FichaTecnica(produto_id=frita_lobo.id, insumo_id=bacon_cubo.id, quantidade_usada=50),
        FichaTecnica(produto_id=frita_lobo.id, insumo_id=emb_batata.id, quantidade_usada=1),
    ]

    db.session.add_all(fichas)
    db.session.commit()
    print("✅ Banco de dados do Boca Louca atualizado com o NOVO CARDÁPIO!")