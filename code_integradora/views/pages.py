import customtkinter as ctk
import os
import threading
from datetime import datetime
import locale
from views.theme import COLORES, FUENTES
from views.components.ui import tarjeta, boton_primario, boton_secundario, entrada, etiqueta, titulo_pagina, pill
import data_store

try:
    locale.setlocale(locale.LC_TIME, 'es_ES.UTF-8')
except Exception:
    try:
        locale.setlocale(locale.LC_TIME, 'Spanish_Spain.1252')
    except Exception:
        pass

def fecha_es(dt=None):
    dt = dt or datetime.now()
    dias=["Lunes","Martes","Miércoles","Jueves","Viernes","Sábado","Domingo"]
    meses=["enero","febrero","marzo","abril","mayo","junio","julio","agosto","septiembre","octubre","noviembre","diciembre"]
    return f"{dias[dt.weekday()]}, {dt.day} de {meses[dt.month-1]} de {dt.year}"

class BasePage(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=COLORES["fondo"])
        self.app = app

class MenuPrincipal(BasePage):
    def __init__(self, master, app):
        super().__init__(master, app)
        # top bar
        top = ctk.CTkFrame(self, fg_color=COLORES["rojo"], height=56, corner_radius=0)
        top.pack(fill="x", side="top")
        top.pack_propagate(False)
        left = ctk.CTkFrame(top, fg_color="transparent")
        left.pack(side="left", padx=16, pady=6)
        try:
            from PIL import Image
            assets = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")
            logo_path = next((os.path.join(assets, n) for n in ("logo.jpg","logo.jpeg","logo.png") if os.path.exists(os.path.join(assets, n))), None)
            if logo_path:
                img = Image.open(logo_path)
                self._top_logo = ctk.CTkImage(light_image=img, dark_image=img, size=(34,34))
                ctk.CTkLabel(left, image=self._top_logo, text="").pack(side="left", padx=(0,8))
        except Exception:
            pass
        ctk.CTkLabel(left, text="Control de asistencia", font=("Segoe UI",14,"bold"), text_color="white").pack(side="left")
        boton_primario(top, text="↪  Cerrar sesión", command=app.logout, width=160, height=34).pack(side="right", padx=16, pady=10)

        center = ctk.CTkFrame(self, fg_color=COLORES["fondo"])
        center.pack(expand=True, fill="both")
        ctk.CTkLabel(center, text="Bienvenido", font=FUENTES["titulo"], text_color=COLORES["texto"]).pack(pady=(40,0))
        ctk.CTkLabel(center, text="Selecciona el módulo con el que deseas trabajar", font=FUENTES["subtitulo"], text_color=COLORES["texto_secundario"]).pack(pady=(4,20))

        cards = ctk.CTkFrame(center, fg_color="transparent")
        cards.pack()

        # Personal card
        c1 = tarjeta(cards, width=420, height=260)
        c1.grid(row=0,column=0,padx=12,pady=10); c1.grid_propagate(False)
        icon1 = ctk.CTkLabel(c1, text="👤", width=48, height=48, fg_color=COLORES["gris_icono"], corner_radius=24, font=("Segoe UI",20))
        icon1.place(x=20,y=20)
        ctk.CTkLabel(c1, text="Personal", font=("Segoe UI",18,"bold"), text_color=COLORES["texto"]).place(x=20,y=78)
        ctk.CTkLabel(c1, text="Da de alta empleados, consulta sus datos y\nactualízalos cuando sea necesario.", font=FUENTES["texto"], text_color=COLORES["texto_secundario"], justify="left").place(x=20,y=112)
        pills = ctk.CTkFrame(c1, fg_color="transparent"); pills.place(x=20,y=160)
        pill(pills,"Registrar",COLORES["amarillo"],"#000").pack(side="left",padx=(0,6))
        pill(pills,"Actualizar",COLORES["pill_morado"],COLORES["pill_morado_texto"]).pack(side="left",padx=6)
        pill(pills,"Consultar",COLORES["pill_verde"],COLORES["pill_verde_texto"]).pack(side="left",padx=6)
        boton_primario(c1, text="Entrar a Personal", command=lambda: app.show_page("p_reg"), width=200).place(x=20,y=205)

        # Checados card
        c2 = tarjeta(cards, width=420, height=260)
        c2.grid(row=0,column=1,padx=12,pady=10); c2.grid_propagate(False)
        icon2 = ctk.CTkLabel(c2, text="📋", width=48, height=48, fg_color=COLORES["gris_icono"], corner_radius=24, font=("Segoe UI",20))
        icon2.place(x=20,y=20)
        ctk.CTkLabel(c2, text="Checados", font=("Segoe UI",18,"bold"), text_color=COLORES["texto"]).place(x=20,y=78)
        ctk.CTkLabel(c2, text="Registra entradas y salidas, corrige registros,\nconsulta el historial o elimina un checado.", font=FUENTES["texto"], text_color=COLORES["texto_secundario"], justify="left").place(x=20,y=112)
        pills2 = ctk.CTkFrame(c2, fg_color="transparent"); pills2.place(x=20,y=160)
        pill(pills2,"Registrar",COLORES["amarillo"],"#000").pack(side="left",padx=(0,6))
        pill(pills2,"Actualizar",COLORES["pill_morado"],COLORES["pill_morado_texto"]).pack(side="left",padx=6)
        pill(pills2,"Consultar",COLORES["pill_verde"],COLORES["pill_verde_texto"]).pack(side="left",padx=6)
        pill(pills2,"Eliminar",COLORES["pill_rojo"],COLORES["pill_rojo_texto"]).pack(side="left",padx=6)
        boton_primario(c2, text="Entrar a Checados", command=lambda: app.show_page("c_reg"), width=200).place(x=20,y=205)

