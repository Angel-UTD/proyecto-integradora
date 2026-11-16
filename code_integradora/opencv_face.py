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

def capture_faces(employee_id, name, num_samples=20):
    """Captura muestras de rostro para un empleado. Devuelve (ok, mensaje)."""
    try:
        import cv2
        import numpy as np
    except Exception as e:
        return False, f"OpenCV/Numpy no disponible: {e}"
    _ensure()
    cascade_path = os.path.join(cv2.data.haarcascades, "haarcascade_frontalface_default.xml")
    face_cascade = cv2.CascadeClassifier(cascade_path)
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        return False, "No se pudo abrir la cámara."
    emp_dir = os.path.join(DATA_DIR, str(employee_id))
    os.makedirs(emp_dir, exist_ok=True)
    count = 0
    msg = "Capturando... presiona 'q' para cancelar."
    while count < num_samples:
        ret, frame = cap.read()
        if not ret: break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)
        for (x,y,w,h) in faces:
            count += 1
            face = gray[y:y+h, x:x+w]
            cv2.imwrite(os.path.join(emp_dir, f"{count}.png"), face)
            cv2.rectangle(frame,(x,y),(x+w,y+h),(217,43,39),2)
            cv2.putText(frame,f"{name} {count}/{num_samples}",(x,y-10),cv2.FONT_HERSHEY_SIMPLEX,0.7,(217,43,39),2)
            break
        cv2.imshow("Capturar rostro - Sistema CADI (q para salir)", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            msg = "Captura cancelada."
            break
    cap.release(); cv2.destroyAllWindows()
    if count == 0:
        return False, "No se detectó ningún rostro."
    # update labels
    labels = _load_labels()
    labels[str(employee_id)] = {"id": int(employee_id) if str(employee_id).isdigit() else str(employee_id), "name": name}
    _save_labels(labels)
    # try train
    try:
        train_model()
    except Exception:
        pass
    return True, f"Se guardaron {count} muestras para {name} (local)."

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
    # build numeric id map
    id_map = {k: i for i, k in enumerate(sorted(labels.keys(), key=lambda x: int(x) if str(x).isdigit() else x))}
    rev = {v:k for k,v in id_map.items()}
    for emp_key, idx in id_map.items():
        emp_dir = os.path.join(DATA_DIR, str(emp_key))
        if not os.path.isdir(emp_dir): continue
        for fn in os.listdir(emp_dir):
            if fn.lower().endswith(('.png','.jpg','.jpeg')):
                img = cv2.imread(os.path.join(emp_dir, fn), cv2.IMREAD_GRAYSCALE)
                if img is None: continue
                faces.append(img); ids.append(idx)
    if not faces:
        raise RuntimeError("No hay muestras para entrenar.")
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.train(faces, np.array(ids))
    recognizer.write(MODEL_PATH)
    # save reverse map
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
    if not os.path.exists(MODEL_PATH) or not hasattr(cv2, 'face'):
        return False, "Modelo no disponible. Captura rostros y asegúrate de tener opencv-contrib-python."
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.read(MODEL_PATH)
    with open(os.path.join(DATA_DIR, "id_map.json"), "r", encoding="utf-8") as f:
        m = json.load(f); rev = m.get("rev", {})
    labels = _load_labels()
    cascade_path = os.path.join(cv2.data.haarcascades, "haarcascade_frontalface_default.xml")
    face_cascade = cv2.CascadeClassifier(cascade_path)
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        return False, "No se pudo abrir la cámara."
    result = None
    start = datetime.now()
    while (datetime.now()-start).seconds < 12:
        ret, frame = cap.read()
        if not ret: break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)
        for (x,y,w,h) in faces:
            face = gray[y:y+h, x:x+w]
            try:
                idx, conf = recognizer.predict(face)
            except Exception:
                idx, conf = -1, 999
            if conf < 80:  # umbral simple
                emp_key = rev.get(str(idx)) or rev.get(idx)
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
                cv2.putText(frame,f"OK: {name}",(x,y-10),cv2.FONT_HERSHEY_SIMPLEX,0.8,(0,180,0),2)
            else:
                cv2.putText(frame,"No reconocido",(x,y-10),cv2.FONT_HERSHEY_SIMPLEX,0.8,(0,0,255),2)
            cv2.rectangle(frame,(x,y),(x+w,y+h),(217,43,39),2)
        cv2.imshow("Registrar con camara - Sistema CADI (q para salir)", frame)
        if result: 
            cv2.waitKey(800); break
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    cap.release(); cv2.destroyAllWindows()
    if result: return True, result
    return False, "No se reconoció ningún rostro (usa registro manual)."

