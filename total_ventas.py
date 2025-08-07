import tkinter as tk
from tkinter import ttk, messagebox
from conexion import MongoDB
from datetime import datetime
from bson import ObjectId

def mostrar_crud_ventas(parent, empleado_id=None):
    frame = ttk.Frame(parent)
    frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    # --- Funciones de datos ---
    def cargar_ventas():
        tree.delete(*tree.get_children())
        try:
            db = MongoDB().get_db()
            ventas = list(db.ventas.find())
            for venta in ventas:
                auto = db.autos.find_one({'_id': venta['idAuto']}) or {}
                cliente = db.clientes.find_one({'_id': venta['idCliente']}) or {}
                vendedor = db.empleados.find_one({'_id': venta['idEmpleado']}) or {}
                tree.insert('', 'end', values=(
                    venta.get('num_factura',''),
                    venta.get('fecha_venta').strftime('%Y-%m-%d %H:%M'),
                    auto.get('marca',''),
                    auto.get('modelo',''),
                    f"{cliente.get('nombre','')} {cliente.get('apellidos','')}",
                    f"{vendedor.get('nombre','')} {vendedor.get('apellidos','')}",
                    f"${venta.get('precio_venta',0):,.2f}",
                    venta.get('metodo_pago','').capitalize()
                ))
        except Exception as e:
            messagebox.showerror('Error', f'Error al cargar ventas: {e}')

    def eliminar_venta():
        seleccion = tree.selection()
        if not seleccion:
            messagebox.showwarning('Advertencia', 'Seleccione una venta para eliminar')
            return
        if not messagebox.askyesno('Confirmar', '¿Eliminar esta venta? Esta acción no se puede deshacer.'):
            return
        try:
            db = MongoDB().get_db()
            for item in seleccion:
                num_factura = tree.item(item,'values')[0]
                venta = db.ventas.find_one({'num_factura': num_factura})
                if venta:
                    db.comisiones.delete_many({'idVenta': venta['_id']})
                    db.autos.update_one({'_id': venta['idAuto']}, {'$set': {'estado': 'disponible'}})
                    db.ventas.delete_one({'_id': venta['_id']})
            messagebox.showinfo('Éxito', 'Venta(s) eliminada(s) correctamente')
            cargar_ventas()
        except Exception as e:
            messagebox.showerror('Error', f'Error al eliminar venta: {e}')

    def buscar_ventas():
        tree.delete(*tree.get_children())
        try:
            db = MongoDB().get_db()
            query = {}
            factura = entry_factura.get().strip().lower()
            marca = entry_marca.get().strip().lower()
            modelo = entry_modelo.get().strip().lower()
            cliente = entry_cliente.get().strip().lower()
            vendedor = entry_vendedor.get().strip().lower()
            metodo = entry_metodo.get().strip().lower()

            ventas = db.ventas.find(query)
            encontrados = 0
            for venta in ventas:
                auto = db.autos.find_one({'_id': venta['idAuto']}) or {}
                cli = db.clientes.find_one({'_id': venta['idCliente']}) or {}
                vend = db.empleados.find_one({'_id': venta['idEmpleado']}) or {}
                # filtros
                if factura and factura not in venta.get('num_factura','').lower(): continue
                if marca and marca not in auto.get('marca','').lower(): continue
                if modelo and modelo not in auto.get('modelo','').lower(): continue
                nombre_cli = f"{cli.get('nombre','')} {cli.get('apellidos','')}".lower()
                if cliente and cliente not in nombre_cli: continue
                nombre_vend = f"{vend.get('nombre','')} {vend.get('apellidos','')}".lower()
                if vendedor and vendedor not in nombre_vend: continue
                if metodo and metodo not in venta.get('metodo_pago','').lower(): continue

                tree.insert('', 'end', values=(
                    venta.get('num_factura',''),
                    venta.get('fecha_venta').strftime('%Y-%m-%d %H:%M'),
                    auto.get('marca',''),
                    auto.get('modelo',''),
                    nombre_cli.title(),
                    nombre_vend.title(),
                    f"${venta.get('precio_venta',0):,.2f}",
                    venta.get('metodo_pago','').capitalize()
                ))
                encontrados += 1
            if encontrados == 0:
                messagebox.showinfo('Información', 'No se encontraron ventas con esos criterios')
        except Exception as e:
            messagebox.showerror('Error', f'Error en búsqueda: {e}')

    # --- Interfaz de filtros ---
    filtros_frame = ttk.LabelFrame(frame, text='Filtros de Búsqueda', padding=10)
    filtros_frame.grid(row=0, column=0, padx=5, pady=5, sticky=tk.NSEW)
    filtros_frame.columnconfigure((0,1,2), weight=1)

    ttk.Label(filtros_frame, text='Factura:').grid(row=0, column=0, sticky=tk.W, pady=2)
    entry_factura = ttk.Entry(filtros_frame, width=15)
    entry_factura.grid(row=1, column=0, padx=5)

    ttk.Label(filtros_frame, text='Marca:').grid(row=0, column=1, sticky=tk.W, pady=2)
    entry_marca = ttk.Entry(filtros_frame, width=15)
    entry_marca.grid(row=1, column=1, padx=5)

    ttk.Label(filtros_frame, text='Modelo:').grid(row=0, column=2, sticky=tk.W, pady=2)
    entry_modelo = ttk.Entry(filtros_frame, width=15)
    entry_modelo.grid(row=1, column=2, padx=5)

    ttk.Label(filtros_frame, text='Cliente:').grid(row=2, column=0, sticky=tk.W, pady=2)
    entry_cliente = ttk.Entry(filtros_frame, width=15)
    entry_cliente.grid(row=3, column=0, padx=5)

    ttk.Label(filtros_frame, text='Vendedor:').grid(row=2, column=1, sticky=tk.W, pady=2)
    entry_vendedor = ttk.Entry(filtros_frame, width=15)
    entry_vendedor.grid(row=3, column=1, padx=5)

    ttk.Label(filtros_frame, text='Método:').grid(row=2, column=2, sticky=tk.W, pady=2)
    entry_metodo = ttk.Entry(filtros_frame, width=15)
    entry_metodo.grid(row=3, column=2, padx=5)

    btn_frame = ttk.Frame(filtros_frame)
    btn_frame.grid(row=4, column=0, columnspan=3, pady=5, sticky=tk.E)
    ttk.Button(btn_frame, text='Buscar', command=buscar_ventas).pack(side=tk.LEFT, padx=5)
    ttk.Button(btn_frame, text='Mostrar Todas', command=cargar_ventas).pack(side=tk.LEFT)

    # --- Tabla de ventas ---
    tree_frame = ttk.Frame(frame)
    tree_frame.grid(row=1, column=0, padx=5, pady=5, sticky=tk.NSEW)
    frame.rowconfigure(1, weight=1)
    frame.columnconfigure(0, weight=1)

    cols = ('factura','fecha','marca','modelo','cliente','vendedor','precio','metodo')
    tree = ttk.Treeview(tree_frame, columns=cols, show='headings', selectmode='extended')
    for col in cols:
        tree.heading(col, text=col.capitalize())
        tree.column(col, anchor=tk.CENTER)
    tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=tree.yview)
    tree.configure(yscroll=scrollbar.set)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    # Atajos de teclado
    for entry in [entry_factura, entry_marca, entry_modelo, entry_cliente, entry_vendedor, entry_metodo]:
        entry.bind('<Return>', lambda e: buscar_ventas())

    # Botón eliminar
    ttk.Button(frame, text='Eliminar Venta', command=eliminar_venta).grid(row=2, column=0, sticky=tk.E, padx=10, pady=5)

    cargar_ventas()
