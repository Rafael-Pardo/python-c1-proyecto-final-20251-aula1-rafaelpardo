import datetime
from functools import wraps
import os
from flask import Flask, blueprints, jsonify, request
from flask_sqlalchemy import SQLAlchemy
import jwt

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = os.environ.get(
    'JWT_SECRET_KEY', 'clave_super_secreta_odontocare_2026'
)
db = SQLAlchemy(app)

# ==========================================
# MODELOS DE LA BASE DE DATOS (database.db)
# ==========================================


class Usuario(db.Model):
  __tablename__ = 'usuario'
  id_user = db.Column(db.Integer, primary_key=True, autoincrement=True)
  username = db.Column(db.String(100), unique=True, nullable=False)
  password = db.Column(db.String(100), nullable=False)
  nombre= db.Column(db.String(100), nullable=False)
  rol = db.Column(
      db.String(50), nullable=False
  )  # admin, médico, secretario/a, paciente

  # Relaciones opcionales (un usuario puede ser paciente o doctor)
  paciente = db.relationship(
      'Paciente', backref='usuario', uselist=False, cascade='all, delete-orphan'
  )
  doctor = db.relationship(
      'Doctor', backref='usuario', uselist=False, cascade='all, delete-orphan'
  )


class Paciente(db.Model):
  __tablename__ = 'paciente'
  id_paciente = db.Column(db.Integer, primary_key=True, autoincrement=True)
  id_user = db.Column(
      db.Integer, db.ForeignKey('usuario.id_user'), nullable=True
  )
  nombre = db.Column(db.String(150), nullable=False)
  telefono = db.Column(db.String(20), nullable=True)
  estado = db.Column(
      db.String(20), default='ACTIVO', nullable=False
  )  # ACTIVO / INACTIVO


class Doctor(db.Model):
  __tablename__ = 'doctor'
  id_doctor = db.Column(db.Integer, primary_key=True, autoincrement=True)
  id_user = db.Column(
      db.Integer, db.ForeignKey('usuario.id_user'), nullable=True
  )
  nombre = db.Column(db.String(150), nullable=False)
  especialidad = db.Column(db.String(100), nullable=False)


class CentroMedico(db.Model):
  __tablename__ = 'centro_medico'
  id_centro = db.Column(db.Integer, primary_key=True, autoincrement=True)
  nombre = db.Column(db.String(150), nullable=False)
  direccion = db.Column(db.String(255), nullable=False)


# Crear las tablas automáticamente al iniciar si no existen
with app.app_context():
  db.create_all()

# ==========================================
# DECORADOR DE SEGURIDAD JWT
# ==========================================


def token_requerido(f):
  @wraps(f)
  def decorador(*args, **kwargs):
    token = None
    if 'Authorization' in request.headers:
      partes = request.headers['Authorization'].split(' ')
      if len(partes) == 2 and partes[0] == 'Bearer':
        token = partes[1]

    if not token:
      return jsonify({'error': 'Token faltante'}), 401

    try:
      datos = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
      usuario_actual = datos
    except jwt.ExpiredSignatureError:
      return jsonify({'error': 'El token ha expirado'}), 401
    except jwt.InvalidTokenError:
      return jsonify({'error': 'Token inválido'}), 401

    return f(usuario_actual, *args, **kwargs)

  return decorador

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


# ==========================================
# RUTAS / ENDPOINTS
# ==========================================


@app.route('/api/usuarios/registro', methods=['POST'])
def registrar_usuario():
  data = request.get_json()

  if not data:
    return jsonify({'mensaje': 'No se recibieron datos JSON'}), 400

  username = data.get('username') or data.get('email')
  password = data.get('password')
  rol = data.get('rol')
  nombre = data.get('nombre')
  telefono = data.get('telefono', '')

  if not username or not password or not rol:
    return (
        jsonify({'mensaje': f'Faltan campos obligatorios. Recibido: {data}'}),
        400,
    )

  username = username.strip()

  if Usuario.query.filter_by(username=username).first():
    return jsonify({'mensaje': 'El usuario ya existe'}), 400

  # 1. Crear el registro base de Usuario
  nuevo_usuario = Usuario(username=username, password=password, nombre=nombre,rol=rol)
  db.session.add(nuevo_usuario)
  db.session.commit()

  # 2. Dependiendo del rol, creamos su perfil asociado en Paciente o Doctor
  if rol.lower() == 'paciente':
    nuevo_paciente = Paciente(
        id_user=nuevo_usuario.id_user,
        nombre=nombre,
        telefono=telefono,
        estado='ACTIVO',
    )
    db.session.add(nuevo_paciente)

  elif rol.lower() in ['medico', 'médico', 'doctor']:
    nuevo_doctor = Doctor(
        id_user=nuevo_usuario.id_user,
        nombre=nombre,
        especialidad=data.get('especialidad', 'General'),
    )
    db.session.add(nuevo_doctor)

  db.session.commit()

  return jsonify({'mensaje': 'Usuario y perfil creados con éxito'}), 201


