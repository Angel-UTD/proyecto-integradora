"""Campo de formulario con captura validada, borde rojo y mensaje en línea.

Une una regla de ``controllers.validaciones`` con un control de
CustomTkinter. La vista no repite reglas: solo crea el campo y el formulario
recibe avisos para habilitar o deshabilitar su botón.
"""

import re
import tkinter

import customtkinter as ctk

from controllers import validaciones as val
from views.components.calendario import Calendario
from views.components.ui import campo_con_icono, combo, entrada
from views.theme import COLORES, FUENTES, f

ROJO = COLORES["obligatorio"]
BORDE_NORMAL = COLORES["borde_input"]
ANCHO_BORDE_ERROR = 1.5
TEXTO_ETIQUETA = "#111827"
TEXTO_PLACEHOLDER = "#9CA3AF"

_MSG_CAMPO = {
    "numero_empleado": val.MSG_SOLO_NUMEROS,
    "id_checado": val.MSG_SOLO_NUMEROS,
    "usuario": val.MSG_SOLO_NUMEROS,
    "cp": val.MSG_SOLO_NUMEROS,
    "nombre": val.MSG_SOLO_LETRAS,
    "nombre1": val.MSG_SOLO_LETRAS,
    "nombre2": val.MSG_SOLO_LETRAS,
    "apellido1": val.MSG_SOLO_LETRAS,
    "apellido2": val.MSG_SOLO_LETRAS,
    "calle": val.MSG_CARACTERES,
    "colonia": val.MSG_CARACTERES,
    "area": val.MSG_CARACTERES,
    "correo": val.MSG_CARACTERES,
    "telefono": val.MSG_SOLO_NUMEROS,
    "fecha": val.MSG_SOLO_NUMEROS,
    "fecha_ingreso": val.MSG_SOLO_NUMEROS,
    "fecha_desde": val.MSG_SOLO_NUMEROS,
    "fecha_hasta": val.MSG_SOLO_NUMEROS,
    "hora": val.MSG_HORA,
    "observacion": val.MSG_CARACTERES,
    "busqueda": val.MSG_CARACTERES,
    "contrasena": val.MSG_MAX_CONTRASENA,
}


