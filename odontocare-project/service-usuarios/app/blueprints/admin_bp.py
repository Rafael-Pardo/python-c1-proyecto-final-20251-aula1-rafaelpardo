from flask import Blueprint, request, jsonify
from app.models.models import db, Usuario, Paciente, Doctor, CentroMedico
from flask_jwt_extended import jwt_required, get_jwt

admin_bp = Blueprint('admin_bp', __name__, url_prefix='/admin')

# Decorador auxiliar para verificar rol de Administrador
def admin_required():
    claims = get_jwt()
    if claims.get("rol") != "admin":
        return False
    return True

@admin_bp.route('/usuarios', methods=['POST'])
@jwt_required()
def crear_usuario():
    if not admin_required():
        return jsonify({"error": "Acceso denegado. Se requiere rol de administrador."}), 403
        
    data = request.get_json()
    if not data or 'username' not in data or 'password' not in data or 'rol' not in data:
        return jsonify({"error": "Datos incompletos"}), 400
        
    if Usuario.query.filter_by(username=data['username']).first():
        return jsonify({"error": "El nombre de usuario ya existe"}), 400
        
    nuevo_usuario = Usuario(username=data['username'], rol=data['rol'])
    nuevo_usuario.set_password(data['password'])
    
    db.session.add(nuevo_usuario)
    db.session.commit()
    
    return jsonify({"message": "Usuario creado con éxito", "usuario": nuevo_usuario.to_dict()}), 201

@admin_bp.route('/pacientes', methods=['POST'])
@jwt_required()
def crear_paciente():
    if not admin_required():
        return jsonify({"error": "Acceso denegado"}), 403
        
    data = request.get_json()
    # Puede recibir opcionalmente la creación de un usuario asociado
    id_user = data.get('id_user')
    
    nuevo_paciente = Paciente(
        id_user=id_user,
        nombre=data.get('nombre'),
        telefono=data.get('telefono'),
        estado=data.get('estado', 'ACTIVO')
    )
    
    db.session.add(nuevo_paciente)
    db.session.commit()
    
    return jsonify({"message": "Paciente creado con éxito", "paciente": nuevo_paciente.to_dict()}), 201

@admin_bp.route('/pacientes/<int:id_paciente>', methods=['GET'])
@jwt_required()
def obtener_paciente(id_paciente):
    paciente = Paciente.query.get_or_404(id_paciente)
    return jsonify(paciente.to_dict()), 200

@admin_bp.route('/doctores', methods=['POST'])
@jwt_required()
def crear_doctor():
    if not admin_required():
        return jsonify({"error": "Acceso denegado"}), 403
        
    data = request.get_json()
    nuevo_doctor = Doctor(
        id_user=data.get('id_user'),
        nombre=data.get('nombre'),
        especialidad=data.get('especialidad')
    )
    
    db.session.add(nuevo_doctor)
    db.session.commit()
    
    return jsonify({"message": "Doctor creado con éxito", "doctor": nuevo_doctor.to_dict()}), 201

@admin_bp.route('/doctores/<int:id_doctor>', methods=['GET'])
@jwt_required()
def obtener_doctor(id_doctor):
    doctor = Doctor.query.get_or_404(id_doctor)
    return jsonify(doctor.to_dict()), 200

@admin_bp.route('/centros', methods=['POST'])
@jwt_required()
def crear_centro():
    if not admin_required():
        return jsonify({"error": "Acceso denegado"}), 403
        
    data = request.get_json()
    nuevo_centro = CentroMedico(
        nombre=data.get('nombre'),
        direccion=data.get('direccion')
    )
    
    db.session.add(nuevo_centro)
    db.session.commit()
    
    return jsonify({"message": "Centro médico creado con éxito", "centro": nuevo_centro.to_dict()}), 201

@admin_bp.route('/centros/<int:id_centro>', methods=['GET'])
@jwt_required()
def obtener_centro(id_centro):
    centro = CentroMedico.query.get_or_404(id_centro)
    return jsonify(centro.to_dict()), 200