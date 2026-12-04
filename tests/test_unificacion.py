"""Pruebas de regresión de la app unificada CADI (Checador + administración).

Se ejecutan con la biblioteca estándar:

    python -m unittest discover -s tests -v

Las pruebas de base de datos usan la conexión real del proyecto, pero solo
crean registros sintéticos en fechas antiguas y los borran al terminar.
"""

import os
import sys
import time
import unittest
from datetime import datetime
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

import customtkinter as ctk  # noqa: E402

from app import App, RUTAS_ADMIN  # noqa: E402
from conexionBD import ErrorBD, conexion  # noqa: E402
from controllers.auth_controller import AuthController  # noqa: E402
from controllers.checado_controller import ChecadoController  # noqa: E402
from controllers.checador_controller import (  # noqa: E402
    MSG_DUPLICADO_ENTRADA,
    MSG_DUPLICADO_SALIDA,
    MSG_SIN_CONEXION,
    MSG_SIN_ENTRADA,
    ChecadorController,
)
from models.checado_model import ChecadoModel  # noqa: E402
from views import ayuda  # noqa: E402
from views.checador_gracias_view import ChecadorGraciasView  # noqa: E402
from views.components import boton_ayuda  # noqa: E402

FECHA_PRUEBA = "2001-01-02"


def bd_disponible():
    try:
        with conexion() as conn:
            cur = conn.cursor()
            try:
                cur.execute("SELECT 1")
                cur.fetchone()
            finally:
                cur.close()
        return True
    except Exception:
        return False


def limpiar_checados_prueba(numero=1, fecha=FECHA_PRUEBA):
    with conexion() as conn:
        cur = conn.cursor()
        try:
            cur.execute(
                "DELETE FROM checados WHERE numero_empleado = %s AND fecha = %s",
                (numero, fecha),
            )
        finally:
            cur.close()


def textos(widget):
    salida = []
    try:
        texto = widget.cget("text")
        if texto:
            salida.append(str(texto))
    except Exception:
        pass
    for hijo in widget.winfo_children():
        salida.extend(textos(hijo))
    return salida


def botones(widget, etiqueta=None):
    encontrados = []
    for hijo in widget.winfo_children():
        if isinstance(hijo, ctk.CTkButton):
            try:
                texto = str(hijo.cget("text") or "")
            except Exception:
                texto = ""
            if etiqueta is None or texto == etiqueta:
                encontrados.append(hijo)
        encontrados.extend(botones(hijo, etiqueta))
    return encontrados


class FakeCamara:
    """Reemplaza la cámara real: no abre hardware y registra si se apagó."""

    instancias = []

    def __init__(self):
        self.iniciada = False
        self.detenida = False
        FakeCamara.instancias.append(self)

    def iniciar(self):
        self.iniciada = True

    def detener(self):
        self.detenida = True

    def estado(self):
        return {
            "frame": None,
            "status": "Cámara de prueba",
            "progress": 0,
            "done": False,
            "motivo": None,
            "numero": None,
            "error": None,
        }


class FakeEmpleados:
    def __init__(self, personas):
        self.personas = personas

    def obtener(self, numero):
        return self.personas.get(int(numero))


class FakeChecados:
    def __init__(self):
        self.registros = []
        self.siguiente = 1

    def existe_tipo_en_fecha(self, numero, fecha, tipo):
        return any(
            r["numero_empleado"] == numero
            and r["fecha"] == fecha
            and r["tipo"] == tipo
            for r in self.registros
        )

    def registrar_tipo(self, numero, fecha, hora, tipo, observacion=None):
        nuevo = self.siguiente
        self.siguiente += 1
        self.registros.append(
            {
                "id": nuevo,
                "numero_empleado": numero,
                "fecha": fecha,
                "hora": hora,
                "tipo": tipo,
            }
        )
        return nuevo


