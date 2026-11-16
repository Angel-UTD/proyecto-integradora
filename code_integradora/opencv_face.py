"""Utilidades de cámara/rostro (OpenCV). Falla de forma elegante si no hay deps/cámara."""
import os, json
from datetime import datetime

DATA_DIR = os.path.join(os.path.dirname(__file__), "data", "faces")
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

def _draw_panel(frame, lines, ok=False):
    h, w = frame.shape[:2]
    overlay = frame.copy()
    cv2.rectangle(overlay, (10, 10), (w-10, 40 + 30*len(lines)), (30,30,30), -1)
    cv2.addWeighted(overlay, 0.55, frame, 0.45, 0, frame)
    y = 40
    for i, line in enumerate(lines):
        c = (80, 220, 120) if (ok and i==0) else (255, 255, 255)
        cv2.putText(frame, line, (24, y), cv2.FONT_HERSHEY_SIMPLEX, 0.7, c, 2, cv2.LINE_AA)
        y += 30

def _valid_frame(frame):
    if frame is None:
        return False
    try:
        import numpy as np
        if frame.size == 0:
            return False
        # considerar negro si promedio muy bajo
        return float(frame.mean()) > 5.0
    except Exception:
        return True

def _open_cam():
    import cv2
    candidates = []
    for idx in (0, 1, 2):
        for backend in (cv2.CAP_DSHOW, cv2.CAP_MSMF, cv2.CAP_ANY):
            candidates.append((idx, backend))
    for idx, backend in candidates:
        cap = None
        try:
            cap = cv2.VideoCapture(idx, backend)
            if not cap or not cap.isOpened():
                if cap: cap.release()
                continue
            # intentar leer algunos frames de calentamiento
            ok_frame = None
            for _ in range(10):
                ret, frame = cap.read()
                if ret and frame is not None:
                    ok_frame = frame
                    if _valid_frame(frame):
                        return cap
            # si leyó pero parecía negro, aún puede servir (algunas camaras tardan)
            if ok_frame is not None:
                return cap
            cap.release()
        except Exception:
            try:
                if cap: cap.release()
            except Exception:
                pass
    return None

