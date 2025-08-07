import tkinter as tk
from tkinter import ttk, messagebox
from conexion import MongoDB

def mostrar_historial_compras(parent, cliente_id):
    frame = ttk.Frame(parent)
    frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    def cargar_compras():
        tree.delete(*tree.get_children())
        try:
            db = MongoDB().get_db()
            pipeline = [
                {
                    "$match": {"idCliente": cliente_id}
                },
                {
                    "$lookup": {
                        "from": "autos",
                        "localField": "idAuto",
                        "foreignField": "_id",
                        "as": "auto"
                    }
                },
                {
                    "$lookup": {
                        "from": "empleados",
                        "localField": "idEmpleado",
                        "foreignField": "_id",
                        "as": "vendedor"
                    }
                },
                {
                    "$unwind": "$auto"
                },
                {
                    "$unwind": "$vendedor"
                },
                {
                    "$project": {
                        "num_factura": 1,
                        "fecha_venta": 1,
                        "precio_venta": 1,
                        "metodo_pago": 1,
                        "auto": "$auto.marca",
                        "modelo": "$auto.modelo",
                        "vendedor": {"$concat": ["$vendedor.nombre", " ", "$vendedor.apellidos"]}
                    }
                }
            ]
            
            compras = db.ventas.aggregate(pipeline)
            
            for compra in compras:
                tree.insert("", "end", values=(
                    compra["num_factura"],
                    compra["fecha_venta"].strftime("%Y-%m-%d"),
                    f"{compra['auto']} {compra['modelo']}",
                    compra["vendedor"],
                    f"${compra['precio_venta']:,.2f}",
                    compra["metodo_pago"].capitalize()
                ))
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar compras: {str(e)}")
    
    # Título
    ttk.Label(
        frame, 
        text="Mis Compras", 
        font=("Arial", 14, "bold")
    ).pack(pady=10)
    
    # Lista de compras (Treeview)
    tree_frame = ttk.Frame(frame)
    tree_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
    
    columns = ("factura", "fecha", "auto", "vendedor", "precio", "metodo")
    tree = ttk.Treeview(
        tree_frame, 
        columns=columns, 
        show="headings",
        height=10
    )
    
    # Configurar columnas
    tree.heading("factura", text="Factura")
    tree.heading("fecha", text="Fecha Compra")
    tree.heading("auto", text="Auto")
    tree.heading("vendedor", text="Vendedor")
    tree.heading("precio", text="Precio")
    tree.heading("metodo", text="Método Pago")
    
    tree.column("factura", width=120, anchor=tk.CENTER)
    tree.column("fecha", width=100, anchor=tk.CENTER)
    tree.column("auto", width=180, anchor=tk.CENTER)
    tree.column("vendedor", width=180, anchor=tk.CENTER)
    tree.column("precio", width=100, anchor=tk.CENTER)
    tree.column("metodo", width=100, anchor=tk.CENTER)
    
    # Scrollbar
    scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=tree.yview)
    tree.configure(yscroll=scrollbar.set)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    
    # Cargar datos
    cargar_compras()