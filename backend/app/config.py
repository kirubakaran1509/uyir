import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev_key')
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'dev_jwt_key')

    DB_HOST = os.getenv('DB_HOST', 'localhost')
    DB_PORT = os.getenv('DB_PORT', '3306')
    DB_USER = os.getenv('DB_USER', 'root')
    DB_PASSWORD = os.getenv('DB_PASSWORD', '')
    DB_NAME = os.getenv('DB_NAME', 'uyir_db')

    SQLALCHEMY_DATABASE_URI = (
        f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    EMBEDDING_MODEL = os.getenv('EMBEDDING_MODEL', 'all-MiniLM-L6-v2')
    FAISS_INDEX_PATH = os.getenv('FAISS_INDEX_PATH', 'embeddings/faiss_index/index.faiss')
    FAISS_METADATA_PATH = os.getenv('FAISS_METADATA_PATH', 'embeddings/faiss_index/metadata.json')

    OLLAMA_HOST = os.getenv('OLLAMA_HOST', 'http://localhost:11434')
    OLLAMA_MODEL = os.getenv('OLLAMA_MODEL', 'qwen2.5:3b-instruct')

    RELEVANCE_THRESHOLD = float(os.getenv('RELEVANCE_THRESHOLD', 0.35))
    TOP_K_RESULTS = int(os.getenv('TOP_K_RESULTS', 4))


# --- overrides added for MySQL/.env ---
import os as _os
from dotenv import load_dotenv as _load_dotenv

_load_dotenv(_os.path.join(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))), ".env"))

Config.SQLALCHEMY_DATABASE_URI = _os.getenv("DATABASE_URL", getattr(Config, "SQLALCHEMY_DATABASE_URI", None))
Config.JWT_SECRET_KEY = _os.getenv("JWT_SECRET", getattr(Config, "JWT_SECRET_KEY", "dev-jwt-secret"))
Config.JWT_SECRET = Config.JWT_SECRET_KEY