class RegistrarPersonal(BasePage):
    def __init__(self, master, app):
        super().__init__(master, app)
        wrap = ctk.CTkFrame(self, fg_color="transparent")
        wrap.pack(fill="both", expand=True, padx=24, pady=16)
        titulo_pagina(wrap, "Registrar personal", "Agrega a un nuevo empleado al sistema")
        form = tarjeta(wrap)
        form.pack(fill="x", pady=4)
        g = ctk.CTkFrame(form, fg_color="transparent")
        g.pack(fill="x", padx=16, pady=16)
        for i in range(3): g.grid_columnconfigure(i, weight=1)
        self.vars = {}
        def add(label, key, r,c, placeholder="", colspan=1, widget="entry", values=None):
            etiqueta(g,label,bold=True).grid(row=r*2,column=c,sticky="w",padx=8,pady=(6,0),columnspan=colspan)
            if widget=="combo":
                w = ctk.CTkComboBox(g, values=values or [], height=38, border_color=COLORES["borde_input"])
                if values:
                    w.set(values[0])
            else:
                w = entrada(g, placeholder=placeholder)
            w.grid(row=r*2+1,column=c,sticky="ew",padx=8,pady=(0,6),columnspan=colspan)
            self.vars[key]=w
        add("Número de empleado","numero_empleado",0,0,"Ej. 1007")
        add("Puesto","puesto",0,1,widget="combo",values=["Selecciona un puesto","Docente","Administrativo","Prefecto","Intendencia"])
        add("Nombre(s)","nombre1",1,0)
        add("Apellido paterno","apellido1",1,1)
        add("Apellido materno","apellido2",1,2)
        add("Codigo Postal","cp",2,0)
        add("Calle","calle",2,1)
        add("Colonia","colonia",2,2)
        add("Correo electrónico","correo",3,0,"correo@secundaria.edu.mx",colspan=2)
        add("Teléfono","telefono",3,2,"618 000 0000")
        add("Estatus","estatus",4,0,widget="combo",values=["Matutino","Vespertino"])
        add("Área","area",4,1,"Matematicas")
        add("Fecha de ingreso","fecha_ingreso",4,2, datetime.now().strftime("%d/%m/%Y"))

        actions = ctk.CTkFrame(form, fg_color="transparent")
        actions.pack(fill="x", padx=16, pady=(0,16))
        btns = ctk.CTkFrame(actions, fg_color="transparent"); btns.pack(side="right")
        boton_secundario(btns, "Cancelar", command=self.limpiar, width=120).pack(side="left", padx=6)
        boton_primario(btns, "✓  Guardar empleado", command=self.guardar, width=180).pack(side="left", padx=6)
        ctk.CTkButton(form, text="📷  Capturar rostro (opcional)", command=self.capturar_rostro,
                      fg_color="transparent", border_width=1, border_color=COLORES["borde_input"],
                      text_color=COLORES["texto"], hover_color="#F3F4F6", height=34).pack(anchor="w", padx=24, pady=(0,12))
        self.msg = ctk.CTkLabel(form, text="", font=FUENTES["texto"], text_color="#059669")
        self.msg.pack(anchor="e", padx=24, pady=(0,8))

    def val(self,k):
        w=self.vars[k]; return w.get() if hasattr(w,'get') else ""
    def limpiar(self):
        for k,w in self.vars.items():
            try: w.delete(0,'end')
            except Exception:
                try: w.set("")
                except Exception: pass
        self.msg.configure(text="")
    def guardar(self):
        data={k:self.val(k) for k in self.vars}
        if not data.get("nombre1") or not data.get("apellido1"):
            self.msg.configure(text="Completa al menos nombre y apellido paterno.", text_color=COLORES["pill_rojo_texto"]); return
        num=str(data.get("numero_empleado") or "").strip()
        if num and not num.isdigit():
            self.msg.configure(text="El número de empleado debe ser numérico.", text_color=COLORES["pill_rojo_texto"]); return
        try:
            nid = data_store.save_personal(data)
            self.msg.configure(text=f"Empleado guardado (No. {nid}).", text_color="#059669")
        except Exception as e:
            self.msg.configure(text=f"Error: {e}", text_color=COLORES["pill_rojo_texto"])
    def capturar_rostro(self):
        num = self.val("numero_empleado").strip()
        nombre = (self.val("nombre1") + " " + self.val("apellido1")).strip() or "Empleado"
        if not num:
            self.msg.configure(text="Ingresa o guarda el número de empleado antes de capturar el rostro.", text_color=COLORES["pill_rojo_texto"])
            return
        try:
            import opencv_face
            ok, msg = opencv_face.capture_faces(num, nombre)
            self.msg.configure(text=msg, text_color="#059669" if ok else COLORES["pill_rojo_texto"])
        except Exception as e:
            self.msg.configure(text=f"No se pudo abrir cámara/OpenCV: {e}", text_color=COLORES["pill_rojo_texto"])

