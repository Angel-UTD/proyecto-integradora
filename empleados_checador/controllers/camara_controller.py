"""Reconocimiento facial de Empleados Checador.

Reutiliza el MISMO método que el Sistema CADI actual:

* Detector Haar ``haarcascade_frontalface_default.xml``.
* Reconocedor LBPH ``cv2.face.LBPHFaceRecognizer_create()``.
* Mismos archivos entrenados: ``lbph_model.yml``, ``id_map.json`` y
  ``labels.json`` (carpeta ``FACES_DIR`` del ``.env``).

Este módulo SOLO LEE esos archivos: no entrena, no captura y no los modifica.
El sistema actual sigue siendo el único dueño de los datos faciales.

La captura corre en un hilo aparte y publica el último cuadro y el estado; la
vista de Tk lo consulta periódicamente. Así la ventana no se congela y la
cámara se puede apagar en cualquier momento.
"""

import json
import os
import threading
import time

from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(BASE_DIR, ".env"))

# Mismos valores que el sistema actual.
UMBRAL = 95.0          # confianza máxima para aceptar una identidad
ESTABLES = 5           # lecturas seguidas con la misma identidad
SEG_SIN_ROSTRO = 15.0  # regresa si no se detecta rostro
MAX_FALLOS = 3         # intentos fallidos con rostro presente
SEG_POR_FALLO = 2.0    # tiempo para contar un intento fallido
SEG_TOTAL_MAX = 60.0   # tope de seguridad de la pantalla


def faces_dir():
    """Carpeta de datos faciales (por defecto, la del sistema actual)."""
    valor = os.getenv("FACES_DIR") or os.path.join(
        "..", "code_integradora", "views", "assets", "faces"
    )
    if not os.path.isabs(valor):
        valor = os.path.join(BASE_DIR, valor)
    return os.path.abspath(valor)


def _ruta(*partes):
    return os.path.join(BASE_DIR, *partes)


def _cargar_cascade(cv2):
    rutas = []
    try:
        rutas.append(
            os.path.join(cv2.data.haarcascades, "haarcascade_frontalface_default.xml")
        )
    except Exception:
        pass
    rutas.append(
        _ruta("..", "code_integradora", "views", "assets", "haarcascade_frontalface_default.xml")
    )
    for ruta in rutas:
        try:
            if ruta and os.path.exists(ruta):
                cascade = cv2.CascadeClassifier(ruta)
                if not cascade.empty():
                    return cascade
        except Exception:
            pass
    try:
        cascade = cv2.CascadeClassifier("haarcascade_frontalface_default.xml")
        if not cascade.empty():
            return cascade
    except Exception:
        pass
    return None


def _abrir_camara(cv2):
    """Abre la primera cámara disponible (DSHOW/MSMF/automático)."""
    dshow = getattr(cv2, "CAP_DSHOW", None)
    msmf = getattr(cv2, "CAP_MSMF", None)
    intentos = []
    for indice in (0, 1, 2):
        if dshow is not None:
            intentos.append((indice, dshow))
        if msmf is not None:
            intentos.append((indice, msmf))
        intentos.append((indice, None))
    for indice, backend in intentos:
        cap = None
        try:
            cap = (
                cv2.VideoCapture(indice, backend)
                if backend is not None
                else cv2.VideoCapture(indice)
            )
            if cap is not None and cap.isOpened():
                try:
                    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                except Exception:
                    pass
                for _ in range(3):
                    try:
                        cap.read()
                    except Exception:
                        pass
                return cap
            if cap is not None:
                cap.release()
        except Exception:
            try:
                if cap is not None:
                    cap.release()
            except Exception:
                pass
    return None


