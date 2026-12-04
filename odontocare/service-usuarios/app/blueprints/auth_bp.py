from datetime import datetime
import token

from flask import Blueprint, app, request, jsonify
import jwt
import jwt
from ..models.models import Usuario
from flask_jwt_extended import create_access_token

auth_bp = Blueprint('auth_bp', __name__)

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({"error": "Faltan credenciales (username y password)"}), 400
    
    user = Usuario.query.filter_by(username=data['username']).first()
    
    if user and user.check_password(data['password']):
        payload = {
      "user_id": user.id_user,  # Usa el ID de tu objeto usuario
      "rol": user.rol,  # Usa el rol de tu objeto usuario (ej. "admin")
      "exp": datetime.datetime.now(datetime.timezone.utc)
      + datetime.timedelta(hours=8),
  }
    token = jwt.encode(payload, app.config["SECRET_KEY"], algorithm="HS256")

    # Y asegúrate de devolver "token": token en tu return:
    return (
      jsonify({
          "mensaje": "Login exitoso",
          "token": token,  # <--- ESTO ES LO QUE LEERÁ TKINTER
      }),
      200,
  )
    additional_claims = {"rol": user.rol, "id_user": user.id_user}
    access_token = create_access_token(identity=user.username, additional_claims=additional_claims)
        
    return jsonify({
            "message": "Login exitoso",
            "access_token": access_token,
            "rol": user.rol,
            "id_user": user.id_user
        }), 200
        
    return jsonify({"error": "Credenciales inválidas"}), 401