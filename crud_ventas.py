import tkinter as tk
from tkinter import ttk, messagebox
from conexion import MongoDB
from datetime import datetime

def mostrar_crud_ventas(parent, empleado_id=None):
    frame = ttk.Frame(parent)
    frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    # Variables
    var_metodo = tk.StringVar(value="contado")
    
    # Obtener datos de MongoDB
    def obtener_autos_disponibles():
        try:
            db = MongoDB().get_db()
            autos = db.autos.find({"estado": "disponible"})
            return list(autos)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar autos: {str(e)}")
            return []
    
    def obtener_clientes():
        try:
            db = MongoDB().get_db()
            clientes = db.clientes.find()
            return list(clientes)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar clientes: {str(e)}")
            return []
    
    # Almacenar datos en listas para referencia
    clientes_list = []
    autos_list = []
    
    # Función para registrar venta
    def registrar_venta():
        # Validar
        cliente_idx = combo_cliente.current()
        auto_idx = combo_auto.current()
        precio_str = entry_precio.get().strip()
        
        # Validar cliente
        if cliente_idx == -1:
            messagebox.showerror("Error", "Seleccione un cliente")
            return
            
        # Validar auto
        if auto_idx == -1:
            messagebox.showerror("Error", "Seleccione un auto")
            return
            
        # Validar precio
        try:
            # Limpiar formato monetario
            precio_limpio = precio_str.replace('$', '').replace(',', '')
            precio_venta = float(precio_limpio)
        except ValueError:
            messagebox.showerror("Error", "Precio debe ser un número válido")
            return
            
        if precio_venta <= 0:
            messagebox.showerror("Error", "Precio debe ser mayor a 0")
            return
            
        try:
            db = MongoDB().get_db()
            
            # Obtener IDs de las selecciones
            cliente_id = clientes_list[cliente_idx]["_id"]
            auto_id = autos_list[auto_idx]["_id"]
            
            # Registrar venta
            nueva_venta = {
                "idEmpleado": empleado_id,
                "idAuto": auto_id,
                "idCliente": cliente_id,
                "fecha_venta": datetime.now(),
                "precio_venta": precio_venta,
                "metodo_pago": var_metodo.get(),
                "num_factura": f"FACT-{datetime.now().strftime('%Y%m%d%H%M%S')}"
            }
            
            # Insertar venta
            resultado = db.ventas.insert_one(nueva_venta)
            venta_id = resultado.inserted_id
            
            # Calcular comisión (5%)
            comision = precio_venta * 0.05
            
            db.comisiones.insert_one({
                "idVenta": venta_id,
                "idEmpleado": empleado_id,
                "fecha_comision": datetime.now(),
                "monto_comision": comision,
                "metodo_pago": "pendiente"
            })
            
            # Cambiar estado del auto
            db.autos.update_one({"_id": auto_id}, {"$set": {"estado": "vendido"}})
            
            messagebox.showinfo("Éxito", "Venta registrada correctamente")
            limpiar_campos()
            cargar_ventas()  # Recargar lista
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al registrar venta: {str(e)}")
    
    def limpiar_campos():
        combo_cliente.set('')
        combo_auto.set('')
        entry_precio.delete(0, tk.END)
        entry_precio.insert(0, "0.00")
        var_metodo.set("contado")
    
    # Función para eliminar venta seleccionada
    def eliminar_venta():
        seleccion = tree.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Seleccione una venta para eliminar")
            return
            
        # Confirmar eliminación
        if not messagebox.askyesno("Confirmar", "¿Eliminar esta venta? Esta acción no se puede deshacer."):
            return
            
        try:
            db = MongoDB().get_db()
            for item in seleccion:
                valores = tree.item(item, 'values')
                num_factura = valores[0]
                
                # Buscar la venta por número de factura
                venta = db.ventas.find_one({"num_factura": num_factura})
                if venta:
                    # Eliminar comisiones asociadas
                    db.comisiones.delete_many({"idVenta": venta["_id"]})
                    
                    # Cambiar estado del auto a disponible
                    db.autos.update_one({"_id": venta["idAuto"]}, {"$set": {"estado": "disponible"}})
                    
                    # Eliminar la venta
                    db.ventas.delete_one({"_id": venta["_id"]})
            
            messagebox.showinfo("Éxito", "Venta(s) eliminada(s) correctamente")
            cargar_ventas()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al eliminar venta: {str(e)}")
    
    # Función para cargar ventas
    def cargar_ventas():
        tree.delete(*tree.get_children())
        try:
            db = MongoDB().get_db()
            
            # Obtener todas las ventas con datos relacionados
            ventas = list(db.ventas.find())
            
            # Cargar datos relacionados
            ventas_con_datos = []
            for venta in ventas:
                auto = db.autos.find_one({"_id": venta["idAuto"]})
                cliente = db.clientes.find_one({"_id": venta["idCliente"]})
                vendedor = db.empleados.find_one({"_id": venta["idEmpleado"]})
                
                ventas_con_datos.append({
                    "num_factura": venta["num_factura"],
                    "fecha_venta": venta["fecha_venta"],
                    "marca": auto["marca"] if auto else "Desconocido",
                    "modelo": auto["modelo"] if auto else "Desconocido",
                    "cliente": f"{cliente['nombre']} {cliente['apellidos']}" if cliente else "Desconocido",
                    "vendedor": f"{vendedor['nombre']} {vendedor['apellidos']}" if vendedor else "Desconocido",
                    "precio_venta": venta["precio_venta"],
                    "metodo_pago": venta["metodo_pago"]
                })
            
            # Aplicar filtro por empleado si es necesario
            if empleado_id:
                ventas_con_datos = [v for v in ventas_con_datos 
                                   if v["vendedor"] == f"{vendedor['nombre']} {vendedor['apellidos']}"]
            
            # Insertar en el treeview
            for venta in ventas_con_datos:
                tree.insert("", "end", values=(
                    venta["num_factura"],
                    venta["fecha_venta"].strftime("%Y-%m-%d %H:%M"),
                    venta["marca"],
                    venta["modelo"],
                    venta["cliente"],
                    venta["vendedor"],
                    f"${venta['precio_venta']:,.2f}",
                    venta["metodo_pago"].capitalize()
                ))
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar ventas: {str(e)}")
    
    # Función para obtener el precio del auto seleccionado
    def auto_seleccionado(event):
        auto_idx = combo_auto.current()
        if auto_idx >= 0:
            try:
                # Set the price in the entry
                entry_precio.delete(0, tk.END)
                entry_precio.insert(0, str(autos_list[auto_idx]["precio"]))
            except:
                pass
    
    # Interfaz
    # Frame de formulario
    form_frame = ttk.LabelFrame(frame, text="Registrar Venta", padding=10)
    form_frame.grid(row=0, column=0, padx=5, pady=5, sticky=tk.N)
    
    # Cliente
    ttk.Label(form_frame, text="Cliente:").grid(row=0, column=0, sticky=tk.W, pady=2)
    clientes_list = obtener_clientes()
    combo_cliente = ttk.Combobox(
        form_frame, 
        values=[f"{cliente['nombre']} {cliente['apellidos']}" for cliente in clientes_list],
        state="readonly",
        width=40
    )
    combo_cliente.grid(row=0, column=1, pady=2)
    
    # Auto
    ttk.Label(form_frame, text="Auto:").grid(row=1, column=0, sticky=tk.W, pady=2)
    autos_list = obtener_autos_disponibles()
    combo_auto = ttk.Combobox(
        form_frame, 
        values=[f"{auto['marca']} {auto['modelo']} (${auto['precio']})" for auto in autos_list],
        state="readonly",
        width=40
    )
    combo_auto.grid(row=1, column=1, pady=2)
    combo_auto.bind("<<ComboboxSelected>>", auto_seleccionado)
    
    # Precio
    ttk.Label(form_frame, text="Precio de Venta ($):").grid(row=2, column=0, sticky=tk.W, pady=2)
    entry_precio = ttk.Entry(form_frame, width=20)
    entry_precio.grid(row=2, column=1, pady=2)
    entry_precio.insert(0, "0.00")
    
    # Método de pago
    ttk.Label(form_frame, text="Método de Pago:").grid(row=3, column=0, sticky=tk.W, pady=2)
    metodo_combo = ttk.Combobox(
        form_frame, 
        textvariable=var_metodo, 
        values=["contado", "credito"],
        state="readonly",
        width=17
    )
    metodo_combo.grid(row=3, column=1, pady=2, sticky=tk.W)
    
    # Botones
    btn_frame = ttk.Frame(form_frame)
    btn_frame.grid(row=4, column=0, columnspan=2, pady=10)
    
    ttk.Button(btn_frame, text="Registrar Venta", command=registrar_venta).pack(side=tk.LEFT, padx=5)
    ttk.Button(btn_frame, text="Eliminar Venta", command=eliminar_venta).pack(side=tk.LEFT, padx=5)
    
    # Validación para precio (solo números)
    def validar_precio(texto):
        if texto == "": return True
        try:
            # Permitir números, punto decimal y comas
            if all(c in "0123456789,." for c in texto):
                # Verificar que solo haya un punto decimal
                if texto.count('.') <= 1:
                    return True
            return False
        except:
            return False
    
    validador = frame.register(validar_precio)
    entry_precio.config(validate="key", validatecommand=(validador, '%P'))
    
    # Lista de ventas (Treeview)
    tree_frame = ttk.Frame(frame)
    tree_frame.grid(row=1, column=0, padx=5, pady=5, sticky=tk.NSEW)
    
    columns = ("factura", "fecha", "auto", "modelo", "cliente", "vendedor", "precio", "metodo")
    tree = ttk.Treeview(
        tree_frame, 
        columns=columns, 
        show="headings",
        height=10,
        selectmode="extended"  # Permite selección múltiple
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
    cargar_ventas()