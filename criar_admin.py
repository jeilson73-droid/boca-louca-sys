from app import app
from models import db, Usuario
from werkzeug.security import generate_password_hash

with app.app_context():
    # Verifica se o admin já existe
    admin = Usuario.query.filter_by(username='admin').first()
    
    if not admin:
        # Se não existe, cria um novo com todos os poderes
        senha = generate_password_hash('admin123')
        novo_admin = Usuario(username='admin', password_hash=senha, role='admin')
        db.session.add(novo_admin)
        print("✅ Usuário Admin criado do zero com sucesso! Senha: admin123")
    else:
        # Se existe, atualiza a senha E FORÇA o cargo para 'admin'
        admin.password_hash = generate_password_hash('admin123')
        admin.role = 'admin' # <--- A MÁGICA QUE FALTAVA ESTÁ AQUI!
        print("✅ Permissões de Administrador concedidas e senha resetada!")
        
    db.session.commit()