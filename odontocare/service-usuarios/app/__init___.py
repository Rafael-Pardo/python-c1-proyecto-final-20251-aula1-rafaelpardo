from flask import Flask
from flask_jwt_extended import JWTManager
from app.models.models import db
from app.blueprints.auth_bp import auth_bp
from app.blueprints.admin_bp import admin_bp

def create_app():
    app = Flask(__name__, instance_relative_config=True)
    
    # Configuraciones básicas
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///usuarios.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['JWT_SECRET_KEY'] = 'clave-secreta-super-segura-odontocare'  # En producción usar variable de entorno
    
    # Inicializar extensiones
    db.init_app(app)
    jwt = JWTManager(app)
    
    # Registrar Blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    
    # Crear tablas si no existen
    with app.app_context():
        db.create_all()
        
        # Opcional: Crear un usuario administrador por defecto si no existe
        from app.models.models import Usuario
        if not Usuario.query.filter_by(username='admin').first():
            admin_user = Usuario(username='admin', rol='admin')
            admin_user.set_password('admin123')
            db.session.add(admin_user)
            db.session.commit()
            print(">>> Usuario administrador por defecto creado (admin / admin123)")

    return app