# ==========================================
# ENDPOINT DE LOGIN Y JWT (TOKEN REAL)
# ==========================================
@app.route('/api/auth/login', methods=['POST'])
def login():
  data = request.get_json()

  if not data or not data.get('username') or not data.get('password'):
    return jsonify({'error': 'Faltan credenciales (username y password)'}), 400

  username = data.get('username').strip()
  password = data.get('password')

  user = Usuario.query.filter_by(username=username).first()
  

  if username and user.password == password:
    
    # Generación real del token JWT firmado con SECRET_KEY
    payload = {
        
        'id_user': user.id_user,
        'id_paciente': user.paciente.id_paciente if user.paciente else None,
        'id_doctor': user.doctor.id_doctor if user.doctor else None,
        'username': user.username,
        'rol': user.rol,
        'exp': datetime.datetime.now(datetime.timezone.utc)
        + datetime.timedelta(hours=8),
    }
    token_real = jwt.encode(payload, app.config['SECRET_KEY'], algorithm='HS256')

    return (
        jsonify({
            'message': 'Login exitoso',
            'access_token': token_real,
            'rol': user.rol,
            'id_user': user.id_user,
            'id_paciente': user.paciente.id_paciente if user.paciente else None,
            'id_doctor': user.doctor.id_doctor if user.doctor else None,
            'nombre': user.username,
        }),
        200,
    )

  return jsonify({'error': 'Credenciales inválidas'}), 401


# ==========================================
# ENDPOINTS DE CONSULTA PARA EL PANEL ADMIN (PROTEGIDOS)
# ==========================================


@app.route('/api/usuarios/usuarios', methods=['GET'])
@token_requerido
@rol_requerido("admin", "secretario/a")
def listar_usuarios(usuario_actual):
  usuario = Usuario.query.all()
  resultado = [
      {
          'id_usuario': u.id_user,
          'username': u.username,
          'password': u.password,
          'nombre': u.nombre,
          'rol': u.rol,
      }
      for u in usuario
  ]
  
  return jsonify(resultado), 200


@app.route('/api/usuarios/pacientes', methods=['GET'])
@token_requerido
@rol_requerido("admin", "secretario/a")
def listar_pacientes(usuario_actual):
  pacientes = Paciente.query.all()
  resultado = [
      {
          'id_paciente': p.id_paciente,
          'id_usuario': p.id_user,
          'nombre': p.nombre,
          'telefono': p.telefono,
          'estado': p.estado,
      }
      for p in pacientes
  ]
  return jsonify(resultado), 200


@app.route('/api/usuarios/pacientes', methods=['POST'])
@token_requerido
@rol_requerido("admin", "secretario/a")
def crear_paciente(usuario_actual):
  data = request.get_json()
  if not data or not data.get('nombre'):
    return jsonify({'error': 'El nombre del paciente es obligatorio'}), 400

  nuevo_paciente = Paciente(
      id_user=data.get('id_user'),
      nombre=data.get('nombre'),
      telefono=data.get('telefono', ''),
      estado=data.get('estado', 'ACTIVO'),
  )
  db.session.add(nuevo_paciente)
  db.session.commit()

  return jsonify({'mensaje': 'Paciente creado con éxito'}), 201


@app.route('/api/usuarios/doctores', methods=['GET'])
@token_requerido
@rol_requerido("admin", "secretario/a")
def listar_doctores(usuario_actual):
  doctores = Doctor.query.all()
  resultado = [
      {
          'id_doctor': d.id_doctor,
          'nombre': d.nombre,
          'especialidad': d.especialidad,
      }
      for d in doctores
  ]
  return jsonify(resultado), 200

@app.route('/api/usuarios/doctores', methods=['POST'])
@token_requerido
@rol_requerido("admin", "secretario/a")
def crear_doctor(usuario_actual):
  data = request.get_json()
  if not data or not data.get('nombre'):
    return jsonify({'error': 'El nombre del doctor es obligatorio'}), 400

  nuevo_doctor = Doctor(
      id_user=data.get('id_user'),
      nombre=data.get('nombre'),
      especialidad=data.get('especialidad', 'Odontologo')
  )
  db.session.add(nuevo_doctor)
  db.session.commit()

  return jsonify({'mensaje': 'Doctor creado con éxito'}), 201


@app.route('/api/usuarios/centros', methods=['GET'])
@token_requerido
@rol_requerido("admin", "secretario/a")
def listar_centros(usuario_actual):
  centros = CentroMedico.query.all()
  resultado = [
      {'id_centro': c.id_centro, 'nombre': c.nombre, 'direccion': c.direccion}
      for c in centros
  ]
  return jsonify(resultado), 200

@app.route('/api/usuarios/centros', methods=['POST'])
@token_requerido
@rol_requerido("admin", "secretario/a")
def crear_centro(usuario_actual):
  data = request.get_json()
  if not data or not data.get('nombre'):
    return jsonify({'error': 'El nombre del centro es obligatorio'}), 400

  nuevo_centro = CentroMedico(
      nombre=data.get('nombre'),
      direccion=data.get('direccion', ''),
  )
  db.session.add(nuevo_centro)
  db.session.commit()

  return jsonify({'mensaje': 'Centro/Clinica creado con éxito'}), 201


if __name__ == '__main__':
  app.run(host='0.0.0.0', port=5001, debug=True) #Este servicio funcionara en el puerto 5001
