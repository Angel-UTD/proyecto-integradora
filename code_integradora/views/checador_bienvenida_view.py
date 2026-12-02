#Pantalla donde el empleado elige Entrada o Salida.

import customtkinter as ctk
from views.components.ui import boton_primario, boton_secundario, entrada, tarjeta
from views.theme import COLORES, FUENTES, f


class Bienvenida(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=COLORES["fondo"])
        self.app = app
        card = tarjeta(self)
        card.place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(card, text="Bienvenido a CADI", font=f(26, "bold"),text_color=COLORES["texto"]).pack(padx=60, pady=(40, 4))

        if app.hay_empleados():
            self.mostrar_checador(card)
        else:
            self.mostrar_sin_empleados(card)

    def mostrar_checador(self, card):
        ctk.CTkLabel(card, text="¿Qué tipo de registro deseas ingresar?",font=FUENTES["texto"], text_color=COLORES["texto"]).pack(pady=(20, 12))
        botones = ctk.CTkFrame(card, fg_color="transparent")
        botones.pack(padx=40)
        boton_primario(botones, "Entrada", width=150, height=48,command=lambda: self.elegir("Entrada")).pack(side="left", padx=8)
        boton_secundario(botones, "Salida", width=150, height=48,command=lambda: self.elegir("Salida")).pack(side="left", padx=8)

        ctk.CTkLabel(card, text="¿Sin cámara? Escribe tu número de empleado:",font=FUENTES["detalle_label"], text_color=COLORES["aux"]).pack(pady=(24, 6))
        self.numero = entrada(card, placeholder="Opcional", width=200)
        self.numero.pack(pady=(0, 20))
        boton_secundario(card, "Volver", width=120, height=36,command=self.app.show_inicio).pack(pady=(0, 30))

    def mostrar_sin_empleados(self, card):
        ctk.CTkLabel(card, text="No hay ningún empleado registrado...",font=FUENTES["texto"], text_color=COLORES["texto"]).pack(pady=(20, 12))
        botones = ctk.CTkFrame(card, fg_color="transparent")
        botones.pack(padx=40, pady=(0, 40))
        boton_primario(botones, "Registrar personal", width=190, height=48,command=self.app.show_login).pack(side="left", padx=8)
        boton_secundario(botones, "Volver", width=120, height=48,command=self.app.show_inicio).pack(side="left", padx=8)

    def elegir(self, tipo):
        self.app.registrar_checado(tipo, self.numero.get().strip())