class TestChecadorController(unittest.TestCase):
    def setUp(self):
        self.empleados = FakeEmpleados(
            {
                1: {
                    "numero_empleado": 1,
                    "nombre1": "Ruth",
                    "apellido1": "Rosales",
                    "estatus": "Activo",
                },
                2: {
                    "numero_empleado": 2,
                    "nombre": "Inactivo",
                    "activo": False,
                },
            }
        )
        self.checados = FakeChecados()
        self.control = ChecadorController(self.empleados, self.checados)

    def test_entrada_salida_y_duplicados(self):
        entrada = datetime(2026, 2, 10, 8, 5)
        salida = datetime(2026, 2, 10, 17, 0)

        estado, datos = self.control.registrar("entrada", 1, entrada)
        self.assertEqual(estado, "ok")
        self.assertEqual(datos["tipo"], "entrada")
        self.assertEqual(datos["nombre"], "Ruth Rosales")
        self.assertEqual(datos["hora_texto"], "08:05 a. m.")

        estado, mensaje = self.control.registrar("entrada", 1, entrada)
        self.assertEqual((estado, mensaje), ("duplicado", MSG_DUPLICADO_ENTRADA))

        estado, datos = self.control.registrar("salida", 1, salida)
        self.assertEqual(estado, "ok")
        self.assertEqual(datos["tipo"], "salida")

        estado, mensaje = self.control.registrar("salida", 1, salida)
        self.assertEqual((estado, mensaje), ("duplicado", MSG_DUPLICADO_SALIDA))

    def test_no_hay_salida_sin_entrada_del_dia(self):
        estado, mensaje = self.control.registrar(
            "salida", 1, datetime(2026, 2, 11, 17, 0)
        )
        self.assertEqual((estado, mensaje), ("sin_entrada", MSG_SIN_ENTRADA))

    def test_empleado_inexistente_o_inactivo(self):
        estado, _ = self.control.registrar(
            "entrada", 99, datetime(2026, 2, 10, 8, 0)
        )
        self.assertEqual(estado, "no_existe")

        estado, _ = self.control.registrar(
            "entrada", 2, datetime(2026, 2, 10, 8, 0)
        )
        self.assertEqual(estado, "inactivo")

    def test_error_de_conexion_se_traduce(self):
        self.empleados.obtener = mock.Mock(
            side_effect=ErrorBD(
                "No se pudo conectar a la base de datos.", "connection refused"
            )
        )
        estado, mensaje = self.control.registrar(
            "entrada", 1, datetime(2026, 2, 10, 8, 0)
        )
        self.assertEqual((estado, mensaje), ("sin_conexion", MSG_SIN_CONEXION))


class TestAyuda(unittest.TestCase):
    def test_textos_centralizados(self):
        self.assertEqual(ayuda.TITULO, "¿Qué puedo hacer aquí?")
        self.assertEqual(ayuda.BOTON, "Entendido")
        for clave in boton_ayuda.CLAVES_PANTALLA.values():
            self.assertIn(clave, ayuda.TEXTOS)
            self.assertTrue(str(ayuda.TEXTOS[clave]).strip())


