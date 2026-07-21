import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_base_url: str = os.getenv("OPENAI_BASE_URL", "")
    model: str = os.getenv("MODEL", "")
    host: str = os.getenv("WEBMEMORY_HOST", "127.0.0.1")
    port: int = int(os.getenv("WEBMEMORY_PORT", "8765"))


settings = Settings()