class RegistrarChecado(BasePage):
    def __init__(self, master, app):
        super().__init__(master, app)
        wrap = ctk.CTkFrame(self, fg_color="transparent")
        wrap.pack(fill="both", expand=True, padx=24, pady=16)
        titulo_pagina(wrap, "Registrar checado", "Registra la entrada o salida de un empleado")
        body = ctk.CTkFrame(wrap, fg_color="transparent"); body.pack(fill="both", expand=True)
        body.grid_columnconfigure(0, weight=3); body.grid_columnconfigure(1, weight=2)

        left = tarjeta(body); left.grid(row=0,column=0,sticky="nsew",padx=(0,10),pady=4)
        right = tarjeta(body); right.grid(row=0,column=1,sticky="nsew",padx=(10,0),pady=4)

        lf = ctk.CTkFrame(left, fg_color="transparent"); lf.pack(fill="both", expand=True, padx=16, pady=16)
        etiqueta(lf,"Número de empleado",bold=True).pack(anchor="w")
        self.emp_num = entrada(lf, placeholder="Ej. 1007"); self.emp_num.pack(fill="x", pady=(0,8))
        self.emp_num.bind("<FocusOut>", lambda e: self.autollenar())
        etiqueta(lf,"Nombre del empleado",bold=True).pack(anchor="w")
        self.emp_nom = entrada(lf, placeholder="Se rellena automáticamente"); self.emp_nom.pack(fill="x", pady=(0,8))
        row = ctk.CTkFrame(lf, fg_color="transparent"); row.pack(fill="x")
        colf = ctk.CTkFrame(row, fg_color="transparent"); colf.pack(side="left", fill="x", expand=True, padx=(0,6))
        colh = ctk.CTkFrame(row, fg_color="transparent"); colh.pack(side="left", fill="x", expand=True, padx=(6,0))
        etiqueta(colf,"Fecha",bold=True).pack(anchor="w"); self.fecha_e = entrada(colf); self.fecha_e.pack(fill="x", pady=(0,8))
        etiqueta(colh,"Hora",bold=True).pack(anchor="w"); self.hora_e = entrada(colh); self.hora_e.pack(fill="x", pady=(0,8))
        self.set_now()
        etiqueta(lf,"Tipo de registro",bold=True).pack(anchor="w", pady=(4,2))
        segf = ctk.CTkFrame(lf, fg_color="transparent"); segf.pack(anchor="w", pady=(0,8))
        self.tipo_var = ctk.StringVar(value="Entrada")
        self.btn_ent = ctk.CTkButton(segf, text="Entrada", width=120, command=lambda:self.set_tipo("Entrada"))
        self.btn_sal = ctk.CTkButton(segf, text="Salida", width=120, command=lambda:self.set_tipo("Salida"))
        self.btn_ent.pack(side="left", padx=(0,6)); self.btn_sal.pack(side="left")
        self.set_tipo("Entrada")
        etiqueta(lf,"Observaciones (opcional)",bold=True).pack(anchor="w")
        self.obs = ctk.CTkTextbox(lf, height=90, border_width=1, border_color=COLORES["borde_input"], fg_color="white")
        self.obs.pack(fill="x", pady=(0,10))
        try: self.obs._textbox.configure(insertbackground=COLORES["texto"])
        except Exception: pass
        actions = ctk.CTkFrame(lf, fg_color="transparent"); actions.pack(fill="x")
        boton_secundario(actions, "Cancelar", command=self.limpiar, width=110).pack(side="left", padx=(0,6))
        boton_primario(actions, "✓  Registrar checado", command=self.registrar, width=170).pack(side="left")
        ctk.CTkButton(lf, text="📷  Registrar con cámara", command=self.registrar_camara,
                      fg_color=COLORES["blanco"], border_width=1, border_color=COLORES["borde_tarjeta"],
                      text_color=COLORES["texto"], hover_color="#FCE7E7", height=36).pack(anchor="w", pady=(10,0))
        self.msg = ctk.CTkLabel(lf, text="", font=FUENTES["texto"], text_color="#059669"); self.msg.pack(anchor="w", pady=(6,0))

        # right panel
        rf = ctk.CTkFrame(right, fg_color="transparent"); rf.pack(fill="both", expand=True, padx=16, pady=16)
        ctk.CTkLabel(rf, text="Hora actual", font=FUENTES["label_bold"], text_color=COLORES["texto"]).pack(anchor="w")
        self.clock_lbl = ctk.CTkLabel(rf, text="--:--:--", font=FUENTES["reloj"], text_color=COLORES["texto"])
        self.clock_lbl.pack(anchor="w", pady=(4,0))
        self.date_lbl = ctk.CTkLabel(rf, text=fecha_es(), font=FUENTES["texto"], text_color=COLORES["texto_secundario"])
        self.date_lbl.pack(anchor="w", pady=(0,8))
        ctk.CTkFrame(rf, height=1, fg_color=COLORES["borde_input"]).pack(fill="x", pady=8)
        ctk.CTkLabel(rf, text="Últimos registros", font=FUENTES["label_bold"], text_color=COLORES["texto"]).pack(anchor="w")
        self.list_frame = ctk.CTkFrame(rf, fg_color="transparent"); self.list_frame.pack(fill="both", expand=True, pady=(6,0))
        self.refresh_list()
        self.tick()

    def set_tipo(self,t):
        self.tipo_var.set(t)
        if t=="Entrada":
            self.btn_ent.configure(fg_color=COLORES["amarillo"], text_color="#000", hover_color=COLORES["amarillo_hover"])
            self.btn_sal.configure(fg_color=COLORES["blanco"], text_color=COLORES["texto"], border_width=1, border_color=COLORES["borde_input"])
        else:
            self.btn_sal.configure(fg_color=COLORES["amarillo"], text_color="#000", hover_color=COLORES["amarillo_hover"])
            self.btn_ent.configure(fg_color=COLORES["blanco"], text_color=COLORES["texto"], border_width=1, border_color=COLORES["borde_input"])
    def set_now(self):
        now=datetime.now()
        self.fecha_e.delete(0,'end'); self.fecha_e.insert(0, now.strftime("%d/%m/%Y"))
        self.hora_e.delete(0,'end'); self.hora_e.insert(0, now.strftime("%I:%M:%S %p").lower().replace('am','a. m.').replace('pm','p. m.'))
    def autollenar(self):
        num=self.emp_num.get().strip()
        if not num: return
        p=data_store.get_personal(num)
        if p:
            nombre=f"{p.get('nombre1','')} {p.get('apellido1','')}".strip()
            self.emp_nom.delete(0,'end'); self.emp_nom.insert(0,nombre)
    def tick(self):
        now=datetime.now()
        self.clock_lbl.configure(text=now.strftime("%I:%M:%S %p").lower().replace('am','a. m.').replace('pm','p. m.'))
        self.date_lbl.configure(text=fecha_es(now))
        try: self.after(1000, self.tick)
        except Exception: pass
    def refresh_list(self):
        for w in self.list_frame.winfo_children(): w.destroy()
        rows=data_store.list_checados(limit=6)
        if not rows:
            ctk.CTkLabel(self.list_frame,text="Sin registros aún",text_color=COLORES["texto_secundario"]).pack(anchor="w"); return
        for r in rows:
            item=ctk.CTkFrame(self.list_frame, fg_color="transparent"); item.pack(fill="x", pady=4)
            tagbg = COLORES["pill_rosa"] if r.get('tipo')=='Entrada' else "#DBEAFE"
            tagfg = COLORES["pill_rosa_texto"] if r.get('tipo')=='Entrada' else "#1E40AF"
            pill(item, r.get('tipo',''), tagbg, tagfg).pack(side="left", padx=(0,8))
            ctk.CTkLabel(item, text=f"{r.get('nombre','')}  {r.get('hora','')}", text_color=COLORES["texto"], font=FUENTES["texto"]).pack(side="left")
    def limpiar(self):
        self.emp_num.delete(0,'end'); self.emp_nom.delete(0,'end'); self.obs.delete("1.0","end"); self.set_now(); self.msg.configure(text="")
    def registrar(self):
        num=self.emp_num.get().strip(); nombre=self.emp_nom.get().strip() or "(sin nombre)"
        if not num: self.msg.configure(text="Ingresa el número de empleado.", text_color=COLORES["pill_rojo_texto"]); return
        data={"numero_empleado":num,"nombre":nombre,"fecha":self.fecha_e.get(),"hora":self.hora_e.get(),"tipo":self.tipo_var.get(),"observacion":self.obs.get("1.0","end").strip()}
        try:
            data_store.add_checado(data)
            self.msg.configure(text="Checado registrado.", text_color="#059669")
            self.refresh_list()
        except Exception as e:
            self.msg.configure(text=f"Error: {e}", text_color=COLORES["pill_rojo_texto"])
    def registrar_camara(self):
        try:
            import opencv_face
            ok, res = opencv_face.recognize_face()
            if ok and isinstance(res, dict):
                self.emp_num.delete(0,'end'); self.emp_num.insert(0, str(res.get('numero_empleado','')))
                self.emp_nom.delete(0,'end'); self.emp_nom.insert(0, res.get('nombre',''))
                self.set_now()
                self.msg.configure(text="Rostro reconocido: verifica Entrada/Salida y confirma.", text_color="#059669")
            else:
                self.msg.configure(text=str(res), text_color=COLORES["pill_rojo_texto"])
        except Exception as e:
            self.msg.configure(text=f"No se pudo usar la cámara/OpenCV: {e}", text_color=COLORES["pill_rojo_texto"])

