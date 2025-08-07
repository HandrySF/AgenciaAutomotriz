import tkinter as tk
from tkinter import ttk, messagebox
from conexion import MongoDB
from datetime import datetime
from bson import ObjectId

def mostrar_mis_ventas(parent, empleado_id=None):
    frame = ttk.Frame(parent)
    frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    # Eliminamos las variables StringVar ya que no son necesarias
    
    # Función para cargar todas las ventas
    def cargar_todas_ventas():
        # Limpiar campos de búsqueda
        entry_marca.delete(0, tk.END)
        entry_modelo.delete(0, tk.END)
        entry_cliente.delete(0, tk.END)
        entry_metodo.delete(0, tk.END)
        
        tree.delete(*tree.get_children())
        try:
            db = MongoDB().get_db()
            
            # Consulta base: ventas del empleado
            query = {"idEmpleado": ObjectId(empleado_id)} if empleado_id and ObjectId.is_valid(empleado_id) else {}
            ventas = db.ventas.find(query)
            
            print(f"[DEBUG] Cargando todas las ventas para empleado: {empleado_id}")
            
            for venta in ventas:
                # Obtener datos relacionados
                auto = db.autos.find_one({"_id": venta["idAuto"]})
                cliente = db.clientes.find_one({"_id": venta["idCliente"]})
                vendedor = db.empleados.find_one({"_id": venta["idEmpleado"]})
                
                if auto and cliente and vendedor:
                    nombre_cliente = f"{cliente['nombre']} {cliente['apellidos']}"
                    nombre_vendedor = f"{vendedor['nombre']} {vendedor['apellidos']}"
                    
                    tree.insert("", "end", values=(
                        venta["num_factura"],
                        venta["fecha_venta"].strftime("%Y-%m-%d %H:%M"),
                        auto["marca"],
                        auto["modelo"],
                        nombre_cliente,
                        nombre_vendedor,
                        f"${venta['precio_venta']:,.2f}",
                        venta["metodo_pago"].capitalize()
                    ))
                else:
                    print(f"[WARNING] Datos incompletos para venta: {venta['num_factura']}")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar ventas: {str(e)}")
            print(f"[ERROR] cargar_todas_ventas: {str(e)}")
    
    # Función para buscar ventas con filtros simplificados
    def buscar_ventas():
        tree.delete(*tree.get_children())
        try:
            db = MongoDB().get_db()
            
            # Consulta base: ventas del empleado
            query = {"idEmpleado": ObjectId(empleado_id)} if empleado_id and ObjectId.is_valid(empleado_id) else {}
            
            # Obtener valores directamente de los campos de entrada
            marca = entry_marca.get().strip().lower()
            modelo = entry_modelo.get().strip().lower()
            cliente_nombre = entry_cliente.get().strip().lower()
            metodo = entry_metodo.get().strip().lower()
            
            print(f"[DEBUG] Buscando con filtros:")
            print(f"  Marca: '{marca}'")
            print(f"  Modelo: '{modelo}'")
            print(f"  Cliente: '{cliente_nombre}'")
            print(f"  Método: '{metodo}'")
            
            ventas = db.ventas.find(query)
            contador = 0
            total_ventas = 0
            
            for venta in ventas:
                total_ventas += 1
                # Obtener datos relacionados
                auto = db.autos.find_one({"_id": venta["idAuto"]})
                cliente = db.clientes.find_one({"_id": venta["idCliente"]})
                vendedor = db.empleados.find_one({"_id": venta["idEmpleado"]})
                
                if not (auto and cliente and vendedor):
                    print(f"[WARNING] Datos incompletos para venta: {venta.get('num_factura', 'N/A')}")
                    continue
                
                # Verificar filtros
                match = True
                
                # Verificar marca
                if marca and marca != "":
                    auto_marca = auto.get("marca", "").lower()
                    if marca not in auto_marca:
                        match = False
                
                # Verificar modelo
                if modelo and modelo != "" and match:
                    auto_modelo = auto.get("modelo", "").lower()
                    if modelo not in auto_modelo:
                        match = False
                
                # Verificar cliente
                if cliente_nombre and cliente_nombre != "" and match:
                    nombre_completo = f"{cliente['nombre']} {cliente['apellidos']}".lower()
                    if cliente_nombre not in nombre_completo:
                        match = False
                
                # Verificar método de pago
                if metodo and metodo != "" and match:
                    venta_metodo = venta.get("metodo_pago", "").lower()
                    if metodo not in venta_metodo:
                        match = False
                
                if match:
                    contador += 1
                    nombre_cliente = f"{cliente['nombre']} {cliente['apellidos']}"
                    nombre_vendedor = f"{vendedor['nombre']} {vendedor['apellidos']}"
                    
                    tree.insert("", "end", values=(
                        venta["num_factura"],
                        venta["fecha_venta"].strftime("%Y-%m-%d %H:%M"),
                        auto["marca"],
                        auto["modelo"],
                        nombre_cliente,
                        nombre_vendedor,
                        f"${venta['precio_venta']:,.2f}",
                        venta["metodo_pago"].capitalize()
                    ))
            
            print(f"[DEBUG] Ventas encontradas: {contador} de {total_ventas}")
            
            # Mostrar mensaje si no hay resultados
            if contador == 0:
                messagebox.showinfo("Información", "No se encontraron ventas con los filtros aplicados")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al buscar ventas: {str(e)}")
            print(f"[ERROR] buscar_ventas: {str(e)}")
    
    # Frame de filtros de búsqueda
    filtros_frame = ttk.LabelFrame(frame, text="Filtros de Búsqueda", padding=10)
    filtros_frame.grid(row=0, column=0, padx=5, pady=5, sticky=tk.NSEW)
    
    # Configurar grid para los filtros (2 columnas)
    filtros_frame.columnconfigure(0, weight=1)
    filtros_frame.columnconfigure(1, weight=1)
    
    # Crear campos de filtro simplificados - SIN variables StringVar
    ttk.Label(filtros_frame, text="Marca:").grid(row=0, column=0, padx=5, pady=2, sticky=tk.W)
    entry_marca = ttk.Entry(filtros_frame, width=20)
    entry_marca.grid(row=1, column=0, padx=5, pady=2, sticky=tk.W)
    
    ttk.Label(filtros_frame, text="Modelo:").grid(row=0, column=1, padx=5, pady=2, sticky=tk.W)
    entry_modelo = ttk.Entry(filtros_frame, width=20)
    entry_modelo.grid(row=1, column=1, padx=5, pady=2, sticky=tk.W)
    
    ttk.Label(filtros_frame, text="Cliente:").grid(row=2, column=0, padx=5, pady=2, sticky=tk.W)
    entry_cliente = ttk.Entry(filtros_frame, width=20)
    entry_cliente.grid(row=3, column=0, padx=5, pady=2, sticky=tk.W)
    
    ttk.Label(filtros_frame, text="Método:").grid(row=2, column=1, padx=5, pady=2, sticky=tk.W)
    entry_metodo = ttk.Entry(filtros_frame, width=20)
    entry_metodo.grid(row=3, column=1, padx=5, pady=2, sticky=tk.W)
    
    # Botones de acción
    btn_frame = ttk.Frame(filtros_frame)
    btn_frame.grid(row=4, column=0, columnspan=2, padx=5, pady=5, sticky=tk.E)
    
    ttk.Button(btn_frame, text="Buscar", command=buscar_ventas).pack(side=tk.LEFT, padx=5)
    ttk.Button(btn_frame, text="Mostrar Todas", command=cargar_todas_ventas).pack(side=tk.LEFT, padx=5)
    
    # Configurar búsqueda al presionar Enter en cualquier campo
    for entry in [entry_marca, entry_modelo, entry_cliente, entry_metodo]:
        entry.bind("<Return>", lambda event: buscar_ventas())
    
    # Lista de ventas (Treeview)
    tree_frame = ttk.Frame(frame)
    tree_frame.grid(row=1, column=0, padx=5, pady=5, sticky=tk.NSEW)
    frame.rowconfigure(1, weight=1)  # Hacer que la tabla se expanda verticalmente
    
    columns = ("factura", "fecha", "auto", "modelo", "cliente", "vendedor", "precio", "metodo")
    tree = ttk.Treeview(
        tree_frame, 
        columns=columns, 
        show="headings",
        height=15,
        selectmode="extended"
    )
    
    # Configurar columnas
    tree.heading("factura", text="Factura")
    tree.heading("fecha", text="Fecha Venta")
    tree.heading("auto", text="Marca")
    tree.heading("modelo", text="Modelo")
    tree.heading("cliente", text="Cliente")
    tree.heading("vendedor", text="Vendedor")
    tree.heading("precio", text="Precio")
    tree.heading("metodo", text="Método")
    
    tree.column("factura", width=100, anchor=tk.CENTER)
    tree.column("fecha", width=120, anchor=tk.CENTER)
    tree.column("auto", width=100, anchor=tk.CENTER)
    tree.column("modelo", width=100, anchor=tk.CENTER)
    tree.column("cliente", width=150, anchor=tk.CENTER)
    tree.column("vendedor", width=150, anchor=tk.CENTER)
    tree.column("precio", width=100, anchor=tk.CENTER)
    tree.column("metodo", width=80, anchor=tk.CENTER)
    
    # Scrollbar
    scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=tree.yview)
    tree.configure(yscroll=scrollbar.set)
    
    # Empaquetar widgets de la tabla
    tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    # Cargar ventas iniciales
    cargar_todas_ventas()