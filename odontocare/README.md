 # Esquema del proyecto

odontocare-project/       
│  
├── 📁 service-usuarios/    # Microservicio 1: Auth y Administración (Pacientes, Doctores, Centros, Usuarios)   
│---- ├── 📁 app/  
│---- │------├── __init__.py                  # Fábrica de Flask (create_app)  
│---- │------├── 📁 blueprints/   
│---- │------│-----├── __init__.py  
│---- │------│-----├── auth_bp.py        # Login, generación de JWT   
│---- │------│-----└── admin_bp.py       # CRUD de Pacientes, Doctores, Centros y Usuarios  
│---- │------├── 📁 models/  
│---- │------│-----├── __init__.py   
│---- │------│-----└── models.py         # Modelos SQLAlchemy: Usuario, Paciente, Doctor, Centro  
│---- │------└── 📁 utils/  
│---- │-------------└── decorators.py     # Decoradores para verificar token y roles (Admin, etc.)   
│---- ├── 📁instance/  
│---- │-----└── database.db                   # Base de datos SQLite local (para desarrollo)      
|-----├── app.py                                     # Arranca el servidor  
│-----└──Dockerfile  
│   
├── 📁 service-citas/             # Microservicio 2: Gestión Operativa de Citas Médicas  
│-----├── 📁 app/  
│-----│-----├── __init__.py           # Fábrica de Flask  
│-----│-----├── 📁 blueprints/  
│-----│-----│-----├── __init__.py  
│-----│-----│-----└── citas_bp.py       # Agendar, listar, cancelar y validar reglas de negocio  
│-----│-----├── 📁 models/  
│-----│-----│-----├── __init__.py  
│-----│-----│-----└── models.py         # Modelo SQLAlchemy: Cita (valida contra endpoints externos)  
│-----│-----└── 📁 services  
│-----├── 📁instance/  
│-----│-----└── citas.db              # Base de datos SQLite local (aislada del microservicio 1)    
| -----├── app.py                       # Arranca el servidor  
│-----└──Dockerfile  
│  
├── 📁 client-tkinter/            # Cliente Gráfico (Tkinter) + Script de carga inicial  
│-----├── 📁 assets/                # Imágenes, iconos (opcional)  
│-----├── 📁 views/                 # Pantallas de la app de escritorio (Login, Admin, Citas)  
│-----│-----├── __init__.py  
│-----│-----├── login_window.py        # Ventana de Autenticación  
│-----│-----├── admin_window.py        # Panel de control (crear doctores, centros, pacientes, usuarios)  
│-----│-----└── citas_window.py        # Agenda y creación/cancelación de citas  
│-----└── client.py                   # Punto de entrada de la aplicación Tkinter  
│   
├── carga_inicial.py          # Script automatizado (lee datos.csv y puebla el sistema vía API)  
├── datos.csv                 # Archivo de prueba con datos ficticios  
├── requirements.txt  
├── docker-compose.yml            # Orquestador para levantar ambos microservicios a la vez  
└── README.md                     # Instrucciones generales del proyecto

# DESCRIPCION DEL PROYECTO
Se trata de diseñar una API Rest con Flask que tenga dos servicios : Service-Usuarios y Service-Citas.  
Ademas debe tener un Cliente externo que sera el que haga las peticiones  y se encargara de presentar los datos.  

Carda servicio dispone de su propia base de datos, asi como su propia app.py que se encarga de arrancar el servidor correspondiente.  
El servicio de usuarios tiene la mision de gestionar el login, permisos, la creacion de usuarios, pacientes, doctores y centros.
El servicio de citas gestiona la creacion y listado de citas (creacion y listado si el usuario actual es un paciente, y listado solo de las citas propias si el usuario actual es un doctor).) 

Esta aplicacion no necesita instalacion. simplemente con copiar el  contenido del repositorio en un carpeta local.

La ejecucion consiste en arrancar dos terminales, una en el servicio de usuarios y otra en el servicio de citas. Una vez arrancadas estas terminales, se debe arrancar el correspondiente app.py  siguiendo el siguiente ejemplo:

Terminal situado en servicio de usuarios:  /service-usuarios/ python app.py
Terminal situado en servicio de citas: /service-citas/python app.py

Esto hara que se arranquen los correspondientes servidores.

Una vez arrancados los servidores, debemos ejecutar client.py desde     📁 client-tkinter/

En la primera en la primera vez que se ejecute la aplicacion, base de datos de usuarios estara en blanco (con las tablas creadas pero sin registros)

Y tendremos que ejecutar TRAS EL ARRANQUE DE LOS SERVIDORES el escript carga_inicial.py que creara el usuario root  en la tabla usuarios (los datos estan contenidos en el fichero datos.csv. Este primer usuario tiene rol de administrador y sera el que pueda iniciar la creacion de nuevos usuarios con los roles: admin, secretario/a, paciente, doctor. A continuacion debemos ejecutar client.py desde     📁 client-tkinter/        
Los roles admin y secretario/a tendras acceso completo a la ventana principal de service_usuarios por lo tanto veran dos pestañas en esta ventana: ⚙️ Administración (Usuarios/Doctores/Centros/Pacientes)   y                📅 Gestión de Citas.
Los roles paciente y doctor solo veran la pestaña 📅 Gestión de Citas.

# Imagenes de las vistas:

## Ventana del login:

![alt text](login.png)


## Ventana principal cuando el rol es admin o secretario/a:

![alt text](principal.png)


## Ventana principal cuando el rol es paciente o doctor:

![alt text](principal1.png)