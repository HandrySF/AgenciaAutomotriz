import tkinter as tk
from tkinter import ttk
from crea_cuenta import ventana_registro 
from login import ventana_login

def abrir_login():
    ventana_login(root)

def abrir_registro():
    ventana_registro()

# Ventana principal
root = tk.Tk()
root.title("Agencia Automotriz - Sistema de Gestión")
root.geometry("650x550")
root.resizable(False, False)
root.configure(bg="#0c1c2c")  # Azul oscuro metalizado

# Estilo moderno automotriz
style = ttk.Style()
style.theme_use("clam")

# Configuración global de estilos
style.configure(
    "TButton",
    font=("Montserrat", 11, "bold"),
    padding=12,
    foreground="white",
    borderwidth=0,
    focusthickness=3,
    focuscolor="#d92323"
)

style.map(
    "TButton",
    background=[
        ("active", "#c62e2e"), 
        ("pressed", "#a01515"),
        ("!disabled", "#d92323")  # Rojo automotriz
    ]
)

style.configure(
    "Header.TLabel",
    font=("Montserrat", 26, "bold"),
    background="#0c1c2c",
    foreground="#ffffff"
)

style.configure(
    "Subtitle.TLabel",
    font=("Montserrat", 12),
    background="#0c1c2c",
    foreground="#a0b0c0"
)

style.configure(
    "Footer.TLabel",
    font=("Montserrat", 9),
    background="#0c1c2c",
    foreground="#5a6b7c"
)

# Frame decorativo superior (como un capó de automóvil)
header_frame = tk.Frame(root, bg="#d92323", height=8)
header_frame.pack(fill=tk.X)

# Contenedor principal
main_frame = tk.Frame(root, bg="#0c1c2c")
main_frame.pack(expand=True, fill=tk.BOTH, padx=40, pady=20)

# Logo con efecto cromado
logo_label = ttk.Label(
    main_frame, 
    text="⚙️ AUTOMOTRIZ PREMIUM ⚙️", 
    style="Header.TLabel"
)
logo_label.pack(pady=(20, 10))

# Detalle decorativo (línea de diseño)
detail_frame = tk.Frame(main_frame, bg="#d92323", height=3, width=200)
detail_frame.pack(pady=5)

# Texto de bienvenida
welcome_label = ttk.Label(
    main_frame, 
    text="Sistema Integral de Gestión Comercial", 
    style="Subtitle.TLabel"
)
welcome_label.pack(pady=(0, 30))

# Panel de botones (como un salpicadero)
dashboard_frame = ttk.Frame(main_frame, style="TFrame")
dashboard_frame.pack(pady=20)

btn_login = ttk.Button(
    dashboard_frame, 
    text="INICIAR SESIÓN", 
    command=abrir_login,
    width=18
)
btn_login.pack(side=tk.LEFT, padx=15, pady=10)

btn_register = ttk.Button(
    dashboard_frame, 
    text="REGISTRAR CUENTA", 
    command=abrir_registro,
    width=20
)
btn_register.pack(side=tk.LEFT, padx=15, pady=10)

# Footer con efecto carbono
footer_frame = tk.Frame(root, bg="#111f2c", height=40)
footer_frame.pack(side=tk.BOTTOM, fill=tk.X)

footer_label = ttk.Label(
    footer_frame, 
    text="© 2025 AUTOMOTRIZ PREMIUM | Sistema de Gestión Comercial", 
    style="Footer.TLabel"
)
footer_label.pack(pady=10)

# Detalle decorativo inferior (como un difusor)
diffuser_frame = tk.Frame(root, bg="#d92323", height=6)
diffuser_frame.pack(side=tk.BOTTOM, fill=tk.X)

root.mainloop()