class TestInterfazUnificada(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Una sola raíz de Tk para toda la clase: CustomTkinter cachea imágenes
        # asociadas al intérprete y no sobreviven a destruir/crear ventanas.
        cls._patch_max = mock.patch.object(App, "_maximizar", lambda self: None)
        cls._patch_max.start()
        cls._patch_cam = mock.patch(
            "views.checador_camara_view.CamaraLBPH", FakeCamara
        )
        cls._patch_cam.start()
        cls.app = App()
        cls.app.withdraw()
        cls.app.update_idletasks()
        cls.app.update()

    @classmethod
    def tearDownClass(cls):
        try:
            cls.app.cerrar_aplicacion()
        finally:
            cls._patch_cam.stop()
            cls._patch_max.stop()

    def setUp(self):
        FakeCamara.instancias.clear()
        # show_checador pide confirmación si hay sesión activa (prueba anterior),
        # así que se cierra la sesión antes de volver al Checador.
        self.app.auth.cerrar_sesion()
        self.app.show_checador()
        self.app.update_idletasks()
        self.app.update()

    def _requiere_bd(self):
        if not bd_disponible():
            self.skipTest("MySQL no está disponible para esta prueba.")

    def test_inicio_en_checador_y_camara_apagada(self):
        self.assertEqual(self.app.pantalla_actual, "checador")
        self.assertIsInstance(self.app._vista_actual, ctk.CTkFrame)
        self.assertEqual(FakeCamara.instancias, [])
        self.assertTrue(botones(self.app._vista_actual, "?"))
        self.assertTrue(botones(self.app._vista_actual, "Administrador"))

    def test_login_volver_al_checador(self):
        self.app.show_login()
        self.app.update_idletasks()
        self.app.update()
        self.assertEqual(self.app.pantalla_actual, "login")
        volver = [
            b
            for b in botones(self.app._vista_actual)
            if getattr(b, "cget", lambda *_a, **_k: "")("command") == self.app.show_checador
        ]
        self.assertEqual(len(volver), 1)
        volver[0].invoke()
        self.app.update_idletasks()
        self.app.update()
        self.assertEqual(self.app.pantalla_actual, "checador")
        self.assertIsNone(self.app.auth.usuario_actual)

    def test_login_correcto_e_incorrecto(self):
        self._requiere_bd()
        self.app.show_login()
        self.app.update_idletasks()
        self.app.update()
        vista = self.app._vista_actual
        vista.campos["usuario"].set("1")
        vista.campos["contrasena"].set("incorrecta")
        vista.do_login()
        self.app.update_idletasks()
        self.app.update()
        self.assertEqual(self.app.pantalla_actual, "login")
        self.assertIn(
            "Credenciales incorrectas", vista.login_msg.cget("text")
        )

        vista.campos["contrasena"].set("admin")
        vista.do_login()
        self.app.update_idletasks()
        self.app.update()
        self.assertEqual(self.app.pantalla_actual, "menu")
        self.assertIsNotNone(self.app.auth.usuario_actual)

    def test_rutas_admin_bloqueadas_sin_sesion(self):
        for clave in sorted(RUTAS_ADMIN):
            self.app.show_page(clave)
            self.app.update_idletasks()
            self.app.update()
            self.assertEqual(self.app.pantalla_actual, "checador")
            self.assertIsNone(self.app.auth.usuario_actual)

    def test_logout_cierra_sesion_y_vuelve_al_checador(self):
        self.app.auth.usuario_actual = object()
        self.app.show_page("menu")
        self.app.update_idletasks()
        self.app.update()
        self.assertEqual(self.app.pantalla_actual, "menu")

        # Logout ahora pide confirmación; se acepta en la prueba.
        with mock.patch(
            "views.components.dialogos.confirmar_salir", return_value=True
        ):
            self.app.logout()
        self.app.update_idletasks()
        self.app.update()
        self.assertEqual(self.app.pantalla_actual, "checador")
        self.assertIsNone(self.app.auth.usuario_actual)

    def test_menu_sin_chips_consultar_y_rutas_de_las_tarjetas(self):
        self._requiere_bd()
        self.app.auth.usuario_actual = object()
        self.app.show_page("menu")
        self.app.update_idletasks()
        self.app.update()
        vista = self.app._vista_actual
        self.assertNotIn("Consultar", textos(vista))

        personal = botones(vista, "Entrar a Personal")
        self.assertEqual(len(personal), 1)
        personal[0].invoke()
        self.app.update_idletasks()
        self.app.update()
        self.assertEqual(self.app.pantalla_actual, "p_con")

        self.app.show_page("menu")
        self.app.update_idletasks()
        self.app.update()
        checados = botones(self.app._vista_actual, "Entrar a Checados")
        self.assertEqual(len(checados), 1)
        checados[0].invoke()
        self.app.update_idletasks()
        self.app.update()
        self.assertEqual(self.app.pantalla_actual, "c_hist")

    def test_todas_las_pantallas_tienen_boton_de_ayuda(self):
        self._requiere_bd()
        self.app.auth.usuario_actual = object()

        pantallas = [
            "menu",
            "ayuda",
            "p_reg",
            "p_act",
            "p_con",
            "c_reg",
            "c_act",
            "c_hist",
            "c_del",
        ]
        for clave in pantallas:
            self.app.show_page(clave)
            self.app.update_idletasks()
            self.app.update()
            self.assertEqual(self.app.pantalla_actual, clave)
            self.assertTrue(
                botones(self.app._vista_actual, "?"),
                f"Falta el botón de ayuda en {clave}",
            )

        self.app.show_login()
        self.app.update_idletasks()
        self.app.update()
        self.assertTrue(botones(self.app._vista_actual, "?"))

    def test_f1_abre_la_ayuda_de_la_pantalla_actual(self):
        self.app.show_login()
        self.app.update_idletasks()
        self.app.update()
        with mock.patch.object(boton_ayuda, "abrir") as abrir:
            self.app._abrir_ayuda()
            abrir.assert_called_once_with(self.app, "login")

    def test_gracias_no_tiene_ayuda_y_dura_tres_segundos(self):
        datos = {
            "nombre": "Ruth Rosales",
            "hora_texto": "08:00 a. m.",
            "tipo": "entrada",
        }
        vista = ChecadorGraciasView(self.app.raiz, datos, on_fin=lambda: None)
        self.app._poner(vista, "gracias")
        self.app.update_idletasks()
        self.app.update()
        self.assertFalse(botones(vista, "?"))
        self.assertIsNotNone(vista._after_id)
        with mock.patch.object(boton_ayuda, "abrir") as abrir:
            self.app._abrir_ayuda()
            abrir.assert_not_called()

    def test_camara_se_detiene_al_salir_de_su_pantalla(self):
        self.app.show_checador_camara("entrada")
        self.app.update_idletasks()
        self.app.update()
        limite = time.time() + 0.25
        while time.time() < limite:
            self.app.update()
            time.sleep(0.02)
        self.assertEqual(len(FakeCamara.instancias), 1)
        self.assertTrue(FakeCamara.instancias[0].iniciada)

        self.app.show_checador()
        self.app.update_idletasks()
        self.app.update()
        self.assertTrue(FakeCamara.instancias[0].detenida)

    def test_dialogo_de_ayuda_titulo_boton_y_escape(self):
        self.app.show_login()
        self.app.update_idletasks()
        self.app.update()
        visto = {}

        def cerrar():
            modales = []
            textos_ventana = []
            for hijo in self.app.winfo_children():
                if isinstance(hijo, ctk.CTkToplevel):
                    textos_ventana.extend(textos(hijo))
                    if hasattr(hijo, "resultado"):
                        modales.append(hijo)
            if modales:
                visto["textos"] = textos_ventana
                modales[-1].event_generate("<Escape>")
                return
            self.app.after(80, cerrar)

        # Se espera a que el modal termine de tomar el foco y pueda recibir Esc.
        self.app.after(350, cerrar)
        boton_ayuda.abrir(self.app, "login")
        self.assertIn(ayuda.TITULO, visto.get("textos", []))
        self.assertIn(ayuda.BOTON, visto.get("textos", []))


class TestPersistenciaYCRUD(unittest.TestCase):
    def setUp(self):
        if not bd_disponible():
            self.skipTest("MySQL no está disponible para esta prueba.")
        limpiar_checados_prueba()

    def tearDown(self):
        if bd_disponible():
            limpiar_checados_prueba()

    def test_persistencia_tras_reinicio(self):
        control = ChecadorController()
        estado, datos = control.registrar(
            "entrada", 1, datetime(2001, 1, 2, 8, 5)
        )
        self.assertEqual(estado, "ok")

        # Un modelo nuevo simula el reinicio de la aplicación.
        modelo_nuevo = ChecadoModel()
        self.assertTrue(
            modelo_nuevo.existe_tipo_en_fecha(1, FECHA_PRUEBA, "entrada")
        )
        filas = modelo_nuevo.historial(
            desde=FECHA_PRUEBA,
            hasta=FECHA_PRUEBA,
            numero=1,
            include_deleted=True,
        )
        self.assertEqual(len(filas), 1)
        self.assertEqual(filas[0]["id"], datos["id"])
        self.assertEqual(filas[0]["tipo"], "Entrada")

    def test_crud_y_validaciones(self):
        control = ChecadoController()

        self.assertFalse(
            control.validar_registro(
                {
                    "numero_empleado": "",
                    "fecha": "",
                    "hora": "",
                    "tipo": "",
                }
            )
        )
        self.assertFalse(
            control.validar_registro(
                {
                    "numero_empleado": 1,
                    "fecha": FECHA_PRUEBA,
                    "hora": "25:99",
                    "tipo": "entrada",
                }
            )
        )

        data = {
            "numero_empleado": 1,
            "fecha": "2001/01/02",
            "hora": "09:00",
            "tipo": "Entrada",
            "observacion": "Prueba unificacion",
        }
        ok, mensaje, errores = control.guardar_formulario(data)
        self.assertTrue(ok, (mensaje, errores))

        filas = control.historial(
            desde=FECHA_PRUEBA,
            hasta=FECHA_PRUEBA,
            numero=1,
            include_deleted=True,
        )
        self.assertEqual(len(filas), 1)
        cid = filas[0]["id"]

        ok, mensaje, errores = control.guardar_formulario(data)
        self.assertFalse(ok)
        self.assertIn("hora", errores)

        data_editada = dict(data, hora="10:15", observacion="Prueba editada")
        ok, mensaje, errores = control.guardar_formulario(
            data_editada, editar=True, cid=cid
        )
        self.assertTrue(ok, (mensaje, errores))
        actual = control.obtener(cid)
        self.assertTrue(str(actual["hora"]).startswith("10:15"))

        self.assertEqual(control.eliminar(cid), 1)
        self.assertEqual(control.obtener(cid)["estado"], "eliminado")


class TestLoginController(unittest.TestCase):
    def test_credenciales_correctas_e_incorrectas(self):
        if not bd_disponible():
            self.skipTest("MySQL no está disponible para esta prueba.")
        auth = AuthController()
        self.assertIsNotNone(auth.verificar("1", "admin"))
        auth.cerrar_sesion()
        self.assertIsNone(auth.usuario_actual)
        self.assertIsNone(auth.verificar("1", "incorrecta"))
        self.assertIsNone(auth.verificar("", ""))


if __name__ == "__main__":
    unittest.main(verbosity=2)
