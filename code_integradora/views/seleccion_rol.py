# Primera pantalla: Usuario (checar) o Administrador.

import customtkinter as ctk
from views.components.ui import boton_primario, boton_secundario, tarjeta
from views.theme import COLORES, FUENTES, f


class SeleccionRol(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color=COLORES["fondo"])

        card = tarjeta(self)
        card.place(relx=0.5, rely=0.5, anchor="center")
        ctk.CTkLabel(card, text="Bienvenido a CADI", font=f(26, "bold"),text_color=COLORES["texto"]).pack(padx=60, pady=(40, 4))
        ctk.CTkLabel(card, text="Control de asistencia", font=FUENTES["texto"],text_color=COLORES["texto_secundario"]).pack()
        ctk.CTkLabel(card, text="¿Cómo deseas ingresar?", font=FUENTES["texto"],text_color=COLORES["texto"]).pack(pady=(20, 12))
        botones = ctk.CTkFrame(card, fg_color="transparent")
        botones.pack(padx=40, pady=(0, 40))
        boton_primario(botones, "Usuario", width=170, height=48,command=app.mostrar_bienvenida).pack(side="left", padx=8)
        boton_secundario(botones, "Administrador", width=170, height=48,command=app.show_login).pack(side="left", padx=8)