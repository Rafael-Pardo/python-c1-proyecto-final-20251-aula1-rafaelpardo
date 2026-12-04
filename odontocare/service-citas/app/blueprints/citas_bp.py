from flask import Blueprint, request, jsonify
from app.models.models import db, Cita
from app.services.api_client import verificar_paciente, verificar_doctor, verificar_centro
from flask_jwt_extended import jwt_required, get_jwt

citas_bp = Blueprint('citas_bp', __name__, url_prefix='/citas')

@citas_bp.route('', methods=['POST'])
@jwt_required()
def agendar_cita():
    claims = get_jwt()
    rol = claims.get("rol")
    id_usuario_actual = claims.get("id_user")
    
    # Roles permitidos para agendar
    if rol not in ["admin", "paciente", "secretario"]:
        return jsonify({"error": "No tienes permisos para agendar citas"}), 403
        
    data = request.get_json()
    if not data or not all(k in data for k in ('fecha', 'motivo', 'id_paciente', 'id_doctor', 'id_centro')):
        return jsonify({"error": "Faltan datos obligatorios"}), 400
        
    # Extraer el token Bearer para propagarlo en la consulta REST hacia usuarios
    auth_header = request.headers.get("Authorization", "")
    token = auth_header.split(" ")[1] if " " in auth_header else ""
    
    # 1. Validar existencia del paciente y su estado activo mediante REST
    paciente = verificar_paciente(data['id_paciente'], token)
    if not paciente:
        return jsonify({"error": "El paciente no existe o no pudo ser verificado en el servicio de usuarios"}), 404
    if paciente.get("estado") != "ACTIVO":
        return jsonify({"error": "El paciente se encuentra INACTIVO"}), 400
        
    # 2. Validar existencia del doctor mediante REST
    doctor = verificar_doctor(data['id_doctor'], token)
    if not doctor:
        return jsonify({"error": "El doctor no existe o no pudo ser verificado"}), 404
        
    # 3. Validar existencia del centro médico mediante REST
    centro = verificar_centro(data['id_centro'], token)
    if not centro:
        return jsonify({"error": "El centro médico no existe o no pudo ser verificado"}), 404
        
    # 4. Validar reglas de negocio: evitar doble reserva (mismo doctor, misma fecha y hora)
    cita_existente = Cita.query.filter_by(
        id_doctor=data['id_doctor'], 
        fecha=data['fecha'], 
        estado='Agendada'
    ).first()
    
    if cita_existente:
        return jsonify({"error": "El doctor ya tiene una cita agendada en esta misma fecha y hora"}), 400
        
    # Crear la cita
    nueva_cita = Cita(
        fecha=data['fecha'],
        motivo=data['motivo'],
        estado="Agendada",
        id_paciente=data['id_paciente'],
        id_doctor=data['id_doctor'],
        id_centro=data['id_centro'],
        id_usuario_registro=id_usuario_actual
    )
    
    db.session.add(nueva_cita)
    db.session.commit()
    
    return jsonify({
        "message": "Cita agendada con éxito",
        "cita": nueva_cita.to_dict()
    }), 201

@citas_bp.route('', methods=['GET'])
@jwt_required()
def listar_citas():
    claims = get_jwt()
    rol = claims.get("rol")
    
    query = Cita.query
    
    if rol == "médico":
        # El médico solo ve sus citas (filtrando por query param id_doctor)
        id_doctor = request.args.get('id_doctor')
        if not id_doctor:
            return jsonify({"error": "Debe especificar el id_doctor"}), 400
        query = query.filter_by(id_doctor=int(id_doctor))
        
    elif rol == "secretario":
        # Secretaría puede filtrar por fecha
        fecha = request.args.get('fecha')
        if fecha:
            query = query.filter(Cita.fecha.like(f"%{fecha}%"))
            
    elif rol == "admin":
        # Admin puede filtrar por cualquier parámetro opcional
        id_doctor = request.args.get('id_doctor')
        id_centro = request.args.get('id_centro')
        fecha = request.args.get('fecha')
        estado = request.args.get('estado')
        id_paciente = request.args.get('id_paciente')
        
        if id_doctor: query = query.filter_by(id_doctor=int(id_doctor))
        if id_centro: query = query.filter_by(id_centro=int(id_centro))
        if fecha: query = query.filter(Cita.fecha.like(f"%{fecha}%"))
        if estado: query = query.filter_by(estado=estado)
        if id_paciente: query = query.filter_by(id_paciente=int(id_paciente))
        
    citas = query.all()
    return jsonify([c.to_dict() for c in citas]), 200

@citas_bp.route('/<int:id_cita>', methods=['PUT'])
@jwt_required()
def cancelar_cita(id_cita):
    claims = get_jwt()
    rol = claims.get("rol")
    
    if rol not in ["admin", "secretario"]:
        return jsonify({"error": "Solo administradores y secretaría pueden cancelar citas"}), 403
        
    cita = Cita.query.get_or_404(id_cita)
    
    if cita.estado == "Cancelada":
        return jsonify({"error": "La cita ya se encuentra cancelada"}), 400
        
    cita.estado = "Cancelada"
    db.session.commit()
    
    return jsonify({
        "message": "Cita cancelada con éxito",
        "cita": cita.to_dict()
    }), 200