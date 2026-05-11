from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

# NOVO: Tabela de Usuários (Admin e Clientes)
class Usuario(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), default='cliente') # 'admin' ou 'cliente'

# NOVO: Tabela de Mesas
class Mesa(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    numero = db.Column(db.Integer, unique=True, nullable=False)
    status = db.Column(db.String(20), default='Livre') # Livre, Ocupada, Fechando

class Insumo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    quantidade_estoque = db.Column(db.Float, default=0.0)
    unidade = db.Column(db.String(10), nullable=False)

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

# ATUALIZADO: O Pedido agora pode estar vinculado a uma Mesa e a um Cliente
class Pedido(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    canal = db.Column(db.String(50), nullable=False)
    tipo_pedido = db.Column(db.String(50), default='Delivery')
    status = db.Column(db.String(50), default='Concluído') # Aberto (Mesa), Concluído, Pendente (Online)
    mesa_id = db.Column(db.Integer, db.ForeignKey('mesa.id'), nullable=True) 
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=True)
    data_hora = db.Column(db.DateTime, default=datetime.utcnow)

class Desperdicio(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    insumo_id = db.Column(db.Integer, db.ForeignKey('insumo.id'), nullable=False)
    quantidade = db.Column(db.Float, nullable=False)
    motivo = db.Column(db.String(100), nullable=False)
    data_hora = db.Column(db.DateTime, default=datetime.utcnow)
    insumo = db.relationship('Insumo')
    