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
    cv2.rectangle(overlay, (10, 10), (w-10, 40 + 28*len(lines)), (30,30,30), -1)
    cv2.addWeighted(overlay, 0.55, frame, 0.45, 0, frame)
    color = (80, 220, 120) if ok else (255, 255, 255)
    y = 38
    for i, line in enumerate(lines):
        c = (80, 220, 120) if (ok and i==0) else color
        cv2.putText(frame, line, (24, y), cv2.FONT_HERSHEY_SIMPLEX, 0.7, c, 2, cv2.LINE_AA)
        y += 28

def capture_faces(employee_id, name, num_samples=20):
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
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    if not cap.isOpened():
        cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        return False, "No se pudo abrir la cámara."
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    win = "Capturar rostro - Sistema CADI"
    cv2.namedWindow(win, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(win, 820, 620)
    try:
        cv2.setWindowProperty(win, cv2.WND_PROP_TOPMOST, 1)
    except Exception:
        pass
    emp_dir = os.path.join(DATA_DIR, str(employee_id))
    os.makedirs(emp_dir, exist_ok=True)
    count = 0
    last_save = datetime.now()
    msg = "Cancelado."
    while True:
        ret, frame = cap.read()
        if not ret:
            msg = "No se pudo leer la cámara."; break
        frame = cv2.flip(frame, 1)
        display = frame.copy()
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.2, 5, minSize=(120,120))
        status = "Coloca tu rostro frente a la camara"
        ok_face = False
        for (x,y,w,h) in faces[:1]:
            cv2.rectangle(display,(x,y),(x+w,y+h),(0,200,0),3)
            status = "Rostro detectado: NO TE MUEVAS"
            ok_face = True
            # guardar cada cierto tiempo para variedad pero asegurar captura
            if (datetime.now()-last_save).total_seconds() > 0.25 and count < num_samples:
                count += 1
                face_img = gray[y:y+h, x:x+w]
                face_img = cv2.resize(face_img, (200,200))
                cv2.imwrite(os.path.join(emp_dir, f"{count}.png"), face_img)
                last_save = datetime.now()
            cv2.putText(display, f"Muestra {count}/{num_samples}", (x, max(30,y-12)), cv2.FONT_HERSHEY_SIMPLEX, 0.8,(0,200,0),2)
            break
        _draw_panel(display, [f"Escaneando: {name} (No. {employee_id})", status, f"Progreso: {count}/{num_samples}", "Presiona 'q' para cancelar"], ok=ok_face)
        cv2.imshow(win, display)
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            msg = "Captura cancelada por el usuario."; break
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
        return True, f"Se guardaron {count} muestras, pero no se pudo entrenar: {e}"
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
                faces.append(img); ids.append(idx)
    if not faces:
        raise RuntimeError("No hay muestras para entrenar.")
    recognizer = cv2.face.LBPHFaceRecognizer_create()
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
        return False, "Modelo no disponible. Primero captura rostros del empleado."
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
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    if not cap.isOpened():
        cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        return False, "No se pudo abrir la cámara."
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    win = "Registrar con camara - Sistema CADI"
    cv2.namedWindow(win, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(win, 820, 620)
    try:
        cv2.setWindowProperty(win, cv2.WND_PROP_TOPMOST, 1)
    except Exception:
        pass
    result = None
    start = datetime.now()
    last_status = "Buscando rostro..."
    while (datetime.now()-start).seconds < 20:
        ret, frame = cap.read()
        if not ret: break
        frame = cv2.flip(frame, 1)
        display = frame.copy()
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.2, 5, minSize=(120,120))
        matched = False
        if len(faces)==0:
            last_status = "No se detecta rostro. Acercate a la camara."
        for (x,y,w,h) in faces[:1]:
            face = cv2.resize(gray[y:y+h, x:x+w], (200,200))
            try:
                idx, conf = recognizer.predict(face)
            except Exception:
                idx, conf = -1, 999
            # LBPH: menor confianza = mejor coincidencia
            if conf < 85:
                emp_key = rev.get(str(idx)) or rev.get(str(idx))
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
                result = {"numero_empleado": emp_num, "nombre": name}
                cv2.rectangle(display,(x,y),(x+w,y+h),(0,200,0),3)
                cv2.putText(display, f"IDENTIFICADO: {name}", (x, max(30,y-12)), cv2.FONT_HERSHEY_SIMPLEX, 0.8,(0,200,0),2)
                last_status = "Identificado. No te muevas..."
                matched = True
            else:
                cv2.rectangle(display,(x,y),(x+w,y+h),(0,165,255),3)
                last_status = "Rostro detectado, verificando... NO TE MUEVAS"
                cv2.putText(display, "Verificando...", (x, max(30,y-12)), cv2.FONT_HERSHEY_SIMPLEX, 0.8,(0,165,255),2)
            break
        _draw_panel(display, ["Escaneando asistencia", last_status, "Mantente frente a la camara y no te muevas", "Presiona 'q' para cancelar"], ok=matched)
        cv2.imshow(win, display)
        key = cv2.waitKey(1) & 0xFF
        if matched:
            # mostrar confirmacion un momento
            for _ in range(15):
                cv2.imshow(win, display); cv2.waitKey(60)
            break
        if key == ord('q'):
            break
    cap.release(); cv2.destroyAllWindows()
    if result:
        return True, result
    return False, "No se reconoció ningún rostro. Asegúrate de haber capturado tu rostro y mantente quieto frente a la cámara."
