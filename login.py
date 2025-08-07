import tkinter as tk
from tkinter import ttk, messagebox
from conexion import MongoDB
from crea_cuenta import abrir_registro
from dashboard import abrir_dashboard

def ventana_login(root):
    login_window = tk.Toplevel(root)
    login_window.title("Login - Automotriz Premium")
    login_window.geometry("500x500")
    login_window.resizable(False, False)
    login_window.configure(bg="#0c1c2c")  # Fondo azul oscuro metalizado
    
    # Variables para campos
    var_email = tk.StringVar()
    var_password = tk.StringVar()
    
    # Estilo automotriz premium
    style = ttk.Style()
    style.theme_use("clam")
    
    # Configuración de estilos
    style.configure(
        "TLabel",
        background="#0c1c2c",
        foreground="#e0e7ff",
        font=("Montserrat", 10)
    )
    
    style.configure(
        "TEntry",
        fieldbackground="#15293c",
        foreground="white",
        font=("Montserrat", 10),
        padding=8,
        borderwidth=1,
        relief="flat"
    )
    
    style.map(
        "TEntry",
        fieldbackground=[("focus", "#1a3a52")],
        bordercolor=[("focus", "#d92323")]
    )
    
    style.configure(
        "Red.TButton",
        font=("Montserrat", 11, "bold"),
        padding=10,
        foreground="white",
        background="#d92323",  # Rojo automotriz
        borderwidth=0,
        focusthickness=3,
        focuscolor="#d92323"
    )
    
    style.map(
        "Red.TButton",
        background=[
            ("active", "#c62e2e"), 
            ("pressed", "#a01515"),
            ("!disabled", "#d92323")
        ]
    )
    
    style.configure(
        "Link.TButton",
        font=("Montserrat", 9, "underline"),
        foreground="#4ca6ff",
        background="#0c1c2c",
        borderwidth=0,
        padding=0
    )
    
    style.map(
        "Link.TButton",
        foreground=[("active", "#2d8cff")]
    )
    
    style.configure(
        "Header.TLabel",
        font=("Montserrat", 18, "bold"),
        background="#0c1c2c",
        foreground="#ffffff"
    )
    
    style.configure(
        "Subtitle.TLabel",
        font=("Montserrat", 10),
        background="#0c1c2c",
        foreground="#a0b0c0"
    )

    # Header decorativo
    header_frame = tk.Frame(login_window, bg="#d92323", height=8)
    header_frame.pack(fill=tk.X)

    # Contenedor principal
    main_frame = tk.Frame(login_window, bg="#0c1c2c")
    main_frame.pack(expand=True, fill=tk.BOTH, padx=50, pady=40)
    
    # Logo
    logo_label = ttk.Label(
        main_frame, 
        text="⚙️ AUTOMOTRIZ PREMIUM ⚙️", 
        font=("Montserrat", 20, "bold"),
        background="#0c1c2c",
        foreground="white"
    )
    logo_label.pack(pady=(0, 20))
    
    # Detalle decorativo
    detail_frame = tk.Frame(main_frame, bg="#d92323", height=3, width=200)
    detail_frame.pack(pady=(0, 30))

    # Título
    ttk.Label(
        main_frame, 
        text="INICIO DE SESIÓN",
        style="Header.TLabel"
    ).pack(pady=(0, 10))
    
    ttk.Label(
        main_frame, 
        text="Ingrese sus credenciales para acceder",
        style="Subtitle.TLabel"
    ).pack(pady=(0, 30))

    # Contenedor de formulario
    form_frame = tk.Frame(main_frame, bg="#0c1c2c")
    form_frame.pack(fill=tk.BOTH, expand=True)

    # Campo Email
    email_frame = tk.Frame(form_frame, bg="#0c1c2c")
    email_frame.pack(fill=tk.X, pady=12)
    
    ttk.Label(
        email_frame, 
        text="Email:",
        width=15,
        anchor=tk.W
    ).pack(side=tk.LEFT, padx=(0, 10))
    
    ttk.Entry(
        email_frame, 
        textvariable=var_email, 
        width=30
    ).pack(side=tk.RIGHT, expand=True)

    # Campo Contraseña
    pass_frame = tk.Frame(form_frame, bg="#0c1c2c")
    pass_frame.pack(fill=tk.X, pady=12)
    
    ttk.Label(
        pass_frame, 
        text="Contraseña:",
        width=15,
        anchor=tk.W
    ).pack(side=tk.LEFT, padx=(0, 10))
    
    ttk.Entry(
        pass_frame, 
        textvariable=var_password, 
        show="*", 
        width=30
    ).pack(side=tk.RIGHT, expand=True)

    # Función de autenticación
    def autenticar():
        email = var_email.get()
        password = var_password.get()
        
        if not email or not password:
            messagebox.showerror("Error", "Todos los campos son obligatorios")
            return
            
        try:
            db = MongoDB().get_db()
        
            # Buscar en empleados
            usuario = db.empleados.find_one({"email": email, "passwd": password})
            rol = ""
        
            if usuario:
                rol = usuario['rol']  # "secretaria" o "vendedor"
            else:
                # Buscar en clientes
                usuario = db.clientes.find_one({"email": email, "passwd": password})
                if usuario:
                    rol = "cliente"
        
            if usuario:
                messagebox.showinfo("Éxito", f"Bienvenid@ {usuario['nombre']}")
                login_window.destroy()
                abrir_dashboard(rol, usuario)  # Pasar el rol específico

            else:
                messagebox.showerror("Error", "Credenciales inválidas")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error de conexión: {str(e)}")
    
    # Botón de login
    btn_frame = tk.Frame(form_frame, bg="#0c1c2c")
    btn_frame.pack(pady=30, fill=tk.X)
    
    btn_login = ttk.Button(
        btn_frame, 
        text="INICIAR SESIÓN", 
        command=autenticar,
        style="Red.TButton",
        width=20
    )
    btn_login.pack()

    # Enlace a registro
    reg_frame = tk.Frame(form_frame, bg="#0c1c2c")
    reg_frame.pack(fill=tk.X, pady=15)
    
    ttk.Label(
        reg_frame, 
        text="¿No tienes cuenta?",
        style="Subtitle.TLabel"
    ).pack(side=tk.LEFT, padx=(0, 5))
    
    ttk.Button(
        reg_frame, 
        text="Regístrate aquí", 
        command=lambda: [login_window.destroy(), abrir_registro()],
        style="Link.TButton"
    ).pack(side=tk.LEFT)

    # Footer con efecto carbono
    footer_frame = tk.Frame(login_window, bg="#111f2c", height=40)
    footer_frame.pack(side=tk.BOTTOM, fill=tk.X)
    
    ttk.Label(
        footer_frame, 
        text="© 2025 AUTOMOTRIZ PREMIUM | Sistema de Gestión Comercial",
        font=("Montserrat", 8),
        background="#111f2c",
        foreground="#5a6b7c"
    ).pack(pady=10)

    # Detalle decorativo inferior
    diffuser_frame = tk.Frame(login_window, bg="#d92323", height=6)
    diffuser_frame.pack(side=tk.BOTTOM, fill=tk.X)