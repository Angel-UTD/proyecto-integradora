"""Pantalla 01: inicio de sesión del Sistema CADI."""

import os

import customtkinter as ctk
from PIL import Image

from controllers import validaciones as val
from views.components.campo_validado import CampoValidado
from views.components.helpers import BasePage
from views.components.rutas import ruta_asset
from views.components.ui import boton_primario, boton_secundario, tarjeta
from views.theme import COLORES, FUENTES


class LoginView(BasePage):
    """Formulario de acceso; valida la captura antes de autenticar."""

    def __init__(
        self,
        master,
        app,
        empleados=None,
        checados=None,
        reportes=None,
        camara=None,
        auth=None,
    ):
        super().__init__(master, app, empleados, checados, reportes, camara, auth)
        self._guardando = False
        wrap = ctk.CTkFrame(self, fg_color=COLORES["fondo"])
        wrap.pack(fill="both", expand=True)
        boton_secundario(wrap, "Volver", command=app.show_inicio, width=110, height=40).place(x=32, y=32)
        card = tarjeta(wrap, width=394, height=650)
        card.place(relx=0.5, rely=0.5, anchor="center")
        card.pack_propagate(False)

        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=40, pady=40)

        # Área de logo 322x179; la imagen mide ~168 px de alto.
        logo_area = ctk.CTkFrame(inner, fg_color="transparent", width=314, height=170)
        logo_area.pack(pady=(0, 22))
        logo_area.pack_propagate(False)
        try:
            ruta = next(
                (
                    ruta_asset(n)
                    for n in ("logo.png", "logo.jpg", "logo.jpeg")
                    if os.path.exists(ruta_asset(n))
                ),
                None,
            )
            if ruta:
                img = Image.open(ruta).convert("RGBA")
                alto = 168
                ancho = min(314, round(img.width * alto / img.height))
                self._login_logo = ctk.CTkImage(
                    light_image=img, dark_image=img, size=(ancho, alto)
                )
                ctk.CTkLabel(logo_area, image=self._login_logo, text="").pack(
                    expand=True
                )
            else:
                ctk.CTkLabel(
                    logo_area,
                    text="Sistema CADI",
                    font=FUENTES["titulo"],
                    text_color=COLORES["texto"],
                ).pack(expand=True)
        except Exception:
            ctk.CTkLabel(
                logo_area,
                text="Sistema CADI",
                font=FUENTES["titulo"],
                text_color=COLORES["texto"],
            ).pack(expand=True)

        ctk.CTkLabel(
            inner,
            text="Iniciar sesión",
            font=FUENTES["titulo"],
            text_color=COLORES["texto"],
        ).pack(anchor="w")
        ctk.CTkLabel(
            inner,
            text="Ingresa tu número de empleado y contraseña para continuar.",
            font=FUENTES["subtitulo"],
            text_color=COLORES["texto_secundario"],
            wraplength=314,
            justify="left",
            anchor="w",
        ).pack(anchor="w", pady=(6, 11))

        self.campos = {}
        self.campos["usuario"] = CampoValidado(
            inner,
            "usuario",
            "Número de empleado",
            formulario=self,
            tipo="icono",
            icono="user",
            placeholder="Ej. 0001",
            ancho=314,
            al_enter=self.do_login,
        )
        self.campos["usuario"].pack(fill="x", pady=(0, 18))

        self.campos["contrasena"] = CampoValidado(
            inner,
            "contrasena",
            "Contraseña",
            formulario=self,
            tipo="icono",
            icono="key",
            placeholder="••••••••",
            ancho=314,
            password=True,
            al_enter=self.do_login,
        )
        self.campos["contrasena"].pack(fill="x", pady=(0, 19))
        self.login_user = self.campos["usuario"]
        self.login_pass = self.campos["contrasena"]

        self.btn_login = boton_primario(
            inner, "Iniciar sesión", command=self.do_login, height=44
        )
        self.btn_login.pack(fill="x")
        self.login_msg = ctk.CTkLabel(
            inner,
            text="",
            font=FUENTES["texto"],
            text_color=COLORES["obligatorio"],
            wraplength=314,
            height=32,
            justify="left",
        )
        self.login_msg.pack(anchor="w", pady=(8, 0))
        self.login_msg.pack_propagate(False)
        aviso = getattr(self.app, "bd_error", "")
        if aviso:
            self.login_msg.configure(text=aviso)
        self._recalcular_boton()
        self.after(100, self.campos["usuario"].enfocar)

    def _recalcular_boton(self):
        if not hasattr(self, "btn_login"):
            return
        valido = all(campo.valido_para_boton() for campo in self.campos.values())
        self.btn_login.configure(
            state="normal" if valido and not self._guardando else "disabled"
        )

    def campo_cambiado(self, campo):
        self._recalcular_boton()

    def do_login(self):
        # Evita un segundo envío (Enter doble / doble clic) cuando la vista
        # de login ya fue destruida al entrar al menú.
        if self._guardando or self.auth.usuario_actual is not None:
            return
        for campo in self.campos.values():
            campo.normalizar()

        primero = None
        hay_errores = False
        for campo in self.campos.values():
            if not campo.marcar_si_invalido():
                hay_errores = True
                if primero is None:
                    primero = campo
        if hay_errores:
            if primero is not None:
                primero.enfocar()
            self.login_msg.configure(text=val.MSG_REVISA)
            return

        self.login_msg.configure(text="")
        u = self.campos["usuario"].get()
        p = self.campos["contrasena"].get()
        self._guardando = True
        self._recalcular_boton()
        try:
            valido = self.auth.verificar(u, p)
        except Exception as exc:
            self._guardando = False
            self._recalcular_boton()
            self.login_msg.configure(text=str(exc))
            return
        self._guardando = False
        if valido:
            self.app.show_main_shell("menu")
        else:
            self._recalcular_boton()
            self.login_msg.configure(
                text="Credenciales incorrectas. Revisa tu número de empleado y contraseña."
            )
