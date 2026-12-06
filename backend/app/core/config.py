from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Vestrata API"
    database_url: str = "postgresql+psycopg://vestrata:vestrata@localhost:5432/vestrata"
    cors_origins: list[str] = ["http://localhost:5173"]
    jwt_secret_key: str = "change-this-secret-key-in-production"
    jwt_expire_minutes: int = 60 * 24 * 7
    google_client_id: str = ""


settings = Settings()
