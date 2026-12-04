import base64
import json
import os
import subprocess
import tkinter as tk
from tkinter import ttk, messagebox
from views.login_window import LoginWindow
from views.admin_window import AdminWindow
from views.citas_window import CitasWindow


class OdontoCareApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("OdontoCare - Sistema Principal")
        self.root.geometry("1370x750")
        self.token = None
        self.user_data = None

        # Interceptar el botón X de la ventana para cerrar también Docker
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

        # Iniciar mostrando la ventana de Login
        self.show_login()

    def _proyecto_dir(self) -> str:
        """Devuelve la carpeta raíz del proyecto (un nivel arriba de client-tkinter)."""
        base_dir = os.path.dirname(os.path.abspath(__file__))
        return os.path.abspath(os.path.join(base_dir, ".."))

    def on_close(self):
        """Detiene los servicios de Docker Compose y cierra la aplicación."""
        try:
            subprocess.run(
                ["docker", "compose", "down"],
                cwd=self._proyecto_dir(),
                check=False,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
            )
        except FileNotFoundError:
            messagebox.showwarning(
                "Docker no encontrado",
                "No se ha podido ejecutar 'docker compose down' porque no se encontró Docker en el PATH.",
            )
        except Exception as e:
            messagebox.showwarning(
                "Aviso al detener servicios",
                f"La ventana se cerrará, pero hubo un problema al detener Docker:\n{e}",
            )
        finally:
            self.root.destroy()

    @staticmethod
    def _payload_desde_jwt(token: str) -> dict:
        """Extrae el payload de un JWT (sin verificar firma, solo para UI/rol en cliente)."""
        try:
            partes = (token or "").split(".")
            if len(partes) != 3:
                return {}
            payload_b64 = partes[1]
            payload_b64 += "=" * (-len(payload_b64) % 4)
            return json.loads(base64.urlsafe_b64decode(payload_b64).decode("utf-8"))
        except Exception:
            return {}

    def show_login(self):
        # Limpiar la ventana raíz si ya contenía algo
        for widget in self.root.winfo_children():
            widget.destroy()

        # Abrir el login pasando un callback para cuando sea exitoso
        LoginWindow(self.root, on_login_success=self.init_main_dashboard)

    def init_main_dashboard(self, token, user_data):
        # Método que se ejecuta tras un login exitoso, guardando el token JWT.
        self.token = token
        datos_jwt = self._payload_desde_jwt(token)
        merged_user = {**datos_jwt, **(user_data or {})}
        self.user_data = merged_user

        rol = (self.user_data.get("rol") or "").strip().lower()
        nombre_usuario = self.user_data.get("nombre") or self.user_data.get("username") or "Usuario"

        # Limpiar la ventana de login
        for widget in self.root.winfo_children():
            widget.destroy()

        # Configurar la ventana principal asegurando tamaño y estado visible
        self.root.title(f"OdontoCare - Usuario: {nombre_usuario} ({rol or 'sin rol'})")
        self.root.geometry("1370x750")  # Tamaño inicial
        self.root.state('zoomed')  # Maximizar la ventana
        self.root.deiconify()

        notebook = ttk.Notebook(self.root)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)

        if rol in {"admin", "secretario/a"}:
            self.tab_admin = AdminWindow(notebook, self.token)
            notebook.add(
                self.tab_admin,
                text=" ⚙️ Administración (Usuarios/Doctores/Centros/Pacientes) ",
            )
        else:
            self.tab_admin = None

        self.tab_citas = CitasWindow(notebook, self.token, user_data=self.user_data)
        notebook.add(self.tab_citas, text=" 📅 Gestión de Citas ")

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = OdontoCareApp()
    app.run()




    

    

    
    