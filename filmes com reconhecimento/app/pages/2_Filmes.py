# app/pages/2_Filmes.py
import os, sys, datetime
import streamlit as st

# path para importar módulos locais
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP_DIR = os.path.join(BASE_DIR, "")
if APP_DIR not in sys.path:
    sys.path.insert(0, APP_DIR)

from tmdb_client import list_genres, discover_movies, movie_watch_providers
from gemini_client import ask_availability

st.set_page_config(page_title="Filmes", page_icon="🍿", layout="wide")

# exige login
user = st.session_state.get("authenticated_user")
if not user:
    st.warning("Você precisa estar logado para usar a página de filmes. Vá até **Login/Registro**.")
    st.stop()

st.title("🎬 Buscar Filmes")

# botão sair
col_logout = st.columns([6,1])[1]
with col_logout:
    if st.button("Sair"):
        st.session_state.pop("authenticated_user", None)
        try:
            st.switch_page("app/pages/1_Login.py")
        except Exception:
            st.rerun()

# helpers
def poster_url(path: str, size: str = "w342") -> str:
    if not path:
        return "https://via.placeholder.com/342x513?text=Sem+Imagem"
    return f"https://image.tmdb.org/t/p/{size}{path}"

def truncate(text: str, max_chars: int = 240) -> str:
    if not text:
        return "Sem descrição disponível."
    text = text.strip()
    return text if len(text) <= max_chars else text[: max_chars - 1].rstrip() + "…"

# filtros
genres = list_genres()
genre_map = {g["name"]: g["id"] for g in genres} if genres else {}
colf1, colf2, colf3 = st.columns([2, 2, 1])

with colf1:
    genre_name = st.selectbox("Gênero", list(genre_map.keys()) or ["Sem gêneros"])

with colf2:
    current_year = datetime.date.today().year
    year_min, year_max = st.select_slider(
        "Período de lançamento",
        options=list(range(1900, current_year + 1)),
        value=(2000, current_year)
    )

with colf3:
    cols_per_row = st.selectbox("Cards por linha", [2, 3, 4], index=2)

# busca
if st.button("Buscar filmes"):
    if not genre_map:
        st.error("Não foi possível carregar gêneros do TMDB.")
        st.stop()

    gid = genre_map[genre_name]
    results = discover_movies(year_min=year_min, year_max=year_max, genre_id=gid)
    movies = results.get("results", [])

    if not movies:
        st.info("Nenhum filme encontrado para esse filtro.")
        st.stop()

    cols = st.columns(cols_per_row)
    for idx, m in enumerate(movies[:24]):
        title    = m.get("title") or m.get("name") or "Sem título"
        release  = (m.get("release_date") or "")[:4]
        rating   = m.get("vote_average", 0.0)
        mid      = m.get("id")
        poster   = poster_url(m.get("poster_path"))
        overview = truncate(m.get("overview"))

        slot = cols[idx % cols_per_row]
        with slot:
            try:
                ctx = st.container(border=True)
            except TypeError:
                ctx = st.container()
            with ctx:
                st.image(poster, use_column_width=True)
                st.markdown(f"**{title}** ({release})  \n⭐ {rating:.1f}")
                st.write(overview)

                # TMDB providers (oficial)
                prov = movie_watch_providers(mid)
                tmdb_blocks = []
                label_map_tmdb = {
                    "flatrate": "Streaming (assinatura)",
                    "rent": "Aluguel",
                    "buy": "Compra",
                    "free": "Gratuito",
                    "ads": "Com anúncios",
                }
                for key, label in label_map_tmdb.items():
                    items = prov.get(key) or []
                    names = sorted(set(p.get("provider_name") for p in items if p.get("provider_name")))
                    if names:
                        tmdb_blocks.append(f"- **{label}:** {', '.join(names)}")

                if tmdb_blocks:
                    st.markdown("**Disponível (TMDB):**")
                    st.markdown("\n".join(tmdb_blocks))
                else:
                    st.caption("TMDB: nenhum provedor encontrado para a sua região.")

                # Gemini (complemento)
                yr = int(release) if release.isdigit() else int(year_max)
                data = ask_availability(title, yr)
                availability = data.get("availability", [])

                if availability:
                    label_map_gemini = {
                        "streaming": "Streaming (assinatura)",
                        "rent": "Aluguel",
                        "buy": "Compra",
                        "free": "Gratuito",
                        "ads": "Com anúncios",
                    }
                    lines = []
                    for item in availability:
                        plat = (item.get("platform") or "Plataforma").strip()
                        typ  = (item.get("type") or "streaming").strip().lower()
                        url  = (item.get("url") or "").strip()
                        label = label_map_gemini.get(typ, typ.capitalize())
                        if url:
                            lines.append(f"- **{plat}** — {label} — [link]({url})")
                        else:
                            lines.append(f"- **{plat}** — {label}")
                    st.markdown("**Sugestão (Gemini):**")
                    st.markdown("\n".join(lines))
                    st.caption("Obs.: Gemini é auxiliar e pode não refletir disponibilidade em tempo real.")
                else:
                    st.caption("Gemini: sem sugestões para este título.")
