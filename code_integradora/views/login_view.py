"""Pantalla 01: inicio de sesión del Sistema CADI."""

import os

import customtkinter as ctk
from PIL import Image

from views.components.helpers import BasePage
from views.components.rutas import ruta_asset
from views.components.ui import boton_primario, campo_con_icono, tarjeta
from views.theme import COLORES, FUENTES


class LoginView(BasePage):
    """Formulario de acceso; la validación la hace AuthController."""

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
        wrap = ctk.CTkFrame(self, fg_color=COLORES["fondo"])
        wrap.pack(fill="both", expand=True)

        card = tarjeta(wrap, width=394, height=580)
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

        ctk.CTkLabel(
            inner,
            text="Número de empleado",
            font=FUENTES["label"],
            text_color=COLORES["texto"],
            anchor="w",
        ).pack(anchor="w")
        caja_user, self.login_user = campo_con_icono(
            inner, "user", "Ej. 0001", ancho=314
        )
        caja_user.pack(pady=(6, 18))
        self.login_user.bind("<Return>", lambda e: self.do_login())

        ctk.CTkLabel(
            inner,
            text="Contraseña",
            font=FUENTES["label"],
            text_color=COLORES["texto"],
            anchor="w",
        ).pack(anchor="w")
        caja_pass, self.login_pass = campo_con_icono(
            inner,
            "key",
            "••••••••",
            ancho=314,
            show="•",
            placeholder_text_color=COLORES["texto"],
        )
        caja_pass.pack(pady=(6, 19))
        self.login_pass.bind("<Return>", lambda e: self.do_login())

        boton_primario(inner, "Iniciar sesión", command=self.do_login, height=44).pack(
            fill="x"
        )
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

    def do_login(self):
        # Evita un segundo envío (Enter doble / doble clic) cuando la vista
        # de login ya fue destruida al entrar al menú.
        if self.auth.usuario_actual is not None:
            return
        u = self.login_user.get().strip()
        p = self.login_pass.get().strip()
        if not u or not p:
            self.login_msg.configure(text="Ingresa usuario y contraseña.")
            return
        try:
            valido = self.auth.verificar(u, p)
        except Exception as exc:
            self.login_msg.configure(text=str(exc))
            return
        if valido:
            self.app.show_main_shell("menu")
        else:
            self.login_msg.configure(
                text="Credenciales incorrectas. Revisa tu número de empleado y contraseña."
            )
