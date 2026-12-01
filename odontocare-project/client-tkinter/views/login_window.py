import tkinter as tk
from tkinter import messagebox, ttk
import requests
from werkzeug.security import generate_password_hash, check_password_hash


AUTH_SERVICE_URL = "http://localhost:5001"


class LoginWindow:

  def __init__(self, parent, on_login_success):
    self.parent = parent
    self.on_login_success = on_login_success

    self.frame = ttk.Frame(parent, padding=20)
    self.frame.place(relx=0.5, rely=0.5, anchor="center")

    ttk.Label(
        self.frame,
        text="OdontoCare - Iniciar Sesión",
        font=("Arial", 16, "bold"),
    ).pack(pady=10)

    ttk.Label(self.frame, text="Correo Electrónico / Usuario:").pack(
        anchor="w", pady=2
    )
    self.entry_email = ttk.Entry(self.frame, width=30)
    self.entry_email.pack(pady=5)

    ttk.Label(self.frame, text="Contraseña:").pack(anchor="w", pady=2)
    self.entry_password = ttk.Entry(self.frame, show="*", width=30)
    self.entry_password.pack(pady=5)

    btn_login = ttk.Button(
        self.frame, text="Ingresar al Sistema", command=self.handle_login
    )
    btn_login.pack(pady=15)

  def handle_login(self):
    username = self.entry_email.get().strip()
    password = self.entry_password.get().strip()
    

    if not username or not password:
      messagebox.showwarning(
          "Campos vacíos", "Por favor ingresa usuario y contraseña."
      )
      return

    payload = {"username": username, "password": password}

    try:
      url = f"{AUTH_SERVICE_URL}/api/auth/login"
      res = requests.post(url, json=payload, timeout=5)

      if res.status_code == 200:
        data = res.json()
        token = data.get("access_token") or data.get("token")

        if not token:
          messagebox.showerror(
              "Error",
              "El servidor autenticó pero no devolvió un token JWT válido.",
          )
          return

        messagebox.showinfo("Bienvenido", "Inicio de sesión exitoso.\n Redireccionando al panel principal...")
        self.on_login_success(token, data)
      else:
        error_msg = res.json().get("error", "Credenciales incorrectas.")
        messagebox.showerror("Acceso Denegado", error_msg)

    except requests.exceptions.RequestException as e:
      messagebox.showerror(
          "Error de Conexión",
          f"No se pudo conectar con el servicio de autenticación:\n{e}",
      )