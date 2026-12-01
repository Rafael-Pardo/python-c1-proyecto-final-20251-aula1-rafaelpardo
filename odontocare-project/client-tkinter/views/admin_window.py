import tkinter as ttk_tk
from tkinter import messagebox, ttk
from matplotlib import style
import requests
import flask
from werkzeug.security import generate_password_hash, check_password_hash
USERS_SERVICE_URL = "http://localhost:5001"



class AdminWindow(ttk.Frame):
  def __init__(self, parent, token):
    super().__init__(parent)
    self.token = token
    self.headers = {"Authorization": f"Bearer {self.token}"}
    
    # Sub-pestañas internas para organizar entidades administrativas
    self.sub_notebook = ttk.Notebook(self)
    self.sub_notebook.pack(fill="both", expand=True, padx=5, pady=5)

    self.tab_usuarios = ttk.Frame(self.sub_notebook)
    self.tab_pacientes = ttk.Frame(self.sub_notebook)
    self.tab_doctores = ttk.Frame(self.sub_notebook)
    self.tab_centros = ttk.Frame(self.sub_notebook)

    self.sub_notebook.add(self.tab_usuarios, text="Usuarios")
    self.sub_notebook.add(self.tab_pacientes, text="Pacientes")
    self.sub_notebook.add(self.tab_doctores, text="Doctores")
    self.sub_notebook.add(self.tab_centros, text="Centros / Clínicas")

    self.build_usuarios_tab()
    self.build_pacientes_tab()
    self.build_doctores_tab()
    self.build_centros_tab()

  # ==========================================
  # PESTAÑA USUARIOS
  # ==========================================
  def build_usuarios_tab(self):
    frame_form1 = ttk.LabelFrame(
        self.tab_usuarios, text=" Registrar/Editar Usuario ", padding=10
    )
    
    frame_form1.pack(fill="x", padx=10, pady=5)

    ttk.Label(frame_form1, text="Email / User:").grid(row=0, column=0, sticky="w")
    self.p_email = ttk.Entry(frame_form1)
    self.p_email.grid(row=0, column=1, padx=5, pady=2)

    ttk.Label(frame_form1, text="Password:").grid(row=0, column=2, sticky="w")
    self.p_password = ttk.Entry(frame_form1, show="*")
    self.p_password.grid(row=0, column=3, padx=5, pady=2)
    

    ttk.Label(frame_form1, text="Rol:").grid(row=0, column=4, sticky="w")
    self.p_rol = ttk.Entry(frame_form1)
    self.p_rol.grid(row=0, column=5, padx=5, pady=2)

    ttk.Label(frame_form1, text="Nombre:").grid(row=0, column=6, sticky="w")
    self.p_user_nombre = ttk.Entry(frame_form1)
    self.p_user_nombre.grid(row=0, column=7, padx=5, pady=2)
    
    ttk.Label(frame_form1, text="Teléfono:").grid(row=0, column=8, sticky="w")
    self.p_user_telefono = ttk.Entry(frame_form1)
    self.p_user_telefono.grid(row=0, column=9, padx=5, pady=2)

    ttk.Label(frame_form1, text="Especialidad:").grid(row=0, column=10, sticky="w")
    self.p_user_especialidad = ttk.Entry(frame_form1)
    self.p_user_especialidad.grid(row=0, column=11, padx=5, pady=2)

    ttk.Button(
          frame_form1,
          text="Guardar Usuario",
          command=self.crear_usuario,
        
      ).grid(row=0, column=12, sticky="w", padx=5, pady=2)

    cols = ("id_usuario", "username", "password", "nombre","rol")
    self.tree_usuarios = ttk.Treeview(
        self.tab_usuarios, columns=cols, show="headings"
    )
    for col in cols:
      self.tree_usuarios.heading(col, text=col.capitalize())
      self.tree_usuarios.pack(fill="both", expand=True, padx=10, pady=5)

    self.cargar_usuarios()

  def cargar_usuarios(self):
    try:
      res = requests.get(
          f"{USERS_SERVICE_URL}/api/usuarios/usuarios",
          headers=self.headers,
          timeout=1,
      )
      if res.status_code == 200:
        for row in self.tree_usuarios.get_children():
          self.tree_usuarios.delete(row)
        for u in res.json():
          
          self.tree_usuarios.insert(
              "",
              "end",
              values=(
                  u.get("id_usuario"),
                  u.get("username"),
                  u.get("password"),
                  u.get("nombre"),
                  u.get("rol"),
              ),
          )
      elif res.status_code == 401:
        messagebox.showwarning(
            "Sesión inválida", "Token expirado o no autorizado."
        )
    except Exception as e:
      print(f"Error cargando usuarios: {e}")

  def crear_usuario(self):
    payload = {
        "username": self.p_email.get().strip(),
        "password": self.p_password.get().strip(),
        #"password": generate_password_hash(self.p_password.get().strip()),
        "rol": self.p_rol.get().strip(),
        "nombre": self.p_user_nombre.get().strip(),
        "telefono": self.p_user_telefono.get().strip(),
        "especialidad": self.p_user_especialidad.get().strip(),
    }
    
    try:
      res = requests.post(
          f"{USERS_SERVICE_URL}/api/usuarios/registro",
          json=payload,
          headers=self.headers,
          timeout=3,
      )

      
      if res.status_code in (200, 201):
        messagebox.showinfo("Éxito", "Usuario creado correctamente.")
        self.p_email.delete(0, "end")
        self.p_password.delete(0, "end")
        self.p_rol.delete(0, "end")
        self.p_user_nombre.delete(0, "end")
        self.p_user_telefono.delete(0, "end")
        self.p_user_especialidad.delete(0, "end")
        self.cargar_usuarios()
        self.cargar_pacientes()
        self.cargar_doctores()
      else:
        messagebox.showerror(
            "Error", res.json().get("mensaje", "No se pudo crear")
        )
    except Exception as e:
      messagebox.showerror("Error", str(e))

  # ==========================================
  # PESTAÑA PACIENTES
  # ==========================================
  def build_pacientes_tab(self):
    frame_form = ttk.LabelFrame(
        self.tab_pacientes, text=" Registrar/Editar Paciente ", padding=10
    )
    frame_form.pack(fill="x", padx=10, pady=5)

    ttk.Label(frame_form, text="id_usuario (opc):").grid(row=0, column=0, sticky="w")
    self.p_id_usuario_pac = ttk.Entry(frame_form, width=10)
    self.p_id_usuario_pac.grid(row=0, column=1, padx=5, pady=2)

    ttk.Label(frame_form, text="Nombre:").grid(row=0, column=2, sticky="w")
    self.p_nombre = ttk.Entry(frame_form)
    self.p_nombre.grid(row=0, column=3, padx=5, pady=2)

    ttk.Label(frame_form, text="Teléfono:").grid(row=0, column=4, sticky="w")
    self.p_telefono = ttk.Entry(frame_form)
    self.p_telefono.grid(row=0, column=5, padx=5, pady=2)

    ttk.Label(frame_form, text="Estado:").grid(row=0, column=6, sticky="w")
    self.p_estado = ttk.Entry(frame_form, width=12)
    self.p_estado.insert(0, "ACTIVO")
    self.p_estado.grid(row=0, column=7, padx=5, pady=2)

    ttk.Button(
        frame_form,
        text="Guardar Paciente",
        command=self.crear_paciente,
        
    ).grid(row=0, column=8, sticky="w", padx=5, pady=2)

    cols = ("id_paciente", "id_usuario", "nombre", "telefono", "estado")
    self.tree_pacientes = ttk.Treeview(
        self.tab_pacientes, columns=cols, show="headings"
    )
    for col in cols:
      self.tree_pacientes.heading(col, text=col.capitalize())
    self.tree_pacientes.pack(fill="both", expand=True, padx=10, pady=5)

    self.cargar_pacientes()

  def cargar_pacientes(self):
    try:
      res = requests.get(
          f"{USERS_SERVICE_URL}/api/usuarios/pacientes",
          headers=self.headers,
          timeout=1,
      )
      if res.status_code == 200:
        for row in self.tree_pacientes.get_children():
          self.tree_pacientes.delete(row)
        for p in res.json():
          self.tree_pacientes.insert(
              "",
              "end",
              values=(
                  p.get("id_paciente"),
                  p.get("id_usuario"),
                  p.get("nombre"),
                  p.get("telefono"),
                  p.get("estado"),
              ),
          )
    except Exception as e:
      print(f"Error cargando pacientes: {e}")

  def crear_paciente(self):
    id_user_val = self.p_id_usuario_pac.get().strip()
    
    payload = {
        "id_user": int(id_user_val) if id_user_val.isdigit() else None,
        "nombre": self.p_nombre.get().strip(),
        "telefono": self.p_telefono.get().strip(),
        "estado": self.p_estado.get().strip() or "ACTIVO",
    }
    try:
      res = requests.post(
          f"{USERS_SERVICE_URL}/api/usuarios/pacientes",
          json=payload,
          headers=self.headers,
          timeout=1,
      )
      if res.status_code in (200, 201):
        messagebox.showinfo("Éxito", "Paciente creado correctamente.")
        self.cargar_pacientes()
      else:
        messagebox.showerror("Error", res.json().get("error", "No se pudo crear"))
    except Exception as e:
      messagebox.showerror("Error", str(e))

  # ==========================================
  # PESTAÑA DOCTORES
  # ==========================================
  def build_doctores_tab(self):
    frame_form = ttk.LabelFrame(
            self.tab_doctores, text=" Registrar/Editar Doctor ", padding=10
        )
    frame_form.pack(fill="x", padx=10, pady=5)

    ttk.Label(frame_form, text="id_usuario (opc):").grid(row=0, column=0, sticky="w")
    self.p_id_usuario_pac = ttk.Entry(frame_form, width=10)
    self.p_id_usuario_pac.grid(row=0, column=1, padx=5, pady=2)
    
    ttk.Label(frame_form, text="Nombre:").grid(row=0, column=2, sticky="w")
    self.p_nombre = ttk.Entry(frame_form)
    self.p_nombre.grid(row=0, column=3, padx=5, pady=2)
    
    ttk.Label(frame_form, text="Especialidad:").grid(row=0, column=4, sticky="w")
    self.p_telefono = ttk.Entry(frame_form)
    self.p_telefono.grid(row=0, column=5, padx=5, pady=2)
    
    ttk.Button(
            frame_form, 
            text="Guardar Doctor", 
            command='self.crear_doctor', 
            
        ).grid(row=0, column=6, sticky="w", padx=5, pady=2)
    
    cols = ("id_doctor", "nombre", "especialidad")
    self.tree_doctores = ttk.Treeview(
        self.tab_doctores, columns=cols, show="headings"
    )
    for col in cols:
      self.tree_doctores.heading(col, text=col.capitalize())
    self.tree_doctores.pack(fill="both", expand=True, padx=10, pady=10)

    self.cargar_doctores()

  def cargar_doctores(self):
    try:
      res = requests.get(
          f"{USERS_SERVICE_URL}/api/usuarios/doctores",
          headers=self.headers,
          timeout=1,
      )
      if res.status_code == 200:
        for row in self.tree_doctores.get_children():
          self.tree_doctores.delete(row)
        for d in res.json():
          self.tree_doctores.insert(
              "",
              "end",
              values=(
                  d.get("id_doctor"),
                  d.get("nombre"),
                  d.get("especialidad"),
              ),
          )
    except Exception as e:
      print(f"Error cargando doctores: {e}")

    def crear_doctor(self):
        id_user_val = self.p_id_usuario_pac.get().strip()
        
        payload = {
            "id_user": int(id_user_val) if id_user_val.isdigit() else None,
            "nombre": self.p_nombre.get().strip(),
            "especialidad": self.p_telefono.get().strip(),
            
        }
        try:
          res = requests.post(
              f"{USERS_SERVICE_URL}/api/usuarios/doctores",
              json=payload,
              headers=self.headers,
              timeout=1,
          )
          if res.status_code in (200, 201):
            messagebox.showinfo("Éxito", "Doctor creado correctamente.")
            self.cargar_doctores()
          else:
            messagebox.showerror("Error", res.json().get("error", "No se pudo crear"))
        except Exception as e:
          messagebox.showerror("Error", str(e))

  # ==========================================
  # PESTAÑA CENTROS / CLÍNICAS
  # ==========================================
  def build_centros_tab(self):
    frame_form = ttk.LabelFrame(
            self.tab_centros, text=" Registrar/Editar Centro/Clinica ", padding=10
        )
    frame_form.pack(fill="x", padx=10, pady=5)
        
    ttk.Label(frame_form, text="Nombre:").grid(row=0, column=0, sticky="w")
    self.p_nombre = ttk.Entry(frame_form)
    self.p_nombre.grid(row=0, column=1, padx=5, pady=2)
    
    ttk.Label(frame_form, text="Direccion:").grid(row=0, column=2, sticky="w")
    self.p_direccion = ttk.Entry(frame_form)
    self.p_direccion.grid(row=0, column=3, padx=5, pady=2)
    
    ttk.Button(
            frame_form, 
            text="Guardar Centro/Clinica", 
            command=self.crear_centro, 
            
        ).grid(row=0, column=4, sticky="w", padx=5, pady=2)
    
    
    
    cols = ("id_centro", "nombre", "direccion")
    self.tree_centros = ttk.Treeview(
        self.tab_centros, columns=cols, show="headings"
    )
    for col in cols:
      self.tree_centros.heading(col, text=col.capitalize())
    self.tree_centros.pack(fill="both", expand=True, padx=10, pady=10)

    self.cargar_centros()

  def cargar_centros(self):
    try:
      res = requests.get(
          f"{USERS_SERVICE_URL}/api/usuarios/centros",
          headers=self.headers,
          timeout=1,
      )
      if res.status_code == 200:
        for row in self.tree_centros.get_children():
          self.tree_centros.delete(row)
        for c in res.json():
          self.tree_centros.insert(
              "",
              "end",
              values=(
                  c.get("id_centro"),
                  c.get("nombre"),
                  c.get("direccion"),
              ),
          )
    except Exception as e:
      print(f"Error cargando centros: {e}")

  def crear_centro(self):
      id_user_val = self.p_id_usuario_pac.get().strip()
      
      payload = {
          "nombre": self.p_nombre.get().strip(),
          "direccion": self.p_direccion.get().strip(),
          
      }
      try:
        res = requests.post(
            f"{USERS_SERVICE_URL}/api/usuarios/centros",
            json=payload,
            headers=self.headers,
            timeout=1,
        )
        if res.status_code in (200, 201):
          messagebox.showinfo("Éxito", "Centro/Clinica creado correctamente.")
          self.cargar_centros()
        else:
          messagebox.showerror("Error", res.json().get("error", "No se pudo crear"))
      except Exception as e:
        messagebox.showerror("Error", str(e))