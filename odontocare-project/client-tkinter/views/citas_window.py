import tkinter as tk
from tkinter import ttk, messagebox
import unicodedata
import requests

APPOINTMENTS_SERVICE_URL = "http://localhost:5002"


def _normalizar_rol(rol):
    texto = (rol or "").strip().lower()
    return "".join(
        c for c in unicodedata.normalize("NFKD", texto)
        if not unicodedata.combining(c)
    )


class CitasWindow(ttk.Frame):
    def __init__(self, parent, token, user_data=None):
        super().__init__(parent)
        self.token = token
        self.user_data = user_data or {}
        self.rol = _normalizar_rol(self.user_data.get("rol"))
        self.id_paciente_sesion = self.user_data.get("id_paciente")
        self.headers = {"Authorization": f"Bearer {self.token}"}

        #print("DEBUG CitasWindow -> rol:", repr(self.rol), "| user_data:", self.user_data)

        # Formulario para agendar
        self.frame_form = ttk.LabelFrame(self, text=" Agendar/Editar Cita Médica ", padding=10)
        self.frame_form.pack(fill="x", padx=10, pady=10)
        self.frame_form.columnconfigure(1, weight=1)
        self.frame_form.columnconfigure(3, weight=1)

        ttk.Label(self.frame_form, text="ID Paciente:").grid(row=0, column=0, sticky="w", pady=2)
        self.entry_paciente = ttk.Entry(self.frame_form)
        self.entry_paciente.grid(row=0, column=1, padx=5, pady=2, sticky="ew")

        ttk.Label(self.frame_form, text="Fecha y Hora (YYYY-MM-DD HH:MM):").grid(row=0, column=2, sticky="w", pady=2)
        self.entry_fecha = ttk.Entry(self.frame_form)
        self.entry_fecha.grid(row=0, column=3, padx=5, pady=2, sticky="ew")

        ttk.Label(self.frame_form, text="ID Doctor:").grid(row=1, column=0, sticky="w", pady=2)
        self.entry_doctor = ttk.Entry(self.frame_form)
        self.entry_doctor.insert(0, "1")
        self.entry_doctor.grid(row=1, column=1, padx=5, pady=2, sticky="ew")

        ttk.Label(self.frame_form, text="ID Centro:").grid(row=1, column=2, sticky="w", pady=2)
        self.entry_centro = ttk.Entry(self.frame_form)
        self.entry_centro.insert(0, "1")
        self.entry_centro.grid(row=1, column=3, padx=5, pady=2, sticky="ew")

        ttk.Label(self.frame_form, text="Motivo / Tratamiento:").grid(row=2, column=0, sticky="w", pady=2)
        self.entry_motivo = ttk.Entry(self.frame_form)
        self.entry_motivo.grid(row=2, column=1, columnspan=3, padx=5, pady=2, sticky="ew")

        self.btn_registrar = ttk.Button(self.frame_form, text="Registrar Cita", command=self.crear_cita)
        self.btn_registrar.grid(row=3, column=0, columnspan=4, pady=10)

        # Tabla de Citas
        frame_list = ttk.LabelFrame(self, text=" Listado de Citas Programadas ", padding=10)
        frame_list.pack(fill="both", expand=True, padx=10, pady=5)

        cols = ("id_cita", "id_paciente", "id_doctor", "fecha", "motivo", "estado")
        self.tree_citas = ttk.Treeview(frame_list, columns=cols, show="headings")
        for col in cols:
            self.tree_citas.heading(col, text=col.replace("_", " ").capitalize())
            self.tree_citas.column(col, width=110, anchor="center")

        self.tree_citas.pack(fill="both", expand=True, side="left")

        scrollbar = ttk.Scrollbar(frame_list, orient="vertical", command=self.tree_citas.yview)
        self.tree_citas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        btn_refresh = ttk.Button(self, text="Actualizar Lista de Citas", command=self.cargar_citas)
        btn_refresh.pack(pady=5)

        self._aplicar_reglas_rol()
        self.cargar_citas()

    def _aplicar_reglas_rol(self):
        if self.rol in {"medico", "doctor"}:
            # Médico / Doctor: solo consulta sus citas asignadas, sin formulario de creación
            self.frame_form.pack_forget()
            self.btn_registrar.configure(state="disabled")
        elif self.rol == "paciente":
            # Paciente: puede agendar, pero su ID de paciente queda fijado
            self.frame_form.configure(text=" Agendar Mi Cita ")
            if self.id_paciente_sesion is not None:
                self.entry_paciente.delete(0, tk.END)
                self.entry_paciente.insert(0, str(self.id_paciente_sesion))
            self.entry_paciente.configure(state="disabled")
        else:
            # Admin / Secretario/a: acceso completo
            self.entry_paciente.configure(state="normal")

    def cargar_citas(self):
        try:
            res = requests.get(f"{APPOINTMENTS_SERVICE_URL}/api/citas", headers=self.headers, timeout=3)
            if res.status_code == 200:
                for row in self.tree_citas.get_children():
                    self.tree_citas.delete(row)
                for c in res.json():
                    self.tree_citas.insert(
                        "",
                        "end",
                        values=(
                            c.get("id_cita") or c.get("id"),
                            c.get("id_paciente"),
                            c.get("id_doctor"),
                            c.get("fecha"),
                            c.get("motivo"),
                            c.get("estado", "PENDIENTE"),
                        ),
                    )
            else:
                detalle = res.json().get("error") or res.json().get("mensaje") or res.text
                messagebox.showerror("Error al cargar citas", detalle)
        except requests.exceptions.RequestException as e:
            print(f"Error al conectar con microservicio de citas: {e}")

    def crear_cita(self):
        if self.rol in {"medico", "doctor"}:
            messagebox.showwarning("Permiso denegado", "El rol médico no puede agendar citas.")
            return

        fecha = self.entry_fecha.get().strip()
        motivo = self.entry_motivo.get().strip() or "Consulta general"

        try:
            id_paciente = (
                int(self.id_paciente_sesion)
                if self.rol == "paciente"
                else int(self.entry_paciente.get().strip())
            )
            id_doctor = int(self.entry_doctor.get().strip())
            id_centro = int(self.entry_centro.get().strip())
        except (ValueError, TypeError):
            messagebox.showwarning(
                "Atención",
                "ID Paciente, ID Doctor e ID Centro deben ser números enteros válidos.",
            )
            return

        if not fecha:
            messagebox.showwarning("Atención", "La Fecha y Hora son obligatorias.")
            return

        payload = {
            "id_paciente": id_paciente,
            "id_doctor": id_doctor,
            "id_centro": id_centro,
            "fecha": fecha,
            "motivo": motivo,
        }

        try:
            res = requests.post(
                f"{APPOINTMENTS_SERVICE_URL}/api/citas",
                json=payload,
                headers=self.headers,
                timeout=3,
            )
            data = res.json() if res.content else {}
            if res.status_code in (200, 201):
                messagebox.showinfo("Éxito", data.get("mensaje", "Cita registrada con éxito."))
                self.entry_fecha.delete(0, tk.END)
                self.entry_motivo.delete(0, tk.END)
                if self.rol != "paciente":
                    self.entry_paciente.delete(0, tk.END)
                self.cargar_citas()
            else:
                messagebox.showerror(
                    "Error",
                    data.get("error") or data.get("mensaje") or "No se pudo agendar la cita.",
                )
        except requests.exceptions.RequestException as e:
            messagebox.showerror("Error de red", f"No se pudo conectar con el microservicio: {e}")