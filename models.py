from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

class Usuario(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), default='cliente') 

class Mesa(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    numero = db.Column(db.Integer, unique=True, nullable=False)
    status = db.Column(db.String(20), default='Livre') 

class Insumo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    quantidade_estoque = db.Column(db.Float, default=0.0)
    unidade = db.Column(db.String(10), nullable=False)
    estoque_minimo = db.Column(db.Float, default=20.0) 

class Produto(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    preco = db.Column(db.Float, nullable=False)
    ingredientes = db.relationship('FichaTecnica', backref='produto', lazy=True)

class FichaTecnica(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    produto_id = db.Column(db.Integer, db.ForeignKey('produto.id'), nullable=False)
    insumo_id = db.Column(db.Integer, db.ForeignKey('insumo.id'), nullable=False)
    quantidade_usada = db.Column(db.Float, nullable=False)
    insumo = db.relationship('Insumo')

class Pedido(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    canal = db.Column(db.String(50), nullable=False)
    tipo_pedido = db.Column(db.String(50), default='Delivery')
    status = db.Column(db.String(50), default='Concluído')
    mesa_id = db.Column(db.Integer, db.ForeignKey('mesa.id'), nullable=True) 
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=True)
    itens_resumo = db.Column(db.String(500), nullable=True)
    forma_pagamento = db.Column(db.String(50), nullable=True) 
    endereco_entrega = db.Column(db.String(255), nullable=True)
    data_hora = db.Column(db.DateTime, default=datetime.utcnow)

class Desperdicio(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    insumo_id = db.Column(db.Integer, db.ForeignKey('insumo.id'), nullable=False)
    quantidade = db.Column(db.Float, nullable=False)
    motivo = db.Column(db.String(100), nullable=False)
    data_hora = db.Column(db.DateTime, default=datetime.utcnow)
    insumo = db.relationship('Insumo')

# ==========================================================
# NOVO: Tabela de Histórico de Movimentação (Kardex)
# ==========================================================
class Kardex(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    insumo_id = db.Column(db.Integer, db.ForeignKey('insumo.id'), nullable=False)
    
    # Guarda se entrou (positivo) ou saiu (negativo) do estoque
    quantidade_movimentada = db.Column(db.Float, nullable=False) 
    
    # 'Venda', 'Cancelamento', 'Perda', 'Ajuste Manual'
    tipo_movimento = db.Column(db.String(50), nullable=False) 
    
    # Detalhe extra. Ex: "Pedido #10" ou motivo da perda
    detalhes = db.Column(db.String(255), nullable=True) 
    
    data_hora = db.Column(db.DateTime, default=datetime.utcnow)
    insumo = db.relationship('Insumo')