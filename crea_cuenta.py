import tkinter as tk
from tkinter import ttk, messagebox
from conexion import MongoDB
from datetime import datetime
from tkcalendar import DateEntry

def ventana_registro():
    registro_window = tk.Toplevel()
    registro_window.title("Registro de Cuenta - Automotriz Premium")
    registro_window.geometry("600x750")
    registro_window.resizable(False, False)
    registro_window.configure(bg="#0c1c2c")  # Fondo azul oscuro metalizado

    # Variables
    var_nombre = tk.StringVar()
    var_apellidos = tk.StringVar()
    var_rol = tk.StringVar(value="vendedor")
    var_email = tk.StringVar()
    var_password = tk.StringVar()
    var_confirm_password = tk.StringVar()
    var_telefono = tk.StringVar()
    var_direccion = tk.StringVar()
    var_fecha = tk.StringVar()

    # Registrar
    def registrar_usuario():
        if var_password.get() != var_confirm_password.get():
            messagebox.showerror("Error", "Las contraseñas no coinciden")
            return
        try:
            db = MongoDB().get_db()
            fecha_seleccionada = datetime.strptime(var_fecha.get(), "%m/%d/%y")
            nuevo_usuario = {
                "nombre": var_nombre.get(),
                "apellidos": var_apellidos.get(),
                "rol": var_rol.get(),
                "fecha_contratacion": fecha_seleccionada if var_rol.get() != "cliente" else datetime.now(),
                "salario_base": 7000.0 if var_rol.get() == "vendedor" else 3000.0,
                "email": var_email.get(),
                "passwd": var_password.get(),
                "telefono": var_telefono.get() or None,
                "direccion": var_direccion.get() or None
            }
            if var_rol.get() == "cliente":
                db.clientes.insert_one({
                    "nombre": var_nombre.get(),
                    "apellidos": var_apellidos.get(),
                    "rol": "cliente",
                    "fecha_nacimiento": fecha_seleccionada,
                    "email": var_email.get(),
                    "passwd": var_password.get(),
                    "telefono": var_telefono.get(),
                    "direccion": var_direccion.get()
                })
            else:
                db.empleados.insert_one(nuevo_usuario)
            messagebox.showinfo("Éxito", "Usuario registrado correctamente")
            registro_window.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo registrar: {e}")

    def cambiar_label_fecha(event=None):
        if var_rol.get() == "cliente":
            label_fecha.config(text="Fecha de Nacimiento:")
        else:
            label_fecha.config(text="Fecha de Ingreso:")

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
        padding=5,
        borderwidth=1,
        relief="flat"
    )
    
    style.map(
        "TEntry",
        fieldbackground=[("focus", "#1a3a52")],
        bordercolor=[("focus", "#d92323")]
    )
    
    style.configure(
        "TCombobox",
        fieldbackground="#15293c",
        foreground="white",
        selectbackground="#15293c",
        selectforeground="white"
    )
    
    style.map(
        "TCombobox",
        fieldbackground=[("readonly", "#15293c")],
        selectbackground=[("readonly", "#1a3a52")]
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
        "Header.TLabel",
        font=("Montserrat", 18, "bold"),
        background="#0c1c2c",
        foreground="#ffffff"
    )
    
    style.configure(
        "Date.TEntry",
        fieldbackground="#15293c",
        foreground="white",
        bordercolor="#d92323",
        arrowcolor="#d92323"
    )

    # Header decorativo
    header_frame = tk.Frame(registro_window, bg="#d92323", height=8)
    header_frame.pack(fill=tk.X)

    # Contenedor principal
    main_frame = tk.Frame(registro_window, bg="#0c1c2c")
    main_frame.pack(expand=True, fill=tk.BOTH, padx=40, pady=20)

    # Título
    ttk.Label(
        main_frame, 
        text="REGISTRO DE CUENTA",
        style="Header.TLabel"
    ).pack(pady=(0, 20))

    # Detalle decorativo
    detail_frame = tk.Frame(main_frame, bg="#d92323", height=2, width=300)
    detail_frame.pack(pady=(0, 20))

    # Contenedor de formulario
    form_frame = tk.Frame(main_frame, bg="#0c1c2c")
    form_frame.pack(fill=tk.BOTH, expand=True)

    # Campos del formulario
    campos = [
        ("Nombre", var_nombre),
        ("Apellidos", var_apellidos),
        ("Email", var_email),
        ("Contraseña", var_password, True),
        ("Confirmar Contraseña", var_confirm_password, True),
        ("Teléfono", var_telefono),
        ("Dirección", var_direccion)
    ]

    for i, (texto, variable, *opciones) in enumerate(campos):
        row_frame = tk.Frame(form_frame, bg="#0c1c2c")
        row_frame.pack(fill=tk.X, pady=8)
        
        ttk.Label(
            row_frame, 
            text=f"{texto}:",
            width=20,
            anchor=tk.W
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        show = "*" if opciones and opciones[0] else ""
        ttk.Entry(
            row_frame, 
            textvariable=variable, 
            show=show, 
            width=30
        ).pack(side=tk.RIGHT, expand=True)

    # Rol
    rol_frame = tk.Frame(form_frame, bg="#0c1c2c")
    rol_frame.pack(fill=tk.X, pady=8)
    
    ttk.Label(
        rol_frame, 
        text="Rol:",
        width=20,
        anchor=tk.W
    ).pack(side=tk.LEFT, padx=(0, 10))
    
    combo_rol = ttk.Combobox(
        rol_frame,
        textvariable=var_rol,
        values=["secretaria", "vendedor", "cliente"],
        state="readonly",
        width=28
    )
    combo_rol.pack(side=tk.RIGHT, expand=True)
    combo_rol.bind('<<ComboboxSelected>>', cambiar_label_fecha)

    # Fecha
    fecha_frame = tk.Frame(form_frame, bg="#0c1c2c")
    fecha_frame.pack(fill=tk.X, pady=8)
    
    label_fecha = ttk.Label(
        fecha_frame, 
        text="Fecha de Ingreso:",
        width=20,
        anchor=tk.W
    )
    label_fecha.pack(side=tk.LEFT, padx=(0, 10))
    
    date_picker = DateEntry(
        fecha_frame,
        width=26,
        background='#d92323',
        foreground='white',
        borderwidth=2,
        date_pattern='mm/dd/yy',
        textvariable=var_fecha,
        style="Date.TEntry"
    )
    date_picker.pack(side=tk.RIGHT, expand=True)

    # Botón registrar
    btn_frame = tk.Frame(form_frame, bg="#0c1c2c")
    btn_frame.pack(pady=30, fill=tk.X)
    
    btn_registrar = ttk.Button(
        btn_frame, 
        text="CREAR CUENTA",
        command=registrar_usuario,
        style="Red.TButton",
        width=20
    )
    btn_registrar.pack()

    # Footer con efecto carbono
    footer_frame = tk.Frame(registro_window, bg="#111f2c", height=40)
    footer_frame.pack(side=tk.BOTTOM, fill=tk.X)
    
    ttk.Label(
        footer_frame, 
        text="© 2025 AUTOMOTRIZ PREMIUM | Todos los derechos reservados",
        font=("Montserrat", 8),
        background="#111f2c",
        foreground="#5a6b7c"
    ).pack(pady=10)

    # Detalle decorativo inferior
    diffuser_frame = tk.Frame(registro_window, bg="#d92323", height=6)
    diffuser_frame.pack(side=tk.BOTTOM, fill=tk.X)

def abrir_registro():
    ventana_registro()