import tkinter as tk
from tkinter import ttk, messagebox
from conexion import MongoDB
from datetime import datetime
from bson.objectid import ObjectId

def mostrar_crud_autos(parent):
    # Configurar el frame
    frame = ttk.Frame(parent)
    frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    # Variables
    var_anio = tk.IntVar(value=2023)
    var_estado = tk.StringVar(value="disponible")
    var_filtro = tk.StringVar(value="marca")
    var_busqueda = tk.StringVar()

    # --- Funciones CRUD ---
    def limpiar_campos():
        entry_marca.delete(0, tk.END)
        entry_marca.insert(0, "Ej: Toyota")
        entry_marca.config(foreground='grey')

        entry_modelo.delete(0, tk.END)
        entry_modelo.insert(0, "Ej: Corolla")
        entry_modelo.config(foreground='grey')

        var_anio.set(2023)
        entry_precio.delete(0, tk.END)
        entry_precio.insert(0, "0.00")
        var_estado.set("disponible")
        tree.selection_remove(tree.selection())

    def cargar_autos():
        tree.delete(*tree.get_children())
        try:
            db = MongoDB().get_db()
            autos = db.autos.find()
            for auto in autos:
                tree.insert('', 'end', values=(
                    str(auto['_id']),
                    auto['marca'],
                    auto['modelo'],
                    auto['anio'],
                    f"${auto['precio']:,.2f}",
                    auto['estado'],
                    auto['fecha_registro'].strftime("%Y-%m-%d")
                ))
        except Exception as e:
            messagebox.showerror('Error', f'Error al cargar autos: {e}')

    def guardar_auto():
        marca = entry_marca.get().strip()
        modelo = entry_modelo.get().strip()
        precio_texto = entry_precio.get().strip()
        try:
            precio = float(precio_texto.replace('$','').replace(',',''))
        except ValueError:
            messagebox.showerror('Error', 'Precio debe ser un número válido')
            return

        errores = []
        if not marca or marca=='Ej: Toyota': errores.append('Marca')
        if not modelo or modelo=='Ej: Corolla': errores.append('Modelo')
        if precio<=0: errores.append('Precio')
        if errores:
            messagebox.showerror('Error', f'Campos incompletos: {', '.join(errores)}')
            return

        try:
            db = MongoDB().get_db()
            nuevo = {'marca':marca,'modelo':modelo,'anio':var_anio.get(),
                     'precio':precio,'estado':var_estado.get(),
                     'fecha_registro':datetime.now()}
            db.autos.insert_one(nuevo)
            messagebox.showinfo('Éxito','Auto registrado correctamente')
            limpiar_campos()
            cargar_autos()
        except Exception as e:
            messagebox.showerror('Error',f'No se pudo registrar: {e}')

    def editar_auto():
        sel = tree.selection()
        if not sel:
            messagebox.showwarning('Advertencia','Seleccione un auto para editar')
            return
        auto_id = tree.item(sel[0])['values'][0]
        marca = entry_marca.get().strip()
        modelo = entry_modelo.get().strip()
        precio_texto = entry_precio.get().strip()
        try:
            precio = float(precio_texto.replace('$','').replace(',',''))
        except ValueError:
            messagebox.showerror('Error','Precio inválido')
            return
        errores = []
        if not marca or marca=='Ej: Toyota': errores.append('Marca')
        if not modelo or modelo=='Ej: Corolla': errores.append('Modelo')
        if precio<=0: errores.append('Precio')
        if errores:
            messagebox.showerror('Error',f'Campos inválidos: {', '.join(errores)}')
            return
        try:
            db = MongoDB().get_db()
            db.autos.update_one({'_id':ObjectId(auto_id)}, {'$set':{
                'marca':marca,'modelo':modelo,'anio':var_anio.get(),
                'precio':precio,'estado':var_estado.get()}})
            messagebox.showinfo('Éxito','Auto actualizado')
            limpiar_campos()
            cargar_autos()
        except Exception as e:
            messagebox.showerror('Error',f'No se pudo editar: {e}')

    def eliminar_auto():
        sel = tree.selection()
        if not sel:
            messagebox.showwarning('Advertencia','Seleccione un auto para eliminar')
            return
        auto_id = tree.item(sel[0])['values'][0]
        try:
            db = MongoDB().get_db()
            db.autos.delete_one({'_id':ObjectId(auto_id)})
            messagebox.showinfo('Éxito','Auto eliminado')
            limpiar_campos()
            cargar_autos()
        except Exception as e:
            messagebox.showerror('Error',f'No se pudo eliminar: {e}')

    # --- Función de búsqueda con filtros ---
    def buscar_autos():
        criterio = entry_busqueda.get().strip()
        tree.delete(*tree.get_children())
        if not criterio:
            cargar_autos()
            return
        try:
            db = MongoDB().get_db()
            filtro = {}
            tipo = combo_filtro.get()
            if tipo=='marca':
                filtro['marca']={'$regex':criterio,'$options':'i'}
            elif tipo=='modelo':
                filtro['modelo']={'$regex':criterio,'$options':'i'}
            elif tipo=='anio':
                if criterio.isdigit(): filtro['anio']=int(criterio)
                else: messagebox.showwarning('Advertencia','Ingrese un año válido'); return
            elif tipo=='precio':
                try:
                    p=float(criterio)
                    filtro['precio']={'$gte':p*0.9,'$lte':p*1.1}
                except ValueError:
                    messagebox.showwarning('Advertencia','Precio inválido'); return
            elif tipo=='estado':
                filtro['estado']={'$regex':criterio,'$options':'i'}

            autos = db.autos.find(filtro)
            encontrados=False
            for auto in autos:
                tree.insert('','end',values=(
                    str(auto['_id']),auto['marca'],auto['modelo'],auto['anio'],
                    f"${auto['precio']:,.2f}",auto['estado'],
                    auto['fecha_registro'].strftime("%Y-%m-%d")
                ))
                encontrados=True
            if not encontrados:
                messagebox.showinfo('Información','No se encontraron autos')
        except Exception as e:
            messagebox.showerror('Error',f'Error en búsqueda: {e}')

    # --- Widgets de formulario y botones ---
    form = ttk.LabelFrame(frame,text='Registro de Autos',padding=10)
    form.grid(row=0,column=0,sticky=tk.NW,padx=5,pady=5)
    ttk.Label(form,text='Marca:').grid(row=0,column=0,sticky=tk.W)
    entry_marca=ttk.Entry(form,width=20); entry_marca.grid(row=0,column=1); entry_marca.insert(0,'Ej: Toyota'); entry_marca.config(foreground='grey')
    ttk.Label(form,text='Modelo:').grid(row=1,column=0,sticky=tk.W)
    entry_modelo=ttk.Entry(form,width=20); entry_modelo.grid(row=1,column=1); entry_modelo.insert(0,'Ej: Corolla'); entry_modelo.config(foreground='grey')
    ttk.Label(form,text='Año:').grid(row=2,column=0,sticky=tk.W)
    spin_anio=ttk.Spinbox(form,textvariable=var_anio,from_=1900,to=2100,width=18); spin_anio.grid(row=2,column=1)
    ttk.Label(form,text='Precio ($):').grid(row=3,column=0,sticky=tk.W)
    entry_precio=ttk.Entry(form,width=20); entry_precio.grid(row=3,column=1); entry_precio.insert(0,'0.00')
    ttk.Label(form,text='Estado:').grid(row=4,column=0,sticky=tk.W)
    combo_estado=ttk.Combobox(form,textvariable=var_estado,values=['disponible','vendido','reservado'],state='readonly',width=17); combo_estado.grid(row=4,column=1)
    bf=ttk.Frame(form); bf.grid(row=5,column=0,columnspan=2,pady=10)
    ttk.Button(bf,text='Guardar',command=guardar_auto).pack(side=tk.LEFT,padx=5)
    ttk.Button(bf,text='Editar',command=editar_auto).pack(side=tk.LEFT,padx=5)
    ttk.Button(bf,text='Eliminar',command=eliminar_auto).pack(side=tk.LEFT,padx=5)

    # --- Filtros de búsqueda ---
    filter_frame=ttk.Frame(frame); filter_frame.grid(row=0,column=1,sticky=tk.NW,padx=5)
    ttk.Label(filter_frame,text='Buscar por:').pack(side=tk.LEFT,padx=5)
    combo_filtro=ttk.Combobox(filter_frame,textvariable=var_filtro,values=['marca','modelo','anio','precio','estado'],state='readonly',width=10); combo_filtro.pack(side=tk.LEFT)
    entry_busqueda=ttk.Entry(filter_frame,textvariable=var_busqueda,width=30); entry_busqueda.pack(side=tk.LEFT,padx=5)
    ttk.Button(filter_frame,text='Buscar',command=buscar_autos).pack(side=tk.LEFT,padx=5)
    ttk.Button(filter_frame,text='Mostrar Todos',command=cargar_autos).pack(side=tk.LEFT,padx=5)
    entry_busqueda.bind('<Return>',lambda e:buscar_autos())

    # --- Tabla de resultados ---
    tree=ttk.Treeview(frame,columns=('ID','Marca','Modelo','Año','Precio','Estado','Registro'),show='headings')
    tree.grid(row=1,column=0,columnspan=2,sticky='nsew',padx=5,pady=10)
    for col in tree['columns']:
        tree.heading(col,text=col)
        tree.column(col,anchor=tk.CENTER)
    frame.rowconfigure(1,weight=1); frame.columnconfigure(1,weight=1)
    tree.bind('<<TreeviewSelect>>',lambda e: on_select())

    def on_select():
        sel=tree.selection()
        if sel:
            v=tree.item(sel[0])['values']
            entry_marca.delete(0,tk.END); entry_marca.insert(0,v[1]); entry_marca.config(foreground='black')
            entry_modelo.delete(0,tk.END); entry_modelo.insert(0,v[2]); entry_modelo.config(foreground='black')
            var_anio.set(v[3]); entry_precio.delete(0,tk.END); entry_precio.insert(0,str(v[4]).replace('$','').replace(',',''))
            var_estado.set(v[5])

    cargar_autos()
