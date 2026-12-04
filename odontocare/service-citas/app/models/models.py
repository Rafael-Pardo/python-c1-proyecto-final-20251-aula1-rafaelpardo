from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Cita(db.Model):
    __tablename__ = 'citas'
    
    id_cita = db.Column(db.Integer, primary_key=True)
    fecha = db.Column(db.String(50), nullable=False)  # Formato sugerido: "YYYY-MM-DD HH:MM"
    motivo = db.Column(db.String(255), nullable=False)
    estado = db.Column(db.String(30), default="Agendada")  # Agendada, Cancelada, etc.
    id_paciente = db.Column(db.Integer, nullable=False)
    id_doctor = db.Column(db.Integer, nullable=False)
    id_centro = db.Column(db.Integer, nullable=False)
    id_usuario_registro = db.Column(db.Integer, nullable=False)

    def to_dict(self):
        return {
            "id_cita": self.id_cita,
            "fecha": self.fecha,
            "motivo": self.motivo,
            "estado": self.estado,
            "id_paciente": self.id_paciente,
            "id_doctor": self.id_doctor,
            "id_centro": self.id_centro,
            "id_usuario_registro": self.id_usuario_registro
        }