class CamaraLBPH:
    """Cámara + reconocimiento en un hilo, con estado consultable."""

    def __init__(self, carpeta=None):
        self.carpeta = carpeta or faces_dir()
        self.modelo_path = os.path.join(self.carpeta, "lbph_model.yml")
        self.id_map_path = os.path.join(self.carpeta, "id_map.json")
        self.labels_path = os.path.join(self.carpeta, "labels.json")
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._cap = None
        self._thread = None
        self._recognizer = None
        self._cascade = None
        self._rev = {}
        self._labels = {}
        self._state = {
            "frame": None,
            "status": "Preparando cámara...",
            "progress": 0,
            "done": False,
            "motivo": None,   # reconocido / cancelado / sin_rostro / fallos / error
            "numero": None,
            "error": None,
        }

    # ------------------------------------------------------------------ estado
    def estado(self):
        with self._lock:
            return dict(self._state)

    def _set(self, **cambios):
        with self._lock:
            self._state.update(cambios)

    # ------------------------------------------------------------- ciclo de vida
    def iniciar(self):
        """Carga el modelo e inicia el hilo de captura."""
        try:
            import cv2
            import numpy as np
        except Exception as exc:
            self._set(done=True, motivo="error", error=f"OpenCV no disponible: {exc}")
            return

        try:
            self._recognizer = cv2.face.LBPHFaceRecognizer_create()
            self._recognizer.read(self.modelo_path)
            with open(self.id_map_path, "r", encoding="utf-8") as archivo:
                self._rev = json.load(archivo).get("rev", {})
            with open(self.labels_path, "r", encoding="utf-8") as archivo:
                self._labels = json.load(archivo)
        except Exception as exc:
            self._set(
                done=True,
                motivo="error",
                error=f"No se pudo cargar el modelo facial: {exc}",
            )
            return

        self._cascade = _cargar_cascade(cv2)
        if self._cascade is None:
            self._set(
                done=True,
                motivo="error",
                error="No se pudo cargar el detector de rostros.",
            )
            return

        self._cap = _abrir_camara(cv2)
        if self._cap is None:
            self._set(
                done=True,
                motivo="error",
                error="No se pudo abrir la cámara. Revisa permisos o cierra otras apps.",
            )
            return

        self._thread = threading.Thread(
            target=self._bucle, args=(cv2, np), daemon=True
        )
        self._thread.start()

    def detener(self):
        """Apaga la cámara siempre (aunque la pantalla se cierre de golpe)."""
        self._stop.set()
        if self._thread is not None and self._thread.is_alive():
            self._thread.join(timeout=2.0)
        self._thread = None
        self._liberar()

    def _liberar(self):
        if self._cap is not None:
            try:
                self._cap.release()
            except Exception:
                pass
            self._cap = None

    # ------------------------------------------------------------ hilo de captura
    def _bucle(self, cv2, np):
        cap = self._cap
        inicio = time.time()
        ultimo_rostro = inicio
        estable_key = None
        estable_count = 0
        fallos = 0
        rechazo_inicio = None
        ultimo_estado = "Buscando rostro..."
        try:
            while not self._stop.is_set():
                ahora = time.time()
                if ahora - inicio > SEG_TOTAL_MAX or ahora - ultimo_rostro > SEG_SIN_ROSTRO:
                    self._set(done=True, motivo="sin_rostro")
                    break

                leido, frame = cap.read()
                if not leido or frame is None:
                    time.sleep(0.05)
                    continue

                frame = cv2.flip(frame, 1)
                display = frame.copy()
                gris = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                try:
                    gris = cv2.equalizeHist(gris)
                except Exception:
                    pass

                rostros = self._cascade.detectMultiScale(
                    gris, 1.1, 4, minSize=(80, 80)
                )

                clave = None
                progreso = 0
                if len(rostros) == 0:
                    estable_key, estable_count = None, 0
                    rechazo_inicio = None
                    ultimo_estado = "No se detecta rostro. Acércate y mira a la cámara."
                else:
                    ultimo_rostro = ahora
                    x, y, ancho, alto = max(
                        rostros, key=lambda f: f[2] * f[3]
                    )
                    cara = cv2.resize(gris[y : y + alto, x : x + ancho], (200, 200))
                    try:
                        indice, confianza = self._recognizer.predict(cara)
                    except Exception:
                        indice, confianza = -1, 999.0

                    # Solo hay candidato si la confianza es suficiente Y el
                    # índice del modelo tiene un empleado asignado en id_map.
                    if confianza < UMBRAL:
                        clave = self._rev.get(str(indice))
                        if clave is None:
                            clave = self._rev.get(indice)

                    if clave is not None:
                        rechazo_inicio = None
                        if estable_key == clave:
                            estable_count += 1
                        else:
                            estable_key, estable_count = clave, 1
                        nombre = (
                            self._labels.get(str(clave), {}) or {}
                        ).get("name", str(clave))
                        progreso = min(estable_count, ESTABLES)
                        ultimo_estado = (
                            "Verificando identidad... no te muevas "
                            f"({progreso}/{ESTABLES})"
                        )
                        cv2.rectangle(
                            display, (x, y), (x + ancho, y + alto), (0, 160, 60), 3
                        )
                        cv2.putText(
                            display,
                            f"{nombre} ({progreso}/{ESTABLES})",
                            (x, max(24, y - 10)),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.7,
                            (0, 160, 60),
                            2,
                            cv2.LINE_AA,
                        )
                    else:
                        # Hay rostro pero no coincide con nadie (o el índice no
                        # tiene empleado): cuenta como intento fallido.
                        estable_key, estable_count = None, 0
                        if rechazo_inicio is None:
                            rechazo_inicio = ahora
                        elif ahora - rechazo_inicio >= SEG_POR_FALLO:
                            fallos += 1
                            rechazo_inicio = ahora
                        ultimo_estado = "No te reconocimos, intenta de nuevo."
                        cv2.rectangle(
                            display, (x, y), (x + ancho, y + alto), (0, 165, 255), 3
                        )
                        cv2.putText(
                            display,
                            "No reconocido",
                            (x, max(24, y - 10)),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.7,
                            (0, 165, 255),
                            2,
                            cv2.LINE_AA,
                        )

                # Publica siempre el cuadro (aunque no haya rostro) y el estado,
                # para que la vista en vivo nunca se quede en negro.
                self._set(frame=display, status=ultimo_estado, progress=progreso)

                if clave is not None and estable_count >= ESTABLES:
                    nombre = (
                        self._labels.get(str(clave), {}) or {}
                    ).get("name", str(clave))
                    self._set(
                        frame=display,
                        status=f"¡Bienvenido/a, {nombre}!",
                        progress=ESTABLES,
                        done=True,
                        motivo="reconocido",
                        numero=str(clave),
                    )
                    break

                if fallos >= MAX_FALLOS:
                    self._set(
                        frame=display,
                        status="No te reconocimos, intenta de nuevo.",
                        done=True,
                        motivo="fallos",
                    )
                    break

                time.sleep(0.01)
        except Exception as exc:
            self._set(done=True, motivo="error", error=str(exc))
        finally:
            self._liberar()
