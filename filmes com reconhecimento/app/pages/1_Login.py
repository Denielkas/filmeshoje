import os
import sys
import numpy as np
import streamlit as st

# Função para formatar o CPF
def mask_cpf(cpf):
    # Certifique-se de que o CPF tenha 11 dígitos (sem máscara)
    if len(cpf) == 11:
        return f"{cpf[:3]}***.***.{cpf[-2:]}"  # Exibe 3 primeiros e 2 últimos, substituindo o resto por '*'
    return cpf  # Retorna o CPF sem alteração se não tiver 11 dígitos

# path para importar módulos locais
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP_DIR = os.path.join(BASE_DIR, "")
if APP_DIR not in sys.path:
    sys.path.insert(0, APP_DIR)

from db import init_db, add_user, get_all_users
from face_utils import encode_face, compare_faces, capture_stream_and_shoot_after

st.set_page_config(page_title="Login/Registro", page_icon="🔐", layout="wide")
init_db()

st.title("🔐 Login com Reconhecimento Facial")
tab_cad, tab_login = st.tabs(["Cadastrar usuário", "Fazer login"])

with tab_cad:
    username = st.text_input("Nome de usuário para cadastro")
    
    # Adicionando o campo de CPF com máscara
    cpf_input = st.text_input("CPF (apenas números)", max_chars=11)
    if cpf_input:
        cpf_formatted = mask_cpf(cpf_input)  # Aplica a máscara para CPF
        st.text_input("CPF formatado", value=cpf_formatted, disabled=True)  # Exibe o CPF formatado
    
    delay = st.slider("Aguardar antes de capturar (s)", 1, 10, 5)
    if st.button("Capturar e Cadastrar"):
        frame = capture_stream_and_shoot_after(delay_seconds=delay, draw_boxes=True)
        if frame is not None:
            enc = encode_face(frame)
            if enc is not None:
                add_user(username, enc.tobytes(), cpf_input)  # Salva o CPF sem a máscara, apenas os números
                st.success(f"Usuário **{username}** cadastrado com sucesso!")
                st.image(frame, caption="Foto registrada", channels="BGR", use_column_width=True)
            else:
                st.error("Nenhum rosto detectado. Tente novamente.")
        else:
            st.error("Erro ao acessar a câmera.")

with tab_login:
    delay_login = st.slider("Aguardar antes de capturar (s)", 1, 10, 5, key="delay_login")
    if st.button("Capturar e Logar"):
        frame = capture_stream_and_shoot_after(delay_seconds=delay_login, draw_boxes=True)
        if frame is not None:
            enc = encode_face(frame)
            if enc is None:
                st.error("Nenhum rosto detectado.")
            else:
                users = get_all_users()
                ok = False
                for u in users:
                    db_vec = np.frombuffer(u.face_encoding, dtype=np.float64)
                    if compare_faces(db_vec, enc):
                        st.session_state["authenticated_user"] = u.username
                        # Exibe o nome de usuário e CPF com a máscara
                        st.success(f"Bem-vindo, {u.username}!")
                        # Acessa o CPF diretamente e aplica a máscara
                        st.text(f"CPF: {mask_cpf(u.cpf)}")  # Aplica a máscara no CPF
                        st.image(frame, caption="Usuário reconhecido", channels="BGR", use_column_width=True)
                        try:
                            st.switch_page("app/pages/2_Filmes.py")
                        except Exception:
                            st.session_state["go_to_movies"] = True
                            st.rerun()
                        ok = True
                        break
                if not ok:
                    st.error("Rosto não reconhecido.")
        else:
            st.error("Erro ao acessar a câmera.")

# Mostrar estado + sair (opcional)
if st.session_state.get("authenticated_user"):
    st.info(f"Usuário logado: **{st.session_state['authenticated_user']}**")
    if st.button("Sair"):
        del st.session_state["authenticated_user"]
        st.success("Sessão encerrada.")
