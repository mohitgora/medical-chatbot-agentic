
import os
import certifi
from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict

# --- AUTOMATIC SSL FIX FOR CONDA/PYTHON ENVIRONMENTS ---

ssl_cert = os.environ.get("SSL_CERT_FILE")

if ssl_cert and not os.path.exists(ssl_cert):
    os.environ["SSL_CERT_FILE"] = certifi.where()

elif not ssl_cert:
    os.environ["SSL_CERT_FILE"] = certifi.where()

# -----------------------------------------------------

# Load environment variables
load_dotenv()


class Settings(BaseSettings):

    # API Keys
    google_api_key: str = ""
    pinecone_api_key: str = ""
    tavily_api_key: str = ""

    # Pinecone Index
    pinecone_index: str = "medical-chatbot"

    # Google Gemini Models
    google_chat_model: str = "gemini-3.5-flash-lite"
    google_embed_model: str = "gemini-embedding-001"
    google_vision_model: str = "gemini-3.5-flash-lite"

    # Application Security
    api_token: str = ""

    # CORS Configuration
    allowed_origins: str = "http://localhost:8000,http://127.0.0.1:8000"

    # Environment File Configuration
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )


settings = Settings()
