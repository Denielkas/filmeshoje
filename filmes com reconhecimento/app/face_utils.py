import cv2
import face_recognition
import numpy as np
import time
import streamlit as st

def encode_face(frame):
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    encs = face_recognition.face_encodings(rgb)
    return encs[0] if encs else None

def compare_faces(db_encoding_vec, current_encoding_vec, tolerance=0.6):
    # Usamos face_recognition.compare_faces para manter consistência
    import face_recognition as fr
    return fr.compare_faces([db_encoding_vec], current_encoding_vec, tolerance=tolerance)[0]

def capture_stream_and_shoot_after(delay_seconds=5, draw_boxes=True):
    """
    Mostra vídeo ao vivo no Streamlit e captura frame após delay_seconds.
    Desenha caixa no rosto detectado se draw_boxes=True.
    """
    # Inicializando com uma imagem em branco ou um placeholder
    img_blank = np.zeros((480, 640, 3), dtype=np.uint8)
    img_slot = st.image(img_blank, use_column_width=True)

    cap = cv2.VideoCapture(0)

    start_time = time.time()
    captured = None

    while True:
        ok, frame = cap.read()
        if not ok:
            st.error("Não foi possível acessar a câmera.")
            break

        draw = frame.copy()

        if draw_boxes:
            # Desenha caixas dos rostos detectados durante a prévia
            rgb = cv2.cvtColor(draw, cv2.COLOR_BGR2RGB)
            locs = face_recognition.face_locations(rgb, model="hog")
            for (top, right, bottom, left) in locs:
                cv2.rectangle(draw, (left, top), (right, bottom), (0, 255, 0), 2)

        remaining = delay_seconds - int(time.time() - start_time)
        cv2.putText(draw, f"Capturando em: {max(0, remaining)}s",
                    (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (20, 200, 20), 2)

        # Exibindo o vídeo ao vivo
        img_slot.image(cv2.cvtColor(draw, cv2.COLOR_BGR2RGB), use_column_width=True)

        if time.time() - start_time >= delay_seconds:
            captured = frame
            break

        # Minimiza uso de CPU
        if not st.session_state.get("_fast_loop", False):
            time.sleep(0.02)

    cap.release()
    return captured
