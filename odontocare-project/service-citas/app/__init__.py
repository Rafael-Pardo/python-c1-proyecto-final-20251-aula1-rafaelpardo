from flask import Flask
from flask_jwt_extended import JWTManager
from app.models.models import db
from app.blueprints.citas_bp import citas_bp

def create_app():
    app = Flask(__name__, instance_relative_config=True)
    
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///citas.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['JWT_SECRET_KEY'] = 'clave-secreta-super-segura-odontocare'  # Debe ser idéntica a la del servicio de usuarios
    
    db.init_app(app)
    jwt = JWTManager(app)
    
    app.register_blueprint(citas_bp)
    
    with app.app_context():
        db.create_all()
        print(">>> Base de datos de citas creada correctamente.")

    return app