class TablaPage(BasePage):
    """Página genérica con tabla para consultar/historial/actualizar/eliminar."""
    def __init__(self, master, app, titulo, subtitulo, modo="consultar"):
        super().__init__(master, app)
        self.modo=modo
        wrap = ctk.CTkFrame(self, fg_color="transparent")
        wrap.pack(fill="both", expand=True, padx=24, pady=16)
        titulo_pagina(wrap, titulo, subtitulo)
        card = tarjeta(wrap); card.pack(fill="both", expand=True)
        top = ctk.CTkFrame(card, fg_color="transparent"); top.pack(fill="x", padx=16, pady=12)
        self.q = entrada(top, placeholder="Buscar por número o nombre...", width=320); self.q.pack(side="left")
        boton_primario(top, "Buscar", command=self.refresh, width=100).pack(side="left", padx=8)
        if modo in ("actualizar","eliminar","c_act","c_del"):
            self.sel_entry = entrada(top, placeholder="ID/No. a modificar/eliminar", width=220); self.sel_entry.pack(side="left", padx=8)
            if modo == "c_del":
                boton_primario(top, "Eliminar checado", command=self.eliminar, width=170).pack(side="left")
            elif modo == "c_act":
                boton_primario(top, "Cargar checado", command=self.cargar_checado, width=150).pack(side="left")
                boton_primario(top, "Eliminar", command=self.eliminar, width=100).pack(side="left", padx=4)
            elif modo=="actualizar":
                boton_primario(top, "Cargar para editar", command=self.cargar, width=150).pack(side="left")
        self.table = ctk.CTkTextbox(card, fg_color="white", border_width=1, border_color=COLORES["borde_input"], font=("Consolas", 11))
        self.table.pack(fill="both", expand=True, padx=16, pady=(0,16))
        self.edit_frame = None
        self.refresh()

    def refresh(self):
        self.table.configure(state="normal"); self.table.delete("1.0","end")
        qv = self.q.get().strip() if hasattr(self,'q') else ""
        if self.modo in ("historial","c_act","c_del","eliminar_checado"):
            rows = data_store.list_checados(limit=100, include_deleted=(self.modo=="historial"))
            header = f"{'ID':<5} {'No.Emp':<8} {'Nombre':<22} {'Fecha':<12} {'Hora':<12} {'Tipo':<10} {'Estado':<10} {'Obs'}\n"
            self.table.insert("end", header + "-"*100 + "\n")
            for r in rows:
                self.table.insert("end", f"{r.get('id',''):<5} {str(r.get('numero_empleado','')):<8} {str(r.get('nombre',''))[:22]:<22} {str(r.get('fecha','')):<12} {str(r.get('hora','')):<12} {str(r.get('tipo','')):<10} {str(r.get('estado','')):<10} {str(r.get('observacion',''))}\n")
        else:
            rows = data_store.list_personal(qv)
            header = f"{'No.':<6} {'Nombre':<26} {'Puesto/Área':<18} {'Estatus':<12} {'Correo':<24} {'Tel'}\n"
            self.table.insert("end", header + "-"*100 + "\n")
            for r in rows:
                nombre=f"{r.get('nombre1','')} {r.get('apellido1','')} {r.get('apellido2','')}".strip()
                pa=f"{r.get('puesto','')}/{r.get('area','')}"
                self.table.insert("end", f"{str(r.get('numero_empleado','')):<6} {nombre[:26]:<26} {pa[:18]:<18} {str(r.get('estatus','')):<12} {str(r.get('correo',''))[:24]:<24} {str(r.get('telefono',''))}\n")
        self.table.configure(state="disabled")

    def eliminar(self):
        try:
            cid=int(self.sel_entry.get().strip()); data_store.delete_checado(cid); self.refresh()
        except Exception: pass
    def cargar(self):
        try:
            num=self.sel_entry.get().strip(); p=data_store.get_personal(num)
            if not p or self.edit_frame: return
            self.edit_frame = tarjeta(self); self.edit_frame.pack(fill="x", padx=24, pady=(0,12))
            f=ctk.CTkFrame(self.edit_frame, fg_color="transparent"); f.pack(fill="x", padx=12, pady=12)
            self.e_nombre=entrada(f, placeholder="Nombre(s)"); self.e_nombre.insert(0,p.get('nombre1','')); self.e_nombre.pack(side="left", padx=4)
            self.e_ap1=entrada(f, placeholder="Apellido paterno"); self.e_ap1.insert(0,p.get('apellido1','')); self.e_ap1.pack(side="left", padx=4)
            self.e_area=entrada(f, placeholder="Área"); self.e_area.insert(0,p.get('area','')); self.e_area.pack(side="left", padx=4)
            self.e_puesto=entrada(f, placeholder="Puesto"); self.e_puesto.insert(0,p.get('puesto','')); self.e_puesto.pack(side="left", padx=4)
            def save():
                data=dict(p); data['nombre1']=self.e_nombre.get(); data['apellido1']=self.e_ap1.get(); data['area']=self.e_area.get(); data['puesto']=self.e_puesto.get()
                data_store.save_personal(data, num); self.edit_frame.destroy(); self.edit_frame=None; self.refresh()
            boton_primario(f, "Guardar cambios", command=save, width=140).pack(side="left", padx=6)
        except Exception: pass

    def cargar_checado(self):
        try:
            cid=int(self.sel_entry.get().strip()); r=data_store.get_checado(cid)
            if not r or self.edit_frame: return
            self.edit_frame = tarjeta(self); self.edit_frame.pack(fill="x", padx=24, pady=(0,12))
            f=ctk.CTkFrame(self.edit_frame, fg_color="transparent"); f.pack(fill="x", padx=12, pady=12)
            self.e_fecha=entrada(f, placeholder="Fecha"); self.e_fecha.insert(0,str(r.get('fecha',''))); self.e_fecha.pack(side="left", padx=4)
            self.e_hora=entrada(f, placeholder="Hora"); self.e_hora.insert(0,str(r.get('hora',''))); self.e_hora.pack(side="left", padx=4)
            self.e_tipo=ctk.CTkComboBox(f, values=["Entrada","Salida"], width=120); self.e_tipo.set(r.get('tipo','Entrada')); self.e_tipo.pack(side="left", padx=4)
            self.e_obs=entrada(f, placeholder="Observación", width=260); self.e_obs.insert(0,str(r.get('observacion',''))); self.e_obs.pack(side="left", padx=4)
            def save():
                data={'fecha':self.e_fecha.get(),'hora':self.e_hora.get(),'tipo':self.e_tipo.get(),'observacion':self.e_obs.get()}
                data_store.update_checado(cid, data); self.edit_frame.destroy(); self.edit_frame=None; self.refresh()
            boton_primario(f, "Guardar checado", command=save, width=140).pack(side="left", padx=6)
        except Exception: pass
