class CampoValidado(ctk.CTkFrame):
    """Etiqueta + control + mensaje de error en la misma fila de la etiqueta."""

    def __init__(
        self,
        master,
        campo,
        texto=None,
        *,
        formulario=None,
        tipo="texto",
        valores=None,
        placeholder="",
        icono=None,
        obligatorio=None,
        ancho=200,
        mostrar_etiqueta=True,
        password=False,
        valor_inicial=None,
        solo_lectura=False,
        al_enter=None,
        contador=False,
        alto=80,
    ):
        super().__init__(master, fg_color="transparent")
        self.campo = campo
        self.formulario = formulario
        self.tipo = tipo
        self.solo_lectura = bool(solo_lectura)
        self._password = bool(password)
        self._al_enter_cb = al_enter
        self._placeholder = str(placeholder or "")
        self._con_placeholder = tipo == "texto_largo" and bool(self._placeholder)
        self._entry_placeholder_activo = False
        self._contador_lbl = None
        regla = val.REGLAS.get(campo, {})
        self.obligatorio = (
            bool(regla.get("obligatorio", True))
            if obligatorio is None
            else bool(obligatorio)
        )
        self._externo = ""
        self._temporal = False
        self._tocado = False
        self._after = None
        self._ajustando = False
        self._pegando = False
        self._previo = ""
        self._widget = None
        self._entry = None
        self._borde = None
        self._var = None
        self._borde_ancho_normal = 1
        self._inicial = str(valores[0]) if tipo == "combo" and valores else ""

        fila = ctk.CTkFrame(self, fg_color="transparent")
        fila.pack(fill="x")
        fila.grid_columnconfigure(0, weight=0)
        fila.grid_columnconfigure(1, weight=1)
        if mostrar_etiqueta:
            etiqueta_box = ctk.CTkFrame(fila, fg_color="transparent")
            etiqueta_box.grid(row=0, column=0, sticky="w")
            ctk.CTkLabel(
                etiqueta_box,
                text=str(texto or campo),
                font=FUENTES["label_bold"],
                text_color=TEXTO_ETIQUETA,
                anchor="w",
                height=16,
            ).pack(side="left")
            if self.obligatorio:
                ctk.CTkLabel(
                    etiqueta_box,
                    text=" *",
                    font=FUENTES["label_bold"],
                    text_color=ROJO,
                    anchor="w",
                    height=16,
                ).pack(side="left")
        self.msg = ctk.CTkLabel(
            fila,
            text="",
            font=f(11, "regular"),
            text_color=ROJO,
            anchor="e",
            height=16,
        )
        self.msg.grid(row=0, column=1, sticky="e", padx=(8, 0))
        if contador:
            maximo = val.REGLAS.get(campo, {}).get("max", "")
            self._contador_lbl = ctk.CTkLabel(
                fila,
                text=f"0/{maximo}",
                font=f(11, "regular"),
                text_color=COLORES["aux"],
                anchor="e",
                height=16,
            )
            self._contador_lbl.grid(row=0, column=2, sticky="e", padx=(8, 0))

        cuerpo = ctk.CTkFrame(self, fg_color="transparent")
        cuerpo.pack(fill="x", pady=(6, 0))
        self._construir(
            cuerpo, tipo, valores, placeholder, icono, ancho, password, alto
        )

        if valor_inicial is not None:
            self.set(valor_inicial)
        else:
            if self.tipo not in ("combo", "texto_largo") and self._placeholder:
                self._mostrar_placeholder_entry()
            self._previo = self._texto_actual()
        self._actualizar_contador()
        self._actualizar_estado()

    # ------------------------------------------------------------------ build
    def _construir(
        self, cuerpo, tipo, valores, placeholder, icono, ancho, password, alto=80
    ):
        if tipo == "texto_largo":
            self._widget = ctk.CTkTextbox(
                cuerpo,
                height=alto,
                border_width=1,
                border_color=BORDE_NORMAL,
                fg_color=COLORES["blanco"],
                corner_radius=4,
                font=FUENTES["texto"],
                text_color=COLORES["texto"],
                wrap="word",
            )
            self._widget.pack(fill="x")
            self._borde = self._widget
            self._entry = self._widget
            self._borde_ancho_normal = 1
            self._widget.bind("<KeyRelease>", self._al_escribir_texto)
            self._widget.bind("<FocusIn>", self._texto_focus_in)
            self._widget.bind("<FocusOut>", self._texto_focus_out)
            self._widget.bind("<<Paste>>", self._marcar_pegado)
            self._widget.bind("<Return>", self._al_enter)
            try:
                self._widget._textbox.configure(insertbackground=COLORES["texto"])
            except Exception:
                pass
            if self.solo_lectura:
                self._widget.configure(state="disabled")
            if self._con_placeholder:
                self._escribir_texto(self._placeholder, color_aux=True)
            return

        if tipo == "combo":
            self._widget = combo(cuerpo, list(valores or []), ancho=ancho)
            self._widget.pack(fill="x")
            self._borde = self._widget
            self._var = self._widget._variable
            self._var.trace_add("write", self._al_elegir)
            self._widget._command = self._elegir_combo
            tkinter.Frame.configure(self._widget, takefocus=1)
            tkinter.Frame.bind(self._widget, "<Return>", self._abrir_combo)
            tkinter.Frame.bind(self._widget, "<space>", self._abrir_combo)
            return

        self._var = tkinter.StringVar(self)
        self._var.trace_add("write", self._al_escribir)

        if tipo in ("fecha", "icono"):
            kwargs = {"show": "•"} if password else {}
            caja, entry = campo_con_icono(
                cuerpo,
                icono or ("calendar" if tipo == "fecha" else "user"),
                "",
                ancho=ancho,
                textvariable=self._var,
                **kwargs,
            )
            caja.pack(fill="x")
            self._borde = caja
            self._entry = entry
            if tipo == "fecha":
                icono_etiqueta = caja.winfo_children()[0]
                icono_etiqueta.bind("<Button-1>", self._abrir_calendario)
        else:
            kwargs = {"show": "*"} if password else {}
            self._widget = entrada(
                cuerpo, placeholder="", textvariable=self._var, **kwargs
            )
            self._widget.pack(fill="x")
            self._borde = self._widget
            self._entry = self._widget

        self._borde_ancho_normal = int(self._borde.cget("border_width") or 1)
        self._entry.bind("<Return>", self._al_enter)
        self._entry.bind("<FocusIn>", self._entry_focus_in)
        self._entry.bind("<FocusOut>", self._al_salir)
        self._entry.bind("<<Paste>>", self._marcar_pegado)
        if self.solo_lectura:
            try:
                self._entry.configure(state="readonly")
            except Exception:
                pass

    # ---------------------------------------------------- placeholder entry
    def _mostrar_placeholder_entry(self):
        if not self._placeholder or self._entry is None or self._var is None:
            return
        self._ajustando = True
        try:
            self._entry_placeholder_activo = True
            if self._password:
                try:
                    self._entry.configure(show="")
                except Exception:
                    pass
            try:
                self._entry.configure(text_color=TEXTO_PLACEHOLDER)
            except Exception:
                pass
            if self.solo_lectura:
                try:
                    self._entry.configure(state="normal")
                except Exception:
                    pass
            self._var.set(self._placeholder)
            if self.solo_lectura:
                try:
                    self._entry.configure(state="readonly")
                except Exception:
                    pass
        finally:
            self._ajustando = False

    def _ocultar_placeholder_entry(self):
        if not self._entry_placeholder_activo or self._entry is None or self._var is None:
            return
        self._ajustando = True
        try:
            self._entry_placeholder_activo = False
            if self._password:
                try:
                    self._entry.configure(show="*")
                except Exception:
                    pass
            try:
                self._entry.configure(text_color=COLORES["texto"])
            except Exception:
                pass
            if self.solo_lectura:
                try:
                    self._entry.configure(state="normal")
                except Exception:
                    pass
            self._var.set("")
            if self.solo_lectura:
                try:
                    self._entry.configure(state="readonly")
                except Exception:
                    pass
        finally:
            self._ajustando = False

    def _entry_focus_in(self, _evento=None):
        if not self.solo_lectura and self._entry_placeholder_activo:
            self._ocultar_placeholder_entry()
            self._previo = ""

    # ------------------------------------------------------------------ valor
    def _texto_actual(self):
        if self.tipo == "texto_largo":
            if self._widget is None:
                return ""
            texto = self._widget.get("1.0", "end-1c")
            if self._con_placeholder and texto == self._placeholder:
                return ""
            return texto.strip()
        if self._widget is not None and self.tipo == "combo":
            return str(self._widget.get() or "").strip()
        if self._entry_placeholder_activo:
            return ""
        return str(self._var.get() if self._var is not None else "").strip()

    def get(self):
        """Valor listo para guardar: el teléfono va solo con dígitos."""
        texto = self._texto_actual()
        if self.campo == "telefono":
            return val.telefono_digitos(texto)
        return texto

    def mostrar(self):
        """Valor tal como se ve en pantalla (teléfono con espacios)."""
        return self._texto_actual()

    def set(self, valor):
        """Carga un valor sin disparar avisos de tecleo."""
        texto = "" if valor is None else str(valor)
        self._cancelar_temporal()
        self._temporal = False
        self._ajustando = True
        self._tocado = False
        try:
            self._externo = ""
            if self.tipo == "texto_largo":
                if texto:
                    self._escribir_texto(texto)
                elif self._con_placeholder:
                    self._escribir_texto(self._placeholder, color_aux=True)
                else:
                    self._escribir_texto("")
            elif self.tipo == "combo":
                if self._widget is not None:
                    self._widget.set(texto or self._inicial)
            else:
                if self.solo_lectura and self._entry is not None:
                    try:
                        self._entry.configure(state="normal")
                    except Exception:
                        pass
                if self.campo == "telefono":
                    digitos = val.telefono_digitos(texto)
                    valor_final = val.formatear_telefono(digitos) if digitos else ""
                elif self.campo in (
                    "fecha",
                    "fecha_ingreso",
                    "fecha_desde",
                    "fecha_hasta",
                ):
                    valor_final = val.filtrar(self.campo, texto)
                else:
                    valor_final = texto

                if valor_final:
                    self._entry_placeholder_activo = False
                    if self._password and self._entry is not None:
                        try:
                            self._entry.configure(show="*")
                        except Exception:
                            pass
                    if self._entry is not None:
                        try:
                            self._entry.configure(text_color=COLORES["texto"])
                        except Exception:
                            pass
                    self._var.set(valor_final)
                elif self._placeholder:
                    self._entry_placeholder_activo = True
                    if self._password and self._entry is not None:
                        try:
                            self._entry.configure(show="")
                        except Exception:
                            pass
                    if self._entry is not None:
                        try:
                            self._entry.configure(text_color=TEXTO_PLACEHOLDER)
                        except Exception:
                            pass
                    self._var.set(self._placeholder)
                else:
                    self._entry_placeholder_activo = False
                    if self._entry is not None:
                        try:
                            self._entry.configure(text_color=COLORES["texto"])
                        except Exception:
                            pass
                    self._var.set("")

                if self.solo_lectura and self._entry is not None:
                    try:
                        self._entry.configure(state="readonly")
                    except Exception:
                        pass
            self._previo = self._texto_actual()
        finally:
            self._ajustando = False
        self._actualizar_contador()
        self._actualizar_estado()

    def es_vacio(self):
        return val.es_vacio(self.campo, self._texto_actual())

    def valido_para_boton(self):
        """Vacío no desactiva el botón; un valor inválido sí."""
        if self._externo:
            return False
        if self.es_vacio():
            return True
        return val.validar(self.campo, self.get())[0]

    def es_valido(self):
        if self._externo:
            return False
        return val.validar(self.campo, self.get())[0]

    def enfocar(self):
        if self.tipo == "combo":
            if self._widget is not None:
                self._widget.focus_set()
                try:
                    self._widget._abrir()
                except Exception:
                    pass
            return
        if self._entry is not None:
            self._entry.focus_set()
            return

    def normalizar(self):
        """Corrige el valor al salir o antes de guardar."""
        if self.tipo in ("combo", "texto_largo"):
            if self.tipo == "texto_largo":
                texto = self._texto_actual()
                if texto:
                    limpio = val.normalizar(self.campo, texto)
                    if limpio != texto:
                        self._escribir_texto(limpio)
                    self._previo = limpio
                    self._actualizar_contador()
                    self._actualizar_estado()
            return
        texto = self._texto_actual()
        if not texto:
            return
        limpio = val.normalizar(self.campo, texto)
        if limpio != texto:
            self._escribir(limpio)
        self._previo = self._texto_actual()
        self._actualizar_estado()

    # --------------------------------------------------------------- escritura
    def _al_escribir(self, *_evento):
        if self._ajustando or self._var is None or self._entry_placeholder_activo:
            return
        nuevo = self._var.get()
        previo = self._previo
        if (
            self.campo in ("fecha", "fecha_ingreso", "fecha_desde", "fecha_hasta")
            and previo.endswith("/")
            and nuevo == previo[:-1]
        ):
            nuevo = previo[:-2]
        elif (
            self.campo == "telefono"
            and previo.endswith(" ")
            and nuevo == previo[:-1]
        ):
            nuevo = previo[:-2]

        pegado = self._pegando or (len(nuevo) - len(previo) > 1)
        limpio = val.filtrar(self.campo, nuevo)
        if limpio != nuevo:
            self._escribir(limpio)
            mensaje = self._mensaje_filtro(nuevo, limpio, pegado)
            if mensaje:
                self._parpadear(mensaje)
        self._previo = self._texto_actual()
        self._externo = ""
        self._actualizar_estado()

    def _mover_cursor_final(self):
        interno = getattr(self._entry, "_entry", None) or self._entry
        if interno is not None:
            try:
                interno.icursor("end")
            except Exception:
                pass

    def _escribir(self, texto):
        self._ajustando = True
        try:
            self._var.set(texto)
            self._mover_cursor_final()
            self.after_idle(self._mover_cursor_final)
        finally:
            self._ajustando = False

    def _mensaje_filtro(self, original, limpio, pegado):
        if pegado:
            return val.MSG_PEGADO
        campo = self.campo
        maximo = val.REGLAS.get(campo, {}).get("max")
        if campo in ("numero_empleado", "id_checado", "usuario"):
            if any(not c.isdigit() for c in original):
                return val.MSG_SOLO_NUMEROS
            if maximo and len(original) > maximo:
                return val.MSG_MAX_NUMERO
            return val.MSG_NUMERO_INVALIDO
        if campo == "cp":
            if any(not c.isdigit() for c in original):
                return val.MSG_SOLO_NUMEROS
            if maximo and len(original) > maximo:
                return val.MSG_CP
            return ""
        if campo in ("nombre", "nombre1", "nombre2", "apellido1", "apellido2"):
            if any(not (c.isalpha() or c in " ' -") for c in original):
                return val.MSG_SOLO_LETRAS
            if campo == "nombre":
                if any(len(palabra) > val.MAX_NOMBRE for palabra in original.split()):
                    return val.MSG_MAX_NOMBRE
            elif len(original) > val.MAX_NOMBRE:
                return val.MSG_MAX_NOMBRE
            return ""
        if campo in ("calle", "colonia", "area"):
            if any(
                not (c.isalpha() or c.isdigit() or c in " .,#°/-") for c in original
            ):
                return val.MSG_CARACTERES
            if maximo and len(original) > maximo:
                return (
                    val.MSG_MAX_CALLE
                    if campo == "calle"
                    else val.MSG_MAX_COLONIA if campo == "colonia" else val.MSG_MAX_AREA
                )
            return ""
        if campo == "correo":
            if any(not re.match(r"[A-Za-z0-9._%+\-@]", c) for c in original):
                return val.MSG_CARACTERES
            if maximo and len(original) > maximo:
                return val.MSG_MAX_CORREO
            return ""
        if campo == "telefono":
            if any(not (c.isdigit() or c in " ()+-") for c in original):
                return val.MSG_SOLO_NUMEROS
            digitos = "".join(c for c in original if c.isdigit())
            if digitos.startswith("52") and len(digitos) > val.LONGITUD_TELEFONO:
                digitos = digitos[2:]
            if len(digitos) > val.LONGITUD_TELEFONO:
                return val.MSG_TELEFONO
            return ""
        if campo in ("fecha", "fecha_ingreso", "fecha_desde", "fecha_hasta"):
            if any(not (c.isdigit() or c in "/- ") for c in original):
                return val.MSG_SOLO_NUMEROS
            if len([c for c in original if c.isdigit()]) > 8:
                return val.MSG_FECHA
            return ""
        if campo == "hora":
            return val.MSG_HORA
        if campo == "contrasena":
            if str(original or "").startswith(" "):
                return val.MSG_SIN_ESPACIO_INICIO
            if maximo and len(original) > maximo:
                return val.MSG_MAX_CONTRASENA
            return ""
        if campo in ("observacion", "busqueda"):
            if any(
                not re.match(rf"[{val.LETRAS}0-9\s.,;:()¿?¡!/#%+\"'-]", c)
                for c in original
            ):
                return val.MSG_CARACTERES
            if maximo and len(original) > maximo:
                return (
                    val.MSG_MAX_OBSERVACION
                    if campo == "observacion"
                    else val.MSG_MAX_BUSQUEDA
                )
            return ""
        return _MSG_CAMPO.get(campo, val.MSG_CARACTERES)

    def _marcar_pegado(self, _evento=None):
        self._pegando = True
        self.after(80, self._fin_pegado)

    def _fin_pegado(self):
        self._pegando = False

    # ---------------------------------------------------------- texto largo
    def _escribir_texto(self, texto, color_aux=False):
        if self._widget is None or self.tipo != "texto_largo":
            return
        self._ajustando = True
        try:
            self._widget.delete("1.0", "end")
            if texto:
                self._widget.insert("1.0", texto)
            self._widget.configure(
                text_color=TEXTO_PLACEHOLDER if color_aux else COLORES["texto"]
            )
            try:
                self._widget._textbox.mark_set("insert", "end")
            except Exception:
                pass
        finally:
            self._ajustando = False

    def _texto_focus_in(self, _evento=None):
        if self._con_placeholder and self._widget is not None:
            if self._widget.get("1.0", "end-1c") == self._placeholder:
                self._escribir_texto("")
        self._previo = self._widget.get("1.0", "end-1c") if self._widget else ""

    def _texto_focus_out(self, _evento=None):
        self._al_salir(_evento)
        if self._con_placeholder and not self._texto_actual():
            self._escribir_texto(self._placeholder, color_aux=True)
        self._actualizar_contador()

    def _al_escribir_texto(self, _evento=None):
        if self._ajustando or self.tipo != "texto_largo" or self._widget is None:
            return
        nuevo = self._widget.get("1.0", "end-1c")
        pegado = self._pegando or (len(nuevo) - len(self._previo) > 1)
        limpio = val.filtrar(self.campo, nuevo)
        if limpio != nuevo:
            self._escribir_texto(limpio)
            mensaje = self._mensaje_filtro(nuevo, limpio, pegado)
            if mensaje:
                self._parpadear(mensaje)
            nuevo = limpio
        self._previo = nuevo
        self._externo = ""
        self._actualizar_contador()
        self._actualizar_estado()

    def _actualizar_contador(self):
        if self._contador_lbl is None:
            return
        maximo = val.REGLAS.get(self.campo, {}).get("max", "")
        self._contador_lbl.configure(text=f"{len(self._texto_actual())}/{maximo}")

    # ------------------------------------------------------------------ salida
    def _al_salir(self, _evento=None):
        if self._ajustando or self.tipo == "combo":
            return
        if self._entry_placeholder_activo:
            return
        self._tocado = True
        texto = self._texto_actual()
        if texto:
            limpio = val.normalizar(self.campo, texto)
            if limpio != texto:
                self._escribir(limpio)
                self._previo = self._texto_actual()
        elif self._placeholder:
            self._mostrar_placeholder_entry()
        self._actualizar_estado()
        if self.formulario is not None and hasattr(self.formulario, "campo_salio"):
            self.formulario.campo_salio(self)

    def _al_elegir(self, *_evento):
        if self._ajustando:
            return
        self._externo = ""
        self._previo = self._texto_actual()
        self._actualizar_estado()

    def _al_enter(self, _evento=None):
        if self._al_enter_cb is not None:
            self._al_enter_cb()
        elif self.formulario is not None and hasattr(self.formulario, "enter_en"):
            self.formulario.enter_en(self)
        return "break"

    def _abrir_combo(self, _evento=None):
        if self._widget is not None:
            try:
                self._widget._abrir()
            except Exception:
                pass
        return "break"

    def _elegir_combo(self, _valor=None):
        """Tras elegir con el menú, pasa al siguiente campo."""
        if self.formulario is not None and hasattr(self.formulario, "enter_en"):
            self.formulario.enter_en(self)

    # ------------------------------------------------------------------ errores
    def _actualizar_estado(self):
        if not self.winfo_exists():
            return
        if not self._temporal:
            if self.es_vacio():
                self._pintar_normal()
            elif self._externo:
                self._pintar_error(self._externo)
            elif self._tocado:
                ok, mensaje = val.validar(self.campo, self.get())
                if ok:
                    self._pintar_normal()
                else:
                    self._pintar_error(mensaje)
            else:
                self._pintar_normal()
        self._notificar()

    def marcar_si_invalido(self):
        """Marca el campo al intentar guardar; devuelve True si es válido."""
        self._cancelar_temporal()
        self._temporal = False
        self._tocado = True
        if self._externo:
            self._pintar_error(self._externo)
            return False
        ok, mensaje = val.validar(self.campo, self.get())
        if ok:
            self._pintar_normal()
            return True
        self._pintar_error(mensaje)
        return False

    def marcar_error_externo(self, mensaje):
        """Error de la base de datos (duplicado, no existe...)."""
        self._cancelar_temporal()
        self._temporal = False
        self._externo = str(mensaje or "")
        if self._externo:
            self._pintar_error(self._externo)
        else:
            self._actualizar_estado()
        self._notificar()

    def limpiar_error(self):
        self._cancelar_temporal()
        self._temporal = False
        self._externo = ""
        self._actualizar_estado()

    def _parpadear(self, mensaje):
        self._cancelar_temporal()
        self._temporal = True
        self._pintar_error(mensaje)
        self._after = self.after(1500, self._fin_temporal)

    def _fin_temporal(self):
        self._after = None
        self._temporal = False
        if self.winfo_exists():
            self._actualizar_estado()

    def _cancelar_temporal(self):
        if self._after is not None:
            try:
                self.after_cancel(self._after)
            except Exception:
                pass
            self._after = None

    def _pintar_error(self, mensaje):
        try:
            self._borde.configure(border_color=ROJO, border_width=ANCHO_BORDE_ERROR)
            self.msg.configure(text=str(mensaje or ""))
        except Exception:
            pass

    def _pintar_normal(self):
        try:
            self._borde.configure(
                border_color=BORDE_NORMAL, border_width=self._borde_ancho_normal
            )
            self.msg.configure(text="")
        except Exception:
            pass

    def _notificar(self):
        if self.formulario is not None and hasattr(self.formulario, "campo_cambiado"):
            self.formulario.campo_cambiado(self)

    # --------------------------------------------------------------- calendario
    def _abrir_calendario(self, _evento=None):
        if self._entry is None:
            return
        if self._entry_placeholder_activo:
            self._ocultar_placeholder_entry()
        abierto = getattr(self, "_calendario", None)
        if abierto is not None and abierto.winfo_exists():
            abierto.lift()
            abierto.focus_set()
            return
        self._calendario = Calendario(
            self.winfo_toplevel(),
            self._entry,
            formato="%Y/%m/%d",
            al_cambiar=self._al_elegir_fecha,
        )

    def _al_elegir_fecha(self):
        self._entry_placeholder_activo = False
        if self._entry is not None:
            try:
                self._entry.configure(text_color=COLORES["texto"])
            except Exception:
                pass
        self._previo = self._texto_actual()
        self._externo = ""
        self._actualizar_estado()

    def destroy(self):
        self._cancelar_temporal()
        super().destroy()