from dotenv import load_dotenv
import os

# Verifique o caminho do arquivo .env
env_path = os.path.abspath(".env")
print(f"Verificando arquivo .env no caminho: {env_path}")

# Carregar as variáveis de ambiente do arquivo .env
load_dotenv(dotenv_path=env_path)

# Acessar a chave da API
tmdb_api_key = os.getenv("TMDB_API_KEY")
if not tmdb_api_key:
    print("Erro: TMDB_API_KEY não encontrada.")
else:
    print(f"TMDB_API_KEY: {tmdb_api_key}")
