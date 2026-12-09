"""Utilidades de cámara/rostro (OpenCV). Falla de forma elegante si no hay deps/cámara."""

import json
import os
import threading
import time
from datetime import datetime

from dotenv import load_dotenv

# La raíz del proyecto se calcula desde este archivo, así funciona sin importar
# desde qué carpeta se ejecute la aplicación.
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(ROOT_DIR, ".env"))


def faces_dir():
    """Carpeta de datos faciales (``assets/faces`` por defecto).

    Se conserva ``FACES_DIR`` del ``.env`` por compatibilidad: puede ser una
    ruta relativa a la raíz del proyecto o una ruta absoluta.
    """
    valor = (os.getenv("FACES_DIR") or "").strip()
    if not valor:
        return os.path.join(ROOT_DIR, "assets", "faces")
    if not os.path.isabs(valor):
        valor = os.path.join(ROOT_DIR, valor)
    return os.path.abspath(valor)


DATA_DIR = faces_dir()
MODEL_PATH = os.path.join(DATA_DIR, "lbph_model.yml")
LABELS_PATH = os.path.join(DATA_DIR, "labels.json")
ID_MAP_PATH = os.path.join(DATA_DIR, "id_map.json")

# Mismos valores que ya usa el reconocimiento del sistema actual.
UMBRAL = 60.0          # confianza máxima para aceptar una identidad
ESTABLES = 7           # lecturas seguidas con la misma identidad
SEG_SIN_ROSTRO = 15.0  # regresa si no se detecta rostro
MAX_FALLOS = 3         # intentos fallidos con rostro presente
SEG_POR_FALLO = 2.0    # tiempo para contar un intento fallido
SEG_TOTAL_MAX = 60.0   # tope de seguridad de la pantalla


def _ensure():
    os.makedirs(DATA_DIR, exist_ok=True)


def _msg_camara_humano(
    exc=None,
    por_defecto="No se pudo usar la cámara en este momento. Intenta de nuevo.",
):
    """Traduce fallos técnicos de cámara u OpenCV a lenguaje claro."""
    texto = str(exc or "").lower()
    if any(k in texto for k in ("cv2", "numpy", "no module", "contrib", "face")):
        return (
            "El reconocimiento por cámara no está disponible en este equipo. "
            "Revisa con soporte técnico que el módulo de cámara esté instalado."
        )
    if any(
        k in texto for k in ("camera", "cámara", "camara", "videocapture", "cap")
    ):
        return (
            "No se pudo encender la cámara. Revisa que esté conectada, "
            "que tenga permiso y que ninguna otra aplicación la esté usando."
        )
    return por_defecto


