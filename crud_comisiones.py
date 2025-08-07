import tkinter as tk
from tkinter import ttk, messagebox
from conexion import MongoDB
from datetime import datetime
from bson import ObjectId

def mostrar_crud_comisiones(parent, empleado_id=None):
    frame = ttk.Frame(parent)
    frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    # Variables
    var_estado = tk.StringVar(value="pendiente")  # Valor predeterminado
    var_busqueda = tk.StringVar()

    def cargar_comisiones():
        tree.delete(*tree.get_children())
        try:
            db = MongoDB().get_db()
            
            # Construir la consulta base
            query = {}
            
            # Filtrar por empleado si es vendedor
            if empleado_id:
                query["idEmpleado"] = ObjectId(empleado_id)
            
            # Obtener el estado seleccionado
            estado = combo_estado.get().lower()  # Obtener directamente del combobox
            print(f"[DEBUG] Estado seleccionado: {estado}")
            
            # Filtrar por estado
            query["metodo_pago"] = estado
            
            # Obtener comisiones con datos relacionados
            comisiones = db.comisiones.find(query)
            comisiones_count = 0
            
            for comision in comisiones:
                comisiones_count += 1
                
                # Obtener datos de venta relacionada
                venta = db.ventas.find_one({"_id": comision["idVenta"]})
                if not venta:
                    continue
                
                # Obtener datos del empleado
                empleado = db.empleados.find_one({"_id": comision["idEmpleado"]})
                if not empleado:
                    continue
                
                nombre_vendedor = f"{empleado['nombre']} {empleado['apellidos']}"
                
                # Formatear fechas
                fecha_venta = venta.get("fecha_venta", "")
                fecha_comision = comision.get("fecha_comision", "")
                
                if isinstance(fecha_venta, datetime):
                    fecha_venta_str = fecha_venta.strftime("%Y-%m-%d")
                else:
                    fecha_venta_str = str(fecha_venta)
                    
                if isinstance(fecha_comision, datetime):
                    fecha_comision_str = fecha_comision.strftime("%Y-%m-%d")
                else:
                    fecha_comision_str = str(fecha_comision)
                
                # Insertar en la tabla
                tree.insert("", "end", values=(
                    venta.get("num_factura", ""),
                    fecha_venta_str,
                    fecha_comision_str,
                    nombre_vendedor,
                    f"${comision.get('monto_comision', 0):,.2f}",
                    comision.get("metodo_pago", "").capitalize()
                ))
            
            print(f"[DEBUG] Comisiones encontradas: {comisiones_count} con estado: {estado}")
            
            # Mostrar mensaje si no hay resultados
            if comisiones_count == 0:
                messagebox.showinfo("Información", f"No se encontraron comisiones {estado.capitalize()}s")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar comisiones: {str(e)}")
            print(f"[ERROR] cargar_comisiones: {str(e)}")
    
    def marcar_como_pagada():
        seleccionado = tree.selection()
        if not seleccionado:
            messagebox.showwarning("Advertencia", "Seleccione una comisión")
            return
            
        try:
            db = MongoDB().get_db()
            factura = tree.item(seleccionado[0])["values"][0]
            
            # Buscar la venta por número de factura
            venta = db.ventas.find_one({"num_factura": factura})
            if not venta:
                messagebox.showwarning("Advertencia", "No se encontró la venta asociada")
                return
                
            # Buscar la comisión relacionada a la venta
            comision = db.comisiones.find_one({"idVenta": venta["_id"]})
            if not comision:
                messagebox.showwarning("Advertencia", "No se encontró la comisión asociada")
                return
                
            # Verificar que la comisión sea del empleado actual
            if empleado_id and str(comision["idEmpleado"]) != empleado_id:
                messagebox.showerror("Error", "No tiene permiso para modificar esta comisión")
                return
                
            # Actualizar estado si está pendiente
            if comision["metodo_pago"] == "pendiente":
                db.comisiones.update_one(
                    {"_id": comision["_id"]}, 
                    {"$set": {"metodo_pago": "pagada"}}
                )
                messagebox.showinfo("Éxito", "Comisión marcada como pagada")
                cargar_comisiones()
            else:
                messagebox.showinfo("Información", "La comisión ya está pagada")
                
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo actualizar: {str(e)}")
    
    # Interfaz
    filter_frame = ttk.Frame(frame)
    filter_frame.pack(fill=tk.X, pady=5)
    
    # Filtro de estado con combobox y botón de búsqueda
    filter_subframe = ttk.Frame(filter_frame)
    filter_subframe.pack(side=tk.LEFT, padx=5)
    
    ttk.Label(filter_subframe, text="Estado:").pack(side=tk.LEFT)
    
    # Combobox para estado
    combo_estado = ttk.Combobox(
        filter_subframe, 
        values=["pendiente", "pagada"],
        state="readonly",
        width=12
    )
    combo_estado.set("pendiente")  # Establecer valor inicial
    combo_estado.pack(side=tk.LEFT, padx=5)
    
    btn_buscar = ttk.Button(
        filter_subframe, 
        text="Buscar", 
        command=cargar_comisiones
    )
    btn_buscar.pack(side=tk.LEFT)
    
    # Botón para mostrar todas las comisiones
    btn_todas = ttk.Button(
        filter_subframe, 
        text="Mostrar Todas", 
        command=lambda: mostrar_todas_comisiones()
    )
    btn_todas.pack(side=tk.LEFT, padx=5)
    
    # Solo para administradores/secretaría
    if not empleado_id:
        ttk.Button(
            filter_frame, 
            text="Marcar como Pagada", 
            command=marcar_como_pagada
        ).pack(side=tk.RIGHT, padx=5)
    
    # Treeview
    tree_frame = ttk.Frame(frame)
    tree_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
    
    columns = ("factura", "fecha_venta", "fecha_comision", "vendedor", "monto", "estado")
    tree = ttk.Treeview(
        tree_frame, 
        columns=columns, 
        show="headings",
        height=10
    )
    
    tree.heading("factura", text="Factura")
    tree.heading("fecha_venta", text="Fecha Venta")
    tree.heading("fecha_comision", text="Fecha Comisión")
    tree.heading("vendedor", text="Vendedor")
    tree.heading("monto", text="Monto")
    tree.heading("estado", text="Estado")
    
    tree.column("factura", width=120, anchor=tk.CENTER)
    tree.column("fecha_venta", width=100, anchor=tk.CENTER)
    tree.column("fecha_comision", width=100, anchor=tk.CENTER)
    tree.column("vendedor", width=180, anchor=tk.CENTER)
    tree.column("monto", width=100, anchor=tk.CENTER)
    tree.column("estado", width=100, anchor=tk.CENTER)
    
    scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=tree.yview)
    tree.configure(yscroll=scrollbar.set)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    
    # Función para mostrar todas las comisiones sin filtrar por estado
    def mostrar_todas_comisiones():
        tree.delete(*tree.get_children())
        try:
            db = MongoDB().get_db()
            
            # Construir la consulta base (solo por empleado)
            query = {}
            if empleado_id:
                query["idEmpleado"] = ObjectId(empleado_id)
            
            # Obtener todas las comisiones
            comisiones = db.comisiones.find(query)
            comisiones_count = 0
            
            for comision in comisiones:
                comisiones_count += 1
                
                # Obtener datos de venta relacionada
                venta = db.ventas.find_one({"_id": comision["idVenta"]})
                if not venta:
                    continue
                
                # Obtener datos del empleado
                empleado = db.empleados.find_one({"_id": comision["idEmpleado"]})
                if not empleado:
                    continue
                
                nombre_vendedor = f"{empleado['nombre']} {empleado['apellidos']}"
                
                # Formatear fechas
                fecha_venta = venta.get("fecha_venta", "")
                fecha_comision = comision.get("fecha_comision", "")
                
                if isinstance(fecha_venta, datetime):
                    fecha_venta_str = fecha_venta.strftime("%Y-%m-%d")
                else:
                    fecha_venta_str = str(fecha_venta)
                    
                if isinstance(fecha_comision, datetime):
                    fecha_comision_str = fecha_comision.strftime("%Y-%m-%d")
                else:
                    fecha_comision_str = str(fecha_comision)
                
                # Insertar en la tabla
                tree.insert("", "end", values=(
                    venta.get("num_factura", ""),
                    fecha_venta_str,
                    fecha_comision_str,
                    nombre_vendedor,
                    f"${comision.get('monto_comision', 0):,.2f}",
                    comision.get("metodo_pago", "").capitalize()
                ))
            
            print(f"[DEBUG] Todas las comisiones encontradas: {comisiones_count}")
            
            # Mostrar mensaje si no hay resultados
            if comisiones_count == 0:
                messagebox.showinfo("Información", "No se encontraron comisiones")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar comisiones: {str(e)}")
            print(f"[ERROR] mostrar_todas_comisiones: {str(e)}")
    
    # Cargar comisiones iniciales (todas)
    mostrar_todas_comisiones()