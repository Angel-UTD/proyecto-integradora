"""Utilidades de cámara/rostro (OpenCV). Falla de forma elegante si no hay deps/cámara."""

import json
import os
import time
from datetime import datetime

CODE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(CODE_DIR, "views", "assets", "faces")
MODEL_PATH = os.path.join(DATA_DIR, "lbph_model.yml")
LABELS_PATH = os.path.join(DATA_DIR, "labels.json")


def _ensure():
    os.makedirs(DATA_DIR, exist_ok=True)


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
        os.path.join(CODE_DIR, "views", "assets", "haarcascade_frontalface_default.xml")
    )
    paths.append(
        os.path.join(CODE_DIR, "assets", "haarcascade_frontalface_default.xml")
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
            f"OpenCV/Numpy no disponible: {e}. Instala: pip install opencv-python numpy opencv-contrib-python",
        )
    _ensure()
    face_cascade = _load_face_cascade(cv2)
    if face_cascade is None or face_cascade.empty():
        return (
            False,
            "No se pudo cargar el detector de rostros. Verifica la instalacion de OpenCV.",
        )
    cap = _open_cam()
    if cap is None:
        return (
            False,
            "No se pudo abrir la cámara. Revisa: 1) permisos de Cámara en Windows, 2) cierra apps que la usen (Teams/Zoom/navegador), 3) quita cubierta de cámara, 4) prueba conectar otra cámara.",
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
                msg = "No se recibe imagen de la cámara. Revisa permisos de Windows y que no esté en uso."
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
    except Exception as e:
        return True, f"Se guardaron {count} muestras, pero error al entrenar: {e}"
    return True, msg


def train_model():
    try:
        import cv2
        import numpy as np
    except Exception as e:
        raise RuntimeError(f"Faltan dependencias: {e}")
    if not hasattr(cv2, "face"):
        raise RuntimeError(
            "Se requiere opencv-contrib-python para reconocimiento (LBPH). Instala: pip install opencv-contrib-python"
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
            f"OpenCV/Numpy no disponible: {e}. Instala: pip install opencv-python numpy opencv-contrib-python",
        )
    if not os.path.exists(MODEL_PATH) or not hasattr(cv2, "face"):
        return (
            False,
            "Modelo no disponible. Primero captura rostros del empleado (Personal > Registrar > Capturar rostro).",
        )
    try:
        recognizer = cv2.face.LBPHFaceRecognizer_create()
        recognizer.read(MODEL_PATH)
        with open(os.path.join(DATA_DIR, "id_map.json"), "r", encoding="utf-8") as f:
            m = json.load(f)
            rev = m.get("rev", {})
        labels = _load_labels()
    except Exception as e:
        return False, f"No se pudo cargar el modelo: {e}. Vuelve a capturar el rostro."
    face_cascade = _load_face_cascade(cv2)
    if face_cascade is None or face_cascade.empty():
        return (
            False,
            "No se pudo cargar el detector de rostros. Verifica la instalacion de OpenCV.",
        )
    cap = _open_cam()
    if cap is None:
        return (
            False,
            "No se pudo abrir la cámara. Revisa: 1) permisos de Cámara en Windows, 2) cierra apps que la usen (Teams/Zoom/navegador), 3) quita cubierta de cámara, 4) prueba conectar otra cámara.",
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
    THRESH = 95.0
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
                progress = min(stable["count"], 5)
                cv2.rectangle(display, (x, y), (x + w, y + h), (0, 200, 0), 3)
                cv2.putText(
                    display,
                    f"{name} ({progress}/5)",
                    (x, max(30, y - 12)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 200, 0),
                    2,
                )
                last_status = f"Verificando identidad... NO TE MUEVAS ({progress}/5)"
                if stable["count"] >= 5:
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
