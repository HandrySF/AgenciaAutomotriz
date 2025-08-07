import tkinter as tk
from tkinter import ttk
from tkinter import font as tkfont

def abrir_dashboard(rol, usuario):
    dashboard = tk.Tk()
    dashboard.title(f"Dashboard - Automotriz Premium")
    dashboard.geometry("1300x950")
    dashboard.configure(bg="#0c1c2c")  # Fondo azul oscuro metalizado
    
    # Estilo automotriz premium
    style = ttk.Style()
    style.theme_use("clam")
    
    # Configuración de estilos
    style.configure(
        "TFrame",
        background="#0c1c2c"
    )
    
    style.configure(
        "Carbon.TFrame",
        background="#111f2c"  # Efecto fibra de carbono
    )
    
    style.configure(
        "Red.TButton",
        font=("Montserrat", 10, "bold"),
        padding=8,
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
        "Nav.TButton",
        font=("Montserrat", 10, "bold"),
        padding=10,
        foreground="white",
        background="#15293c",  # Azul medio
        borderwidth=0
    )
    
    style.map(
        "Nav.TButton",
        background=[
            ("active", "#1a3a52"), 
            ("pressed", "#0c1c2c"),
            ("selected", "#d92323")
        ]
    )
    
    style.configure(
        "Header.TLabel",
        font=("Montserrat", 12, "bold"),
        background="#111f2c",
        foreground="white"
    )
    
    style.configure(
        "Title.TLabel",
        font=("Montserrat", 16, "bold"),
        background="#0c1c2c",
        foreground="white"
    )
    
    style.configure(
        "Subtitle.TLabel",
        font=("Montserrat", 10),
        background="#0c1c2c",
        foreground="#a0b0c0"
    )
    
    style.configure(
        "Content.TFrame",
        background="#15293c",
        relief="flat",
        borderwidth=0
    )

    # Header decorativo
    header_frame = tk.Frame(dashboard, bg="#d92323", height=8)
    header_frame.pack(fill=tk.X)

    # Barra de estado superior (efecto fibra de carbono)
    status_frame = ttk.Frame(dashboard, style="Carbon.TFrame", padding=(20, 10))
    status_frame.pack(fill=tk.X)
    
    # Información del usuario
    user_info = ttk.Label(
        status_frame, 
        text=f"⚙️ {usuario['nombre']} {usuario['apellidos']} | Rol: {rol.capitalize()}",
        style="Header.TLabel"
    )
    user_info.pack(side=tk.LEFT)
    
    # Botón de cerrar sesión
    btn_logout = ttk.Button(
        status_frame, 
        text="CERRAR SESIÓN", 
        command=dashboard.destroy,
        style="Red.TButton",
        width=15
    )
    btn_logout.pack(side=tk.RIGHT)

    # Contenedor principal (navegación + contenido)
    main_frame = ttk.Frame(dashboard)
    main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

    # Panel de navegación (sidebar)
    nav_frame = ttk.Frame(main_frame, width=200, style="Carbon.TFrame")
    nav_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
    
    # Logo en la barra de navegación
    logo_frame = ttk.Frame(nav_frame, style="Carbon.TFrame")
    logo_frame.pack(fill=tk.X, pady=15)
    
    ttk.Label(
        logo_frame, 
        text="AUTOMOTRIZ PREMIUM",
        font=("Montserrat", 14, "bold"),
        background="#111f2c",
        foreground="white"
    ).pack(pady=5)
    
    ttk.Label(
        logo_frame, 
        text="Sistema de Gestión",
        font=("Montserrat", 9),
        background="#111f2c",
        foreground="#a0b0c0"
    ).pack(pady=(0, 15))
    
    # Separador decorativo
    nav_separator = tk.Frame(nav_frame, bg="#d92323", height=2)
    nav_separator.pack(fill=tk.X, padx=10, pady=5)

    # Área de contenido principal
    content_frame = ttk.Frame(main_frame, style="Content.TFrame")
    content_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
    
    # Título del área de contenido
    content_header = ttk.Frame(content_frame, style="Content.TFrame")
    content_header.pack(fill=tk.X, padx=20, pady=20)
    
    title_label = ttk.Label(
        content_header, 
        text="",
        style="Title.TLabel"
    )
    title_label.pack(side=tk.LEFT)
    
    # Función para cargar módulos según rol
    def cargar_modulo(modulo):
        # Limpiar contenido actual
        for widget in content_frame.winfo_children():
            if widget != content_header:  # Mantener el header
                widget.destroy()
        
        # Actualizar título
        title_label.config(text=modulo)
        
        # Contenedor para el contenido del módulo
        module_frame = ttk.Frame(content_frame, style="Content.TFrame")
        module_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        # Módulos para SECRETARÍA
        if rol == "secretaria":
            if modulo == "Registrar Autos":
                from crud_autos import mostrar_crud_autos
                mostrar_crud_autos(module_frame)
            elif modulo == "Ventas Globales":
                from total_ventas import mostrar_crud_ventas
                mostrar_crud_ventas(module_frame)
            elif modulo == "Comisiones":
                from crud_comisiones import mostrar_crud_comisiones
                mostrar_crud_comisiones(module_frame)
                
        # Módulos para VENDEDOR
        elif rol == "vendedor":
            if modulo == "Vender Auto":
                from crud_ventas import mostrar_crud_ventas
                mostrar_crud_ventas(module_frame, usuario['_id'])
            elif modulo == "Mis Ventas":
                from mis_ventas import mostrar_mis_ventas
                mostrar_mis_ventas(module_frame, usuario['_id'])
            elif modulo == "Mis Comisiones":
                from crud_comisiones import mostrar_crud_comisiones
                mostrar_crud_comisiones(module_frame, usuario['_id'])
        
        # Módulos para CLIENTE
        elif rol == "cliente":
            if modulo == "Autos Disponibles":
                from catalogo_clientes import mostrar_catalogo_autos
                mostrar_catalogo_autos(module_frame)
            elif modulo == "Mis Compras":
                from historial_compras import mostrar_historial_compras
                mostrar_historial_compras(module_frame, usuario['_id'])
    
    # Opciones según rol
    if rol == "secretaria":
        botones = ["Registrar Autos", "Ventas Globales", "Comisiones"]
    elif rol == "vendedor":
        botones = ["Vender Auto", "Mis Ventas", "Mis Comisiones"]
    elif rol == "cliente":
        botones = ["Autos Disponibles", "Mis Compras"]
    
    # Crear botones de navegación
    nav_buttons = []
    for texto in botones:
        btn = ttk.Button(
            nav_frame,
            text=texto.upper(),
            style="Nav.TButton",
            width=20,
            command=lambda t=texto: cargar_modulo(t)
        )
        btn.pack(fill=tk.X, padx=20, pady=8)
        nav_buttons.append(btn)
    
    # Footer con efecto carbono
    footer_frame = tk.Frame(dashboard, bg="#111f2c", height=40)
    footer_frame.pack(side=tk.BOTTOM, fill=tk.X)
    
    ttk.Label(
        footer_frame, 
        text="© 2025 AUTOMOTRIZ PREMIUM | Sistema de Gestión Comercial",
        font=("Montserrat", 8),
        background="#111f2c",
        foreground="#5a6b7c"
    ).pack(pady=10)

    # Detalle decorativo inferior
    diffuser_frame = tk.Frame(dashboard, bg="#d92323", height=6)
    diffuser_frame.pack(side=tk.BOTTOM, fill=tk.X)
    
    # Cargar módulo inicial
    cargar_modulo(botones[0])
    
    # Resaltar el botón activo
    def set_active_button(btn_index):
        for i, btn in enumerate(nav_buttons):
            if i == btn_index:
                btn.state(['pressed', '!disabled'])  # Simular estado activo
            else:
                btn.state(['!pressed'])
    
    # Configurar evento para cambiar el estado del botón
    for i, btn in enumerate(nav_buttons):
        btn.configure(command=lambda idx=i, t=botones[i]: [set_active_button(idx), cargar_modulo(t)])
    
    # Activar el primer botón
    set_active_button(0)
    
    dashboard.mainloop()