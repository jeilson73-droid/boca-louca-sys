from app import app
from models import db, Usuario, Mesa
from werkzeug.security import generate_password_hash

with app.app_context():
    # 1. Recriar o Usuário Admin
    admin_existente = Usuario.query.filter_by(username='admin').first()
    if not admin_existente:
        senha_criptografada = generate_password_hash('admin123')
        novo_admin = Usuario(username='admin', password_hash=senha_criptografada, role='admin')
        db.session.add(novo_admin)
        print("✅ Conta Admin recriada! (Usuário: admin | Senha: admin123)")

    # 2. Recriar 5 Mesas para o salão funcionar
    if Mesa.query.count() == 0:
        for i in range(1, 6):
            nova_mesa = Mesa(numero=i)
            db.session.add(nova_mesa)
        print("✅ 5 Mesas recriadas com sucesso!")

    db.session.commit()
    print("🎉 Banco de dados atualizado e pronto para uso!")