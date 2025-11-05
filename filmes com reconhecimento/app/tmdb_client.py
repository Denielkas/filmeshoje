import requests

# 🔑 sua chave v3 fixa
TMDB_API_KEY = "08b6e6735baceb417bb4b7af11d961a6"
WATCH_REGION = "BR"

BASE = "https://api.themoviedb.org/3"

def _params():
    return {"api_key": TMDB_API_KEY}

def list_genres():
    url = f"{BASE}/genre/movie/list"
    r = requests.get(url, params={**_params(), "language": "pt-BR"})
    r.raise_for_status()
    return r.json().get("genres", [])

def discover_movies(year_min: int = None, year_max: int = None, genre_id: int = None, page: int = 1):
    """
    Descobre filmes por intervalo de ano (efeito 'de ... até ...').
    Usa primary_release_date.gte / primary_release_date.lte.
    """
    url = f"{BASE}/discover/movie"
    params = {
        **_params(),
        "sort_by": "popularity.desc",
        "page": page,
        "include_adult": "false",
        "language": "pt-BR",
    }
    if genre_id:
        params["with_genres"] = genre_id
    if year_min:
        params["primary_release_date.gte"] = f"{year_min}-01-01"
    if year_max:
        params["primary_release_date.lte"] = f"{year_max}-12-31"

    r = requests.get(url, params=params)
    r.raise_for_status()
    return r.json()

def movie_watch_providers(movie_id: int, region: str = None):
    region = region or WATCH_REGION
    url = f"{BASE}/movie/{movie_id}/watch/providers"
    r = requests.get(url, params=_params())
    r.raise_for_status()
    results = r.json().get("results", {})
    return results.get(region) or {}
