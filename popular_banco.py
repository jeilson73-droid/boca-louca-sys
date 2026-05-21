from app import app
from models import db, Insumo, Produto, FichaTecnica

with app.app_context():
    # Verifica se já tem produtos cadastrados para não duplicar
    if Produto.query.count() == 0:
        
        # ==========================================
        # 1. ABASTECENDO O ESTOQUE (INSUMOS)
        # ==========================================
        pao = Insumo(nome="Pão Brioche", quantidade_estoque=150, unidade="un")
        carne = Insumo(nome="Blend Bovino 150g", quantidade_estoque=200, unidade="un")
        cheddar = Insumo(nome="Fatia de Cheddar", quantidade_estoque=400, unidade="fatias")
        bacon = Insumo(nome="Fatia de Bacon", quantidade_estoque=300, unidade="fatias")
        picles = Insumo(nome="Porção de Picles", quantidade_estoque=100, unidade="porções")
        molho = Insumo(nome="Molho da Casa", quantidade_estoque=150, unidade="porções")
        batata = Insumo(nome="Batata Palito", quantidade_estoque=15000, unidade="g") # 15kg
        
        db.session.add_all([pao, carne, cheddar, bacon, picles, molho, batata])
        db.session.commit() 

        # ==========================================
        # 2. CADASTRANDO O CARDÁPIO NO PDV
        # ==========================================
        boca_quente = Produto(nome="Burger Boca-Quente", preco=28.00)
        loucura = Produto(nome="Loucura Clássica", preco=25.00)
        x_doido = Produto(nome="X-Doido", preco=22.00)
        triplo = Produto(nome="Triplo Transtorno", preco=38.00)
        x_surto = Produto(nome="X-Surto Bacon", preco=32.00)
        king = Produto(nome="King Insano", preco=42.00)
        cheddar_insano = Produto(nome="Cheddar Insano", preco=28.00)
        
        fritas_indiv = Produto(nome="Fritas Psicóticas (Indiv)", preco=15.00)
        fritas_lobo = Produto(nome="Fritas Lobotômicas (Família)", preco=28.00)
        
        db.session.add_all([boca_quente, loucura, x_doido, triplo, x_surto, king, cheddar_insano, fritas_indiv, fritas_lobo])
        db.session.commit()

        # ==========================================
        # 3. CONSTRUINDO A FICHA TÉCNICA (O que gasta de estoque)
        # ==========================================
        receitas = [
            # Burger Boca-Quente
            FichaTecnica(produto_id=boca_quente.id, insumo_id=pao.id, quantidade_usada=1),
            FichaTecnica(produto_id=boca_quente.id, insumo_id=carne.id, quantidade_usada=1),
            FichaTecnica(produto_id=boca_quente.id, insumo_id=cheddar.id, quantidade_usada=2),
            FichaTecnica(produto_id=boca_quente.id, insumo_id=molho.id, quantidade_usada=1),

            # Loucura Clássica
            FichaTecnica(produto_id=loucura.id, insumo_id=pao.id, quantidade_usada=1),
            FichaTecnica(produto_id=loucura.id, insumo_id=carne.id, quantidade_usada=1),
            FichaTecnica(produto_id=loucura.id, insumo_id=cheddar.id, quantidade_usada=1),

            # Triplo Transtorno (3 carnes e 3 queijos!)
            FichaTecnica(produto_id=triplo.id, insumo_id=pao.id, quantidade_usada=1),
            FichaTecnica(produto_id=triplo.id, insumo_id=carne.id, quantidade_usada=3),
            FichaTecnica(produto_id=triplo.id, insumo_id=cheddar.id, quantidade_usada=3),
            FichaTecnica(produto_id=triplo.id, insumo_id=bacon.id, quantidade_usada=2),

            # King Insano
            FichaTecnica(produto_id=king.id, insumo_id=pao.id, quantidade_usada=1),
            FichaTecnica(produto_id=king.id, insumo_id=carne.id, quantidade_usada=2),
            FichaTecnica(produto_id=king.id, insumo_id=cheddar.id, quantidade_usada=2),
            FichaTecnica(produto_id=king.id, insumo_id=bacon.id, quantidade_usada=3),
            FichaTecnica(produto_id=king.id, insumo_id=picles.id, quantidade_usada=1),

            # Fritas Psicóticas Individuais
            FichaTecnica(produto_id=fritas_indiv.id, insumo_id=batata.id, quantidade_usada=300),

            # Fritas Lobotômicas (Com bacon e cheddar)
            FichaTecnica(produto_id=fritas_lobo.id, insumo_id=batata.id, quantidade_usada=700),
            FichaTecnica(produto_id=fritas_lobo.id, insumo_id=bacon.id, quantidade_usada=2),
            FichaTecnica(produto_id=fritas_lobo.id, insumo_id=cheddar.id, quantidade_usada=3)
        ]

        db.session.add_all(receitas)
        db.session.commit()

        print("🍔 SUCESSO! Cardápio Oficial e Estoque Completo carregados!")
    else:
        print("⚠️ O banco já tem produtos. Se quiser recriar, apague o boca_louca.db primeiro.")