from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class Usuario(db.Model):
    __tablename__ = 'usuarios'
    
    id_user = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)  # Hash de  la contraseña
    nombre = db.Column(db.String(200), nullable=True)
    rol = db.Column(db.String(30), nullable=False)  # admin, médico, secretario, paciente

    def set_password(self, password_string):
        self.password = generate_password_hash(password_string)

    def check_password(self, password_string):
        return check_password_hash(self.password, password_string)

    def to_dict(self):
        return {
            "id_user": self.id_user,
            "username": self.username,
            "nombre": self.nombre,
            "rol": self.rol
        }

class Paciente(db.Model):
    __tablename__ = 'pacientes'
    
    id_paciente = db.Column(db.Integer, primary_key=True)
    id_user = db.Column(db.Integer, db.ForeignKey('usuarios.id_user'), nullable=True)
    nombre = db.Column(db.String(120), nullable=False)
    telefono = db.Column(db.String(30), nullable=False)
    estado = db.Column(db.String(20), default="ACTIVO")  # ACTIVO / INACTIVO

    def to_dict(self):
        return {
            "id_paciente": self.id_paciente,
            "id_user": self.id_user,
            "nombre": self.nombre,
            "telefono": self.telefono,
            "estado": self.estado
        }

class Doctor(db.Model):
    __tablename__ = 'doctores'
    
    id_doctor = db.Column(db.Integer, primary_key=True)
    id_user = db.Column(db.Integer, db.ForeignKey('usuarios.id_user'), nullable=True)
    nombre = db.Column(db.String(120), nullable=False)
    especialidad = db.Column(db.String(80), nullable=False)

    def to_dict(self):
        return {
            "id_doctor": self.id_doctor,
            "id_user": self.id_user,
            "nombre": self.nombre,
            "especialidad": self.especialidad
        }

class CentroMedico(db.Model):
    __tablename__ = 'centros_medicos'
    
    id_centro = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(120), nullable=False)
    direccion = db.Column(db.String(200), nullable=False)

    def to_dict(self):
        return {
            "id_centro": self.id_centro,
            "nombre": self.nombre,
            "direccion": self.direccion
        }