from app import app
from models import db, Mesa

with app.app_context():
    # Verifica se já existem mesas para não duplicar
    if Mesa.query.count() == 0:
        for i in range(1, 11): # Cria as mesas de 1 a 10
            nova_mesa = Mesa(numero=i, status='Livre')
            db.session.add(nova_mesa)
        
        db.session.commit()
        print("✅ 10 Mesas criadas com sucesso no banco de dados!")
    else:
        print("As mesas já existem no banco.")