def capture_faces(employee_id, name, num_samples=25):
    """Captura muestras de rostro para un empleado. Devuelve (ok, mensaje)."""
    try:
        import cv2
        import numpy as np
    except Exception as e:
        return False, f"OpenCV/Numpy no disponible: {e}"
    globals()['cv2'] = cv2
    _ensure()
    cascade_path = os.path.join(cv2.data.haarcascades, "haarcascade_frontalface_default.xml")
    face_cascade = cv2.CascadeClassifier(cascade_path)
    cap = _open_cam()
    if cap is None:
        return False, "No se pudo abrir la cámara. Cierra otras apps que la usen y revisa permisos."
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    win = "Capturar rostro - Sistema CADI"
    cv2.namedWindow(win, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(win, 900, 680)
    try: cv2.setWindowProperty(win, cv2.WND_PROP_TOPMOST, 1)
    except Exception: pass
    emp_dir = os.path.join(DATA_DIR, str(employee_id))
    os.makedirs(emp_dir, exist_ok=True)
    for fn in os.listdir(emp_dir):
        try: os.remove(os.path.join(emp_dir, fn))
        except Exception: pass
    count = 0
    last_save = datetime.now()
    msg = "Cancelado."
    warm = 0
    while True:
        ret, frame = cap.read()
        if not ret or frame is None:
            warm += 1
            if warm > 40:
                msg = "No se pudo leer imagen de la cámara."; break
            cv2.waitKey(30); continue
        if not _valid_frame(frame):
            warm += 1
            display = frame.copy() if frame is not None else np.zeros((480,640,3), dtype=np.uint8)
            _draw_panel(display, [f"Escaneando: {name} (No. {employee_id})", "Camara sin imagen (negra). Revisa cubierta/permisos/luz.", "Si persiste, cierra otras apps que usen la camara.", "Presiona 'q' para cancelar"], ok=False)
            cv2.imshow(win, display)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                msg = "Captura cancelada."; break
            if warm > 80:
                msg = "La cámara devuelve imagen negra. Revisa que no esté cubierta y los permisos de cámara en Windows."; break
            continue
        warm = 0
        frame = cv2.flip(frame, 1)
        display = frame.copy()
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.equalizeHist(gray)
        faces = face_cascade.detectMultiScale(gray, 1.1, 4, minSize=(100,100))
        status = "Coloca tu rostro frente a la camara"
        ok_face = False
        if len(faces) > 0:
            x,y,w,h = max(faces, key=lambda f: f[2]*f[3])
            cv2.rectangle(display,(x,y),(x+w,y+h),(0,200,0),3)
            status = "Rostro detectado: NO TE MUEVAS"
            ok_face = True
            if (datetime.now()-last_save).total_seconds() > 0.2 and count < num_samples:
                count += 1
                face_img = gray[y:y+h, x:x+w]
                face_img = cv2.resize(face_img, (200,200))
                cv2.imwrite(os.path.join(emp_dir, f"{count}.png"), face_img)
                last_save = datetime.now()
            cv2.putText(display, f"Muestra {count}/{num_samples}", (x, max(30,y-12)), cv2.FONT_HERSHEY_SIMPLEX, 0.8,(0,200,0),2)
        _draw_panel(display, [f"Escaneando: {name} (No. {employee_id})", status, f"Progreso: {count}/{num_samples} - espera a completar", "Presiona 'q' para cancelar"], ok=ok_face)
        cv2.imshow(win, display)
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            msg = "Captura cancelada."; break
        if count >= num_samples:
            msg = f"Se guardaron {count} muestras para {name}."; break
    cap.release(); cv2.destroyAllWindows()
    if count == 0:
        return False, msg if msg else "No se detectó ningún rostro."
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
    if not hasattr(cv2, 'face'):
        raise RuntimeError("Se requiere opencv-contrib-python para reconocimiento (LBPH).")
    _ensure()
    faces, ids = [], []
    labels = _load_labels()
    keys = sorted(labels.keys(), key=lambda x: int(x) if str(x).isdigit() else str(x))
    id_map = {k: i for i, k in enumerate(keys)}
    rev = {str(v): k for k, v in id_map.items()}
    for emp_key, idx in id_map.items():
        emp_dir = os.path.join(DATA_DIR, str(emp_key))
        if not os.path.isdir(emp_dir): continue
        for fn in os.listdir(emp_dir):
            if fn.lower().endswith(('.png','.jpg','.jpeg')):
                img = cv2.imread(os.path.join(emp_dir, fn), cv2.IMREAD_GRAYSCALE)
                if img is None: continue
                img = cv2.resize(img, (200,200))
                img = cv2.equalizeHist(img)
                faces.append(img); ids.append(idx)
    if not faces:
        raise RuntimeError("No hay muestras para entrenar.")
    recognizer = cv2.face.LBPHFaceRecognizer_create(radius=1, neighbors=8, grid_x=8, grid_y=8)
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
        return False, f"OpenCV/Numpy no disponible: {e}"
    globals()['cv2'] = cv2
    if not os.path.exists(MODEL_PATH) or not hasattr(cv2, 'face'):
        return False, "Modelo no disponible. Primero captura rostros del empleado (Personal > Registrar)."
    try:
        recognizer = cv2.face.LBPHFaceRecognizer_create()
        recognizer.read(MODEL_PATH)
        with open(os.path.join(DATA_DIR, "id_map.json"), "r", encoding="utf-8") as f:
            m = json.load(f); rev = m.get("rev", {})
        labels = _load_labels()
    except Exception as e:
        return False, f"No se pudo cargar el modelo: {e}"
    cascade_path = os.path.join(cv2.data.haarcascades, "haarcascade_frontalface_default.xml")
    face_cascade = cv2.CascadeClassifier(cascade_path)
    cap = _open_cam()
    if cap is None:
        return False, "No se pudo abrir la cámara. Cierra otras apps que la usen y revisa permisos."
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    win = "Registrar con camara - Sistema CADI"
    cv2.namedWindow(win, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(win, 900, 680)
    try: cv2.setWindowProperty(win, cv2.WND_PROP_TOPMOST, 1)
    except Exception: pass
    result = None
    start = datetime.now()
    last_status = "Buscando rostro..."
    stable = {"key": None, "count": 0}
    THRESH = 95.0
    warm = 0
    while (datetime.now()-start).seconds < 25:
        ret, frame = cap.read()
        if not ret or frame is None:
            warm += 1
            if warm > 40: break
            cv2.waitKey(30); continue
        if not _valid_frame(frame):
            warm += 1
            display = frame.copy() if frame is not None else np.zeros((480,640,3), dtype=np.uint8)
            _draw_panel(display, ["Escaneando asistencia", "Camara sin imagen (negra). Revisa cubierta/permisos.", "Cierra otras apps que usen la camara (Teams, Zoom, etc).", "Presiona 'q' para cancelar"], ok=False)
            cv2.imshow(win, display)
            if cv2.waitKey(1) & 0xFF == ord('q'): break
            continue
        warm = 0
        frame = cv2.flip(frame, 1)
        display = frame.copy()
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.equalizeHist(gray)
        faces = face_cascade.detectMultiScale(gray, 1.1, 4, minSize=(100,100))
        matched = False
        if len(faces)==0:
            last_status = "No se detecta rostro. Acercate y mira a la camara."
            stable = {"key": None, "count": 0}
        else:
            x,y,w,h = max(faces, key=lambda f: f[2]*f[3])
            face = cv2.resize(gray[y:y+h, x:x+w], (200,200))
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
                    import data_store
                    p = data_store.get_personal(emp_num)
                    if p:
                        nombre_db = f"{p.get('nombre1','')} {p.get('apellido1','')}".strip()
                        if nombre_db:
                            name = nombre_db
                except Exception:
                    pass
                progress = min(stable["count"], 5)
                cv2.rectangle(display,(x,y),(x+w,y+h),(0,200,0),3)
                cv2.putText(display, f"{name} ({progress}/5)", (x, max(30,y-12)), cv2.FONT_HERSHEY_SIMPLEX, 0.8,(0,200,0),2)
                last_status = f"Verificando identidad... NO TE MUEVAS ({progress}/5)"
                if stable["count"] >= 5:
                    result = {"numero_empleado": emp_num, "nombre": name}
                    last_status = f"IDENTIFICADO: {name}"
                    matched = True
            else:
                stable = {"key": None, "count": 0}
                cv2.rectangle(display,(x,y),(x+w,y+h),(0,165,255),3)
                last_status = f"Rostro detectado - NO TE MUEVAS, verificando..."
                cv2.putText(display, "Verificando...", (x, max(30,y-12)), cv2.FONT_HERSHEY_SIMPLEX, 0.8,(0,165,255),2)
        _draw_panel(display, ["Escaneando asistencia", last_status, "Mantente frente a la camara, buena luz y sin moverte", "Presiona 'q' para cancelar"], ok=matched)
        cv2.imshow(win, display)
        key = cv2.waitKey(1) & 0xFF
        if matched:
            for _ in range(20):
                cv2.imshow(win, display); cv2.waitKey(60)
            break
        if key == ord('q'):
            break
    cap.release(); cv2.destroyAllWindows()
    if result:
        return True, result
    return False, "No se reconoció. Vuelve a capturar el rostro (mismo número), con buena luz y sin moverte, e intenta de nuevo."
