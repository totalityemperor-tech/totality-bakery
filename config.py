from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "Totality Bakery API"
    database_url: str = "sqlite:///./totality_bakery.db"
    secret_key: str = "development-only-change-me"
    admin_email: str = "admin@totalitybakery.com"
    admin_password: str = "ChangeThisPassword123!"
    access_token_minutes: int = 720
    cors_origins: str = "http://localhost:5173"
    upload_dir: str = "uploads"
    max_upload_mb: int = 5
    whatsapp_number: str = "2348032050323"
    contact_email: str = "totalityemperor@gmail.com"
    openai_api_key: str = ""
    openai_model: str = "gpt-4.1-mini"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
