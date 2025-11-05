# app/gemini_client.py
import google.generativeai as genai
import json

# 🔑 Coloque aqui sua chave Gemini (sem .env)
GEMINI_API_KEY = "AIzaSyDLhkIiAhrs-YlLThEyCuaIv-wri96TUUc"

if not GEMINI_API_KEY:
    raise RuntimeError("Defina GEMINI_API_KEY em gemini_client.py")

genai.configure(api_key=GEMINI_API_KEY)

MODEL_NAME = "gemini-1.5-flash"

PROMPT_TEMPLATE = """
Você é um assistente que informa, com foco no BRASIL (ou região passada), onde um FILME está disponível para assistir.
Responda **APENAS JSON válido** SEM comentários, no formato exato:

{{
  "region": "{region}",
  "title": "{title}",
  "year": {year},
  "availability": [
    {{
      "platform": "Nome da plataforma (ex.: Netflix, Prime Video, Apple TV, Globoplay)",
      "type": "streaming|rent|buy|free|ads",
      "url": "link direto ou página do título se possível (ou string vazia se não souber)"
    }}
  ]
}}

Regras:
- Se não tiver certeza de alguma coisa, retorne "availability": [].
- Não inclua texto fora do JSON.
"""

def _safe_json_parse(txt: str):
    """Tenta parsear JSON puro ou JSON dentro de bloco de código."""
    txt = (txt or "").strip()
    if not txt:
        return None
    # remove cercas ```json ... ```
    if txt.startswith("```"):
        try:
            start = txt.find("{")
            end = txt.rfind("}")
            if start != -1 and end != -1:
                txt = txt[start:end+1]
        except Exception:
            pass
    try:
        return json.loads(txt)
    except Exception:
        return None

def ask_availability(title: str, year: int, region: str = "BR"):
    """
    Pergunta ao Gemini onde (plataforma) o filme está disponível.
    Retorno:
    {
      "region": "BR",
      "title": "<title>",
      "year": 2024,
      "availability": [
        {"platform":"Netflix","type":"streaming","url":"https://..."},
        ...
      ]
    }
    """
    model = genai.GenerativeModel(MODEL_NAME)
    prompt = PROMPT_TEMPLATE.format(region=region, title=title, year=year)
    try:
        resp = model.generate_content(prompt)
        data = _safe_json_parse(getattr(resp, "text", None))
        if isinstance(data, dict) and "availability" in data:
            # normaliza campos esperados
            av = data.get("availability") or []
            norm = []
            for item in av:
                platform = (item.get("platform") or "").strip()
                typ = (item.get("type") or "").strip().lower()
                url = (item.get("url") or "").strip()
                if platform:
                    if typ not in {"streaming", "rent", "buy", "free", "ads"}:
                        typ = "streaming" if typ == "" else typ
                    norm.append({"platform": platform, "type": typ, "url": url})
            data["availability"] = norm
            return data
    except Exception:
        pass

    # fallback se não vier nada confiável
    return {"region": region, "title": title, "year": year, "availability": []}
