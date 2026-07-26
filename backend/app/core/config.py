from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    PROJECT_NAME: str = "OperatorX"
    VERSION: str = "0.6.0"
    API_V1_STR: str = "/api/v1"

    # Super Admin (hozircha oddiy himoya)
    SUPER_ADMIN_USERNAME: str = "superadmin"
    SUPER_ADMIN_PASSWORD: str = "OpX_Super_2026_Secure!"
    SUPER_ADMIN_TOKEN: str = "opx-super-admin-token-7f3a9c2e1b8d4f6a"

    SUPPORTED_LANGUAGES: List[str] = ["uz", "ru", "en"]
    DEFAULT_LANGUAGE: str = "uz"
    SUPPORTED_VOICES: List[str] = ["male", "female"]
    DEFAULT_VOICE: str = "female"

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