def _load_labels():
    if os.path.exists(LABELS_PATH):
        with open(LABELS_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def _save_labels(labels):
    _ensure()
    with open(LABELS_PATH, "w", encoding="utf-8") as f:
        json.dump(labels, f, ensure_ascii=False, indent=2)


def _load_face_cascade(cv2):
    paths = []
    try:
        paths.append(
            os.path.join(cv2.data.haarcascades, "haarcascade_frontalface_default.xml")
        )
    except Exception:
        pass
    paths.append(
        os.path.join(ROOT_DIR, "assets", "haarcascade_frontalface_default.xml")
    )
    for p in paths:
        try:
            if p and os.path.exists(p):
                c = cv2.CascadeClassifier(p)
                if not c.empty():
                    return c
        except Exception:
            pass
    # ultimo intento: nombre directo
    try:
        c = cv2.CascadeClassifier("haarcascade_frontalface_default.xml")
        if not c.empty():
            return c
    except Exception:
        pass
    return None


def _draw_panel(cv2, frame, lines, ok=False):
    h, w = frame.shape[:2]
    overlay = frame.copy()
    cv2.rectangle(overlay, (10, 10), (w - 10, 40 + 30 * len(lines)), (30, 30, 30), -1)
    cv2.addWeighted(overlay, 0.55, frame, 0.45, 0, frame)
    y = 40
    for i, line in enumerate(lines):
        c = (80, 220, 120) if (ok and i == 0) else (255, 255, 255)
        cv2.putText(
            frame, line, (24, y), cv2.FONT_HERSHEY_SIMPLEX, 0.7, c, 2, cv2.LINE_AA
        )
        y += 30


def _valid_frame(frame):
    if frame is None:
        return False
    try:
        if frame.size == 0:
            return False
        return float(frame.mean()) > 2.0
    except Exception:
        return True


def _try_open(cv2, idx, backend):
    cap = None
    try:
        cap = (
            cv2.VideoCapture(idx, backend)
            if backend is not None
            else cv2.VideoCapture(idx)
        )
        if cap is not None and cap.isOpened():
            # warmup corto pero devolver si esta abierta (el loop principal reintenta lectura)
            for _ in range(5):
                try:
                    cap.read()
                except Exception:
                    pass
                time.sleep(0.02)
            return cap
        if cap:
            cap.release()
    except Exception:
        try:
            if cap:
                cap.release()
        except Exception:
            pass
    return None


def _open_cam():
    import cv2

    # orden probado: DSHOW suele ir mejor en Windows, luego MSMF, luego default
    attempts = []
    dshow = getattr(cv2, "CAP_DSHOW", None)
    msmf = getattr(cv2, "CAP_MSMF", None)
    for idx in (0, 1, 2):
        attempts.append((idx, dshow))
        attempts.append((idx, msmf))
        attempts.append((idx, None))
    for idx, backend in attempts:
        cap = _try_open(cv2, idx, backend)
        if cap is not None:
            return cap
    # ultimo intento simple
    try:
        cap = cv2.VideoCapture(0)
        if cap is not None and cap.isOpened():
            return cap
        if cap:
            cap.release()
    except Exception:
        pass
    return None


def capture_faces(employee_id, name, num_samples=25):
    """Captura muestras de rostro para un empleado. Devuelve (ok, mensaje)."""
    try:
        import cv2
        import numpy as np
    except Exception as e:
        return (
            False,
            _msg_camara_humano(
                e,
                "El reconocimiento por cámara no está disponible en este equipo. "
                "Revisa con soporte técnico la instalación.",
            ),
        )
    _ensure()
    face_cascade = _load_face_cascade(cv2)
    if face_cascade is None or face_cascade.empty():
        return (
            False,
            "No se pudo activar la detección de rostros. Revisa con soporte técnico la instalación.",
        )
    cap = _open_cam()
    if cap is None:
        return (
            False,
            "No se pudo abrir la cámara. Revisa: 1) permisos de Cámara en Windows, 2) cierra otras aplicaciones que la usen, 3) quita la cubierta de la cámara o 4) revisa la conexión.",
        )
    # no forzar resolucion alta (puede fallar en algunas camaras)
    try:
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    except Exception:
        pass
    win = "Capturar rostro - Sistema CADI"
    cv2.namedWindow(win, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(win, 900, 680)
    try:
        cv2.setWindowProperty(win, cv2.WND_PROP_TOPMOST, 1)
    except Exception:
        pass
    emp_dir = os.path.join(DATA_DIR, str(employee_id))
    os.makedirs(emp_dir, exist_ok=True)
    for fn in os.listdir(emp_dir):
        try:
            os.remove(os.path.join(emp_dir, fn))
        except Exception:
            pass
    count = 0
    last_save = datetime.now()
    msg = "Cancelado."
    warm = 0
    start_all = time.time()
    while True:
        if time.time() - start_all > 120:
            msg = "Tiempo agotado."
            break
        ret, frame = cap.read()
        if not ret or frame is None:
            warm += 1
            black = np.zeros((480, 640, 3), dtype=np.uint8)
            _draw_panel(
                cv2,
                black,
                [
                    f"Capturando: {name} (No. {employee_id})",
                    "Esperando imagen de la camara...",
                    "Revisa permisos/cubierta/otras apps",
                    "Presiona 'q' para cancelar",
                ],
                ok=False,
            )
            cv2.imshow(win, black)
            if cv2.waitKey(30) & 0xFF == ord("q"):
                msg = "Captura cancelada."
                break
            if warm > 120:
                msg = "No se recibe imagen de la cámara. Revisa los permisos de Windows y que no esté en uso."
                break
            continue
        if not _valid_frame(frame):
            warm += 1
            display = frame.copy()
            _draw_panel(
                cv2,
                display,
                [
                    f"Capturando: {name} (No. {employee_id})",
                    "Camara detectada pero imagen muy oscura/negra",
                    "Quita la cubierta, mejora la luz o revisa permisos",
                    "Presiona 'q' para cancelar",
                ],
                ok=False,
            )
            cv2.imshow(win, display)
            if cv2.waitKey(30) & 0xFF == ord("q"):
                msg = "Captura cancelada."
                break
            # seguir intentando (no abortar rapido)
            continue
        warm = 0
        frame = cv2.flip(frame, 1)
        display = frame.copy()
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        try:
            gray = cv2.equalizeHist(gray)
        except Exception:
            pass
        faces = face_cascade.detectMultiScale(gray, 1.1, 4, minSize=(80, 80))
        status = "Coloca tu rostro frente a la camara"
        ok_face = False
        if len(faces) > 0:
            x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
            cv2.rectangle(display, (x, y), (x + w, y + h), (0, 200, 0), 3)
            status = "Rostro detectado: NO TE MUEVAS"
            ok_face = True
            if (
                datetime.now() - last_save
            ).total_seconds() > 0.2 and count < num_samples:
                count += 1
                face_img = gray[y : y + h, x : x + w]
                face_img = cv2.resize(face_img, (200, 200))
                cv2.imwrite(os.path.join(emp_dir, f"{count}.png"), face_img)
                last_save = datetime.now()
            cv2.putText(
                display,
                f"Muestra {count}/{num_samples}",
                (x, max(30, y - 12)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 200, 0),
                2,
            )
        _draw_panel(
            cv2,
            display,
            [
                f"Escaneando: {name} (No. {employee_id})",
                status,
                f"Progreso: {count}/{num_samples} - espera a completar",
                "Presiona 'q' para cancelar",
            ],
            ok=ok_face,
        )
        cv2.imshow(win, display)
        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            msg = "Captura cancelada."
            break
        if count >= num_samples:
            msg = f"Se guardaron {count} muestras para {name}."
            break
    cap.release()
    cv2.destroyAllWindows()
    if count == 0:
        return False, (
            msg
            if msg
            else "No se detectó ningún rostro. Acércate, mejora la luz y mira a la cámara."
        )
    labels = _load_labels()
    labels[str(employee_id)] = {"id": str(employee_id), "name": name}
    _save_labels(labels)
    try:
        train_model()
    except Exception:
        return (
            True,
            f"Se guardaron {count} muestras, pero no se pudo actualizar el reconocimiento. Intenta de nuevo o avisa a soporte.",
        )
    return True, msg


def train_model():
    try:
        import cv2
        import numpy as np
    except Exception:
        raise RuntimeError(
            "El reconocimiento por cámara no está disponible en este equipo. "
            "Revisa con soporte técnico la instalación."
        )
    if not hasattr(cv2, "face"):
        raise RuntimeError(
            "Falta el complemento de reconocimiento facial para procesar los rostros. "
            "Revisa con soporte técnico la instalación."
        )
    _ensure()
    faces, ids = [], []
    labels = _load_labels()
    keys = sorted(labels.keys(), key=lambda x: int(x) if str(x).isdigit() else str(x))
    id_map = {k: i for i, k in enumerate(keys)}
    rev = {str(v): k for k, v in id_map.items()}
    for emp_key, idx in id_map.items():
        emp_dir = os.path.join(DATA_DIR, str(emp_key))
        if not os.path.isdir(emp_dir):
            continue
        for fn in os.listdir(emp_dir):
            if fn.lower().endswith((".png", ".jpg", ".jpeg")):
                img = cv2.imread(os.path.join(emp_dir, fn), cv2.IMREAD_GRAYSCALE)
                if img is None:
                    continue
                img = cv2.resize(img, (200, 200))
                try:
                    img = cv2.equalizeHist(img)
                except Exception:
                    pass
                faces.append(img)
                ids.append(idx)
    if not faces:
        raise RuntimeError("No hay muestras para entrenar. Captura el rostro primero.")
    recognizer = cv2.face.LBPHFaceRecognizer_create(
        radius=1, neighbors=8, grid_x=8, grid_y=8
    )
    recognizer.train(faces, np.array(ids))
    recognizer.write(MODEL_PATH)
    with open(os.path.join(DATA_DIR, "id_map.json"), "w", encoding="utf-8") as f:
        json.dump({"map": id_map, "rev": rev}, f)
    return True


def recognize_face():
    """Abre cámara, intenta reconocer y devuelve (ok, info_dict_or_msg)."""
    try:
        import cv2
        import numpy as np
    except Exception as e:
        return (
            False,
            _msg_camara_humano(
                e,
                "El reconocimiento por cámara no está disponible en este equipo. "
                "Revisa con soporte técnico la instalación.",
            ),
        )
    if not os.path.exists(MODEL_PATH) or not hasattr(cv2, "face"):
        return (
            False,
            "Aún no hay un rostro registrado para reconocer. Captura primero el rostro del empleado.",
        )
    try:
        recognizer = cv2.face.LBPHFaceRecognizer_create()
        recognizer.read(MODEL_PATH)
        with open(os.path.join(DATA_DIR, "id_map.json"), "r", encoding="utf-8") as f:
            m = json.load(f)
            rev = m.get("rev", {})
        labels = _load_labels()
    except Exception:
        return (
            False,
            "No se pudieron cargar los datos del rostro registrado. Intenta capturar el rostro de nuevo.",
        )
    face_cascade = _load_face_cascade(cv2)
    if face_cascade is None or face_cascade.empty():
        return (
            False,
            "No se pudo activar la detección de rostros. Revisa con soporte técnico la instalación.",
        )
    cap = _open_cam()
    if cap is None:
        return (
            False,
            "No se pudo abrir la cámara. Revisa: 1) permisos de Cámara en Windows, 2) cierra otras aplicaciones que la usen, 3) quita la cubierta de la cámara o 4) revisa la conexión.",
        )
    try:
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    except Exception:
        pass
    win = "Registrar con camara - Sistema CADI"
    cv2.namedWindow(win, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(win, 900, 680)
    try:
        cv2.setWindowProperty(win, cv2.WND_PROP_TOPMOST, 1)
    except Exception:
        pass
    result = None
    start = time.time()
    last_status = "Buscando rostro..."
    stable = {"key": None, "count": 0}
    THRESH = 60.0
    warm = 0
    while time.time() - start < 30:
        ret, frame = cap.read()
        if not ret or frame is None:
            warm += 1
            black = np.zeros((480, 640, 3), dtype=np.uint8)
            _draw_panel(
                cv2,
                black,
                [
                    "Escaneando asistencia",
                    "Esperando imagen de la camara...",
                    "Revisa permisos/cubierta/otras apps",
                    "Presiona 'q' para cancelar",
                ],
                ok=False,
            )
            cv2.imshow(win, black)
            if cv2.waitKey(30) & 0xFF == ord("q"):
                break
            if warm > 120:
                break
            continue
        if not _valid_frame(frame):
            display = frame.copy()
            _draw_panel(
                cv2,
                display,
                [
                    "Escaneando asistencia",
                    "Camara detectada pero imagen muy oscura/negra",
                    "Quita cubierta, mejora luz o revisa permisos",
                    "Presiona 'q' para cancelar",
                ],
                ok=False,
            )
            cv2.imshow(win, display)
            if cv2.waitKey(30) & 0xFF == ord("q"):
                break
            continue
        frame = cv2.flip(frame, 1)
        display = frame.copy()
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        try:
            gray = cv2.equalizeHist(gray)
        except Exception:
            pass
        faces = face_cascade.detectMultiScale(gray, 1.1, 4, minSize=(80, 80))
        matched = False
        if len(faces) == 0:
            last_status = "No se detecta rostro. Acercate y mira a la camara."
            stable = {"key": None, "count": 0}
        else:
            x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
            face = cv2.resize(gray[y : y + h, x : x + w], (200, 200))
            try:
                idx, conf = recognizer.predict(face)
            except Exception:
                idx, conf = -1, 999
            if conf < THRESH:
                emp_key = rev.get(str(idx)) or rev.get(idx)
                if stable["key"] == emp_key:
                    stable["count"] += 1
                else:
                    stable = {"key": emp_key, "count": 1}
                info = labels.get(str(emp_key), {})
                name = info.get("name", str(emp_key))
                emp_num = str(emp_key)
                try:
                    from models.empleado_model import EmpleadoModel

                    p = EmpleadoModel().obtener(emp_num)
                    if p:
                        nombre_db = (
                            f"{p.get('nombre1', '')} {p.get('apellido1', '')}".strip()
                        )
                        if nombre_db:
                            name = nombre_db
                except Exception:
                    pass
                progress = min(stable["count"], ESTABLES)
                cv2.rectangle(display, (x, y), (x + w, y + h), (0, 200, 0), 3)
                cv2.putText(
                    display,
                    f"{name} ({progress}/{ESTABLES})",
                    (x, max(30, y - 12)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 200, 0),
                    2,
                )
                last_status = f"Verificando identidad... NO TE MUEVAS ({progress}/{ESTABLES})"
                if stable["count"] >= ESTABLES:
                    result = {"numero_empleado": emp_num, "nombre": name}
                    last_status = f"IDENTIFICADO: {name}"
                    matched = True
            else:
                stable = {"key": None, "count": 0}
                cv2.rectangle(display, (x, y), (x + w, y + h), (0, 165, 255), 3)
                last_status = "Rostro detectado - NO TE MUEVAS, verificando..."
                cv2.putText(
                    display,
                    "Verificando...",
                    (x, max(30, y - 12)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 165, 255),
                    2,
                )
        _draw_panel(
            cv2,
            display,
            [
                "Escaneando asistencia",
                last_status,
                "Mantente frente a la camara, buena luz y sin moverte",
                "Presiona 'q' para cancelar",
            ],
            ok=matched,
        )
        cv2.imshow(win, display)
        key = cv2.waitKey(1) & 0xFF
        if matched:
            for _ in range(20):
                cv2.imshow(win, display)
                cv2.waitKey(60)
            break
        if key == ord("q"):
            break
    cap.release()
    cv2.destroyAllWindows()
    if result:
        return True, result
    return (
        False,
        "No se reconoció. Vuelve a capturar el rostro (mismo Nº de empleado), con buena luz y sin moverte, e intenta de nuevo.",
    )


class CamaraController:
    """Fachada de OpenCV: la vista solo pide capturar o reconocer."""

    def capturar_rostro(self, numero, nombre):
        return capture_faces(numero, nombre)

    def reconocer(self):
        return recognize_face()


class CamaraLBPH:
    """Cámara + reconocimiento en un hilo, con estado consultable.

    La vista del Checador consulta ``estado()`` desde el hilo de Tk. El hilo
    publica siempre el cuadro y el estado, incluso cuando no hay rostro. Al
    terminar (o al cerrar la pantalla) la cámara se libera siempre.
    """

    def __init__(self):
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
            "motivo": None,  # reconocido / cancelado / sin_rostro / fallos / error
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
            self._set(
                done=True,
                motivo="error",
                error=_msg_camara_humano(
                    exc,
                    "El reconocimiento por cámara no está disponible en este equipo.",
                ),
            )
            return

        try:
            self._recognizer = cv2.face.LBPHFaceRecognizer_create()
            self._recognizer.read(MODEL_PATH)
            with open(ID_MAP_PATH, "r", encoding="utf-8") as archivo:
                self._rev = json.load(archivo).get("rev", {})
            self._labels = _load_labels()
        except Exception:
            self._set(
                done=True,
                motivo="error",
                error=(
                    "No se pudieron cargar los datos de reconocimiento facial. "
                    "Captura primero el rostro o revisa con soporte técnico."
                ),
            )
            return

        self._cascade = _load_face_cascade(cv2)
        if self._cascade is None:
            self._set(
                done=True,
                motivo="error",
                error="No se pudo activar la detección de rostros.",
            )
            return

        self._cap = _open_cam()
        if self._cap is None:
            self._set(
                done=True,
                motivo="error",
                error="No se pudo abrir la cámara. Revisa permisos o cierra otras aplicaciones.",
            )
            return
        try:
            self._cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        except Exception:
            pass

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
                if (
                    ahora - inicio > SEG_TOTAL_MAX
                    or ahora - ultimo_rostro > SEG_SIN_ROSTRO
                ):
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
                    cara = cv2.resize(
                        gris[y : y + alto, x : x + ancho], (200, 200)
                    )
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
                        ultimo_estado = "No te reconocemos, intenta de nuevo."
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
                        status="No te reconocemos, intenta de nuevo.",
                        done=True,
                        motivo="fallos",
                    )
                    break

                time.sleep(0.01)
        except Exception as exc:
            self._set(
                done=True,
                motivo="error",
                error=_msg_camara_humano(
                    exc,
                    "Ocurrió un problema con la cámara durante el registro. Intenta de nuevo.",
                ),
            )
        finally:
            self._liberar()