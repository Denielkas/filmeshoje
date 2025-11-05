# app/streamlit_app.py
import os, sys
import streamlit as st

# garante import dos módulos dentro de app/ mesmo executando da raiz
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP_DIR = os.path.join(BASE_DIR, "app")
if APP_DIR not in sys.path:
    sys.path.insert(0, APP_DIR)

from db import init_db

st.set_page_config(page_title="FaceLogin + Filmes", page_icon="🎬", layout="wide")
init_db()

st.title("🎬 FaceLogin + Busca de Filmes")

# se já estiver logado, ir para a página de Filmes
if st.session_state.get("authenticated_user"):
    try:
        st.switch_page("app/pages/2_Filmes.py")
    except Exception:
        st.session_state["go_to_movies"] = True
        st.rerun()

st.write(
    "Use o menu à esquerda para **Login/Registro**. "
    "Após logar com o rosto, você será redirecionado para **Filmes**."
)
