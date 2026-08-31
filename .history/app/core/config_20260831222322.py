import os
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    app_name: str = "Agreement Risk Scanner API"
    environment: str = "development"
    database_url: str
    jwt_private_key_path: str = "secrets/jwt_private.pem"
    jwt_public_key_path: str = "secrets/jwt_public.pem"
    jwt_algorithm: str = "RS256"
    access_token_expire_minutes: int = 15
    refresh_token_expire_minutes: int = 10080
    cors_origins: str = "http://localhost:3000"

    @property
    def jwt_private_key(self) -> str:
        env_key = os.environ.get("JWT_PRIVATE_KEY")
        if env_key:
            return env_key.replace("\\n", "\n")

        path = BASE_DIR / self.jwt_private_key_path
        return path.read_text()

    @property
    def jwt_public_key(self) -> str:
        env_key = os.environ.get("JWT_PUBLIC_KEY")
        if env_key:
            return env_key.replace("\\n", "\n")

        path = BASE_DIR / self.jwt_public_key_path
        return path.read_text()

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


settings = Settings()
