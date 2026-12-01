from auth_utils import rol_requerido, token_requerido
from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///citas.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = os.environ.get(
    'JWT_SECRET_KEY', 'clave_super_secreta_odontocare_2026'
)
db = SQLAlchemy(app)

# ==========================================
# MODELO DE LA BASE DE DATOS (citas.db)
# ==========================================


class CitaMedica(db.Model):
  __tablename__ = 'cita_medica'

  id_cita = db.Column(db.Integer, primary_key=True, autoincrement=True)
  fecha = db.Column(
      db.String(50), nullable=False
  )  # Puede ser String (YYYY-MM-DD HH:MM) o DateTime
  motivo = db.Column(db.String(255), nullable=False)
  estado = db.Column(
      db.String(50), default='PENDIENTE', nullable=False
  )  # PENDIENTE, COMPLETADA, CANCELADA

  # Claves foráneas (hacen referencia a las entidades del otro microservicio o internas)
  id_paciente = db.Column(db.Integer, nullable=False)
  id_doctor = db.Column(db.Integer, nullable=False)
  id_centro = db.Column(db.Integer, nullable=False)
  id_usuario_registro = db.Column(db.Integer, nullable=False)

  def to_dict(self):
    return {
        'id_cita': self.id_cita,
        'fecha': self.fecha,
        'motivo': self.motivo,
        'estado': self.estado,
        'id_paciente': self.id_paciente,
        'id_doctor': self.id_doctor,
        'id_centro': self.id_centro,
        'id_usuario_registro': self.id_usuario_registro,
    }


# Crear las tablas automáticamente al iniciar si no existen
with app.app_context():
  db.create_all()


def _normalizar_rol(usuario_actual: dict) -> str:
  return (usuario_actual.get('rol') or '').strip().lower()


# ==========================================
# RUTAS / ENDPOINTS DE CITAS
# ==========================================


@app.route('/api/citas', methods=['POST'])
@token_requerido
@rol_requerido('admin', 'secretario/a', 'paciente')
def crear_cita(usuario_actual):
  data = request.get_json()

  if not data:
    return jsonify({'mensaje': 'No se recibieron datos'}), 400

  rol = _normalizar_rol(usuario_actual)
  id_usuario_registro = usuario_actual.get('id_user')
  if not id_usuario_registro:
    return jsonify({'error': 'Token sin id_user válido'}), 401

  if rol == 'paciente':
    id_paciente = usuario_actual.get('id_paciente')
    if not id_paciente:
      return (
          jsonify(
              {'error': 'El usuario paciente no tiene id_paciente en el token'}
          ),
          403,
      )
  else:
    id_paciente = data.get('id_paciente')

  fecha = data.get('fecha')
  id_doctor = data.get('id_doctor')
  id_centro = data.get('id_centro')
  motivo = data.get('motivo')
  estado = data.get('estado', 'PENDIENTE')

  if not all([fecha, id_doctor, id_paciente, id_centro, motivo]):
    return (
        jsonify({
            'mensaje': (
                'Faltan campos obligatorios (fecha, id_doctor, id_paciente,'
                ' id_centro, motivo)'
            )
        }),
        400,
    )

  # VALIDACIÓN: Comprobar si el doctor ya tiene una cita en la misma fecha y hora
  cita_existente = CitaMedica.query.filter_by(
      fecha=fecha, id_doctor=id_doctor
  ).first()
  if cita_existente:
    return (
        jsonify({
            'mensaje': (
                f'Conflicto: El doctor con ID {id_doctor} ya tiene una cita'
                f' asignada para la fecha {fecha}.'
            )
        }),
        400,
    )

  nueva_cita = CitaMedica(
      fecha=fecha,
      motivo=motivo,
      estado=estado,
      id_paciente=id_paciente,
      id_doctor=id_doctor,
      id_centro=id_centro,
      id_usuario_registro=id_usuario_registro,
  )

  db.session.add(nueva_cita)
  db.session.commit()

  return (
      jsonify({'mensaje': 'Cita creada con éxito', 'id_cita': nueva_cita.id_cita}),
      201,
  )


@app.route('/api/citas', methods=['GET'])
@token_requerido
def listar_citas(usuario_actual):
  rol = _normalizar_rol(usuario_actual)

  if rol in {'admin', 'secretario/a'}:
    citas = CitaMedica.query.all()
  elif rol in {'medico', 'médico', 'doctor'}:
    id_doctor = usuario_actual.get('id_doctor')
    if not id_doctor:
      return (
          jsonify(
              {'error': 'El usuario médico no tiene id_doctor en el token'}
          ),
          403,
      )
    citas = CitaMedica.query.filter_by(id_doctor=id_doctor).all()
  elif rol == 'paciente':
    id_paciente = usuario_actual.get('id_paciente')
    if not id_paciente:
      return (
          jsonify(
              {'error': 'El usuario paciente no tiene id_paciente en el token'}
          ),
          403,
      )
    citas = CitaMedica.query.filter_by(id_paciente=id_paciente).all()
  else:
    return jsonify({'error': 'Rol no autorizado'}), 403

  return jsonify([c.to_dict() for c in citas]), 200


if __name__ == '__main__':
  # Este microservicio correrá en el puerto 5002
  app.run(host='0.0.0.0', port=5002, debug=True)