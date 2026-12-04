from functools import wraps
import os
from flask import jsonify, request
import jwt

JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", 'clave_super_secreta_odontocare_2026')
JWT_ALGORITHM = "HS256"


def token_requerido(f):
  @wraps(f)
  def wrapper(*args, **kwargs):
    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
      return (
          jsonify(
              {"error": "Token ausente o formato inválido (se espera Bearer)"}
          ),
          401,
      )

    token = auth_header.split(" ", 1)[1].strip()
    try:
      payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
    except jwt.ExpiredSignatureError:
      return jsonify({"error": "El token ha expirado"}), 401
    except jwt.InvalidTokenError:
      return jsonify({"error": "Token inválido"}), 401

    # Se inyecta `usuario_actual` como primer argumento posicional de la ruta
    return f(payload, *args, **kwargs)

  return wrapper


def rol_requerido(*roles_permitidos):
  """Verifica que usuario_actual['rol'] esté dentro de los roles autorizados.

  Debe colocarse DEBAJO de @token_requerido para recibir `usuario_actual`.
  """
  roles_normalizados = {r.strip().lower() for r in roles_permitidos}

  def decorador(f):
    @wraps(f)
    def wrapper(usuario_actual, *args, **kwargs):
      rol_usuario = (usuario_actual.get("rol") or "").strip().lower()
      if rol_usuario not in roles_normalizados:
        return (
            jsonify({
                "error": "Acceso denegado: no tienes permisos para esta acción",
                "rol_actual": usuario_actual.get("rol"),
                "roles_permitidos": list(roles_permitidos),
            }),
            403,
        )
      return f(usuario_actual, *args, **kwargs)

    return wrapper

  return decorador