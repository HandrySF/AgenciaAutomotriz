import tkinter as tk
from tkinter import ttk, messagebox
from conexion import MongoDB

def mostrar_catalogo_autos(parent):
    # Estilo general tipo automotriz
    style = ttk.Style()
    style.theme_use("clam")
    style.configure("TFrame", background="#0c1c2c")
    style.configure("TLabel", background="#0c1c2c", font=("Segoe UI", 10))
    style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"), background="#0d47a1", foreground="white")
    style.configure("Treeview", font=("Segoe UI", 10), rowheight=26)
    style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=6)
    style.map("TButton", background=[("active", "#d92323")], foreground=[("active", "white")])

    frame = ttk.Frame(parent, padding=20)
    frame.pack(fill=tk.BOTH, expand=True)

    # Variables
    var_filtro = tk.StringVar(value="marca")

    # Filtro de búsqueda
    filter_frame = ttk.Frame(frame)
    filter_frame.pack(fill=tk.X, pady=10)

    ttk.Label(filter_frame, text="Buscar por:", font=("Segoe UI", 10)).pack(side=tk.LEFT, padx=5)

    combo_filtro = ttk.Combobox(
        filter_frame,
        textvariable=var_filtro,
        values=["marca", "modelo", "anio", "precio"],
        state="readonly",
        width=15
    )
    combo_filtro.pack(side=tk.LEFT, padx=5)

    entry_busqueda = ttk.Entry(filter_frame, width=30, font=("Segoe UI", 10))
    entry_busqueda.pack(side=tk.LEFT, padx=5)

    btn_buscar = ttk.Button(filter_frame, text="Buscar", command=lambda: buscar_autos())
    btn_buscar.pack(side=tk.LEFT, padx=5)

    # Tabla de autos
    tree_frame = ttk.Frame(frame)
    tree_frame.pack(fill=tk.BOTH, expand=True, pady=10)

    columns = ("marca", "modelo", "anio", "precio", "estado")
    tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=12)

    for col in columns:
        tree.heading(col, text=col.capitalize(), anchor=tk.CENTER)

    tree.column("marca", anchor=tk.CENTER, width=120)
    tree.column("modelo", anchor=tk.CENTER, width=150)
    tree.column("anio", anchor=tk.CENTER, width=70)
    tree.column("precio", anchor=tk.CENTER, width=100)
    tree.column("estado", anchor=tk.CENTER, width=100)

    # Scrollbars
    v_scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
    h_scroll = ttk.Scrollbar(tree_frame, orient="horizontal", command=tree.xview)
    tree.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)

    tree.grid(row=0, column=0, sticky="nsew")
    v_scroll.grid(row=0, column=1, sticky="ns")
    h_scroll.grid(row=1, column=0, sticky="ew")
    tree_frame.grid_rowconfigure(0, weight=1)
    tree_frame.grid_columnconfigure(0, weight=1)

    # Botones inferiores
    btn_frame = ttk.Frame(frame)
    btn_frame.pack(pady=15)

    ttk.Button(
        btn_frame,
        text="Mostrar Todos",
        command=lambda: cargar_autos()
    ).pack(side=tk.LEFT, padx=10)

    ttk.Button(
        btn_frame,
        text="Contactar Vendedor",
        command=lambda: messagebox.showinfo("Contacto", "Llámenos al 52-22-90-40-38-10 o visite nuestra sucursal.")
    ).pack(side=tk.LEFT, padx=10)

    # Funciones de base de datos
    def cargar_autos():
        tree.delete(*tree.get_children())
        try:
            db = MongoDB().get_db()
            autos = db.autos.find({"estado": "disponible"})
            for auto in autos:
                tree.insert("", "end", values=(
                    auto["marca"],
                    auto["modelo"],
                    auto["anio"],
                    f"${auto['precio']:,.2f}",
                    auto["estado"].capitalize()
                ))
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar autos: {str(e)}")

    def buscar_autos():
        criterio = entry_busqueda.get().strip()
        tree.delete(*tree.get_children())

        if not criterio:
            cargar_autos()
            return

        try:
            db = MongoDB().get_db()
            filtro = {"estado": "disponible"}
            tipo_filtro = combo_filtro.get()

            if tipo_filtro == "marca":
                filtro["marca"] = {"$regex": criterio, "$options": "i"}
            elif tipo_filtro == "modelo":
                filtro["modelo"] = {"$regex": criterio, "$options": "i"}
            elif tipo_filtro == "anio":
                if criterio.isdigit():
                    filtro["anio"] = int(criterio)
                else:
                    messagebox.showwarning("Advertencia", "Ingrese un año válido.")
                    return
            elif tipo_filtro == "precio":
                try:
                    precio = float(criterio)
                    filtro["precio"] = {"$gte": precio * 0.9, "$lte": precio * 1.1}
                except ValueError:
                    messagebox.showwarning("Advertencia", "Ingrese un precio válido.")
                    return

            autos = db.autos.find(filtro)
            encontrados = False

            for auto in autos:
                tree.insert("", "end", values=(
                    auto["marca"],
                    auto["modelo"],
                    auto["anio"],
                    f"${auto['precio']:,.2f}",
                    auto["estado"].capitalize()
                ))
                encontrados = True

            if not encontrados:
                messagebox.showinfo("Sin resultados", "No se encontraron autos con esos criterios.")

        except Exception as e:
            messagebox.showerror("Error", f"Error en búsqueda: {str(e)}")

    # Carga inicial
    cargar_autos()

    # Buscar con tecla Enter
    entry_busqueda.bind("<Return>", lambda e: buscar_autos())