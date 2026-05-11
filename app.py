from flask import Flask
from flask_login import LoginManager
from models import db, Usuario
from routes import bp

app = Flask(__name__)

# Configurações Essenciais
app.config['SECRET_KEY'] = 'boca-louca-chave-secreta-123' # Necessário para o login funcionar
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///boca_louca.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# Configuração do Sistema de Login
login_manager = LoginManager()
login_manager.login_view = 'main.login' # Se não estiver logado, manda pra cá
login_manager.login_message = 'Faça login para acessar o sistema.'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return Usuario.query.get(int(user_id))

app.register_blueprint(bp)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(host='0.0.0.0', port=5000, debug=True)