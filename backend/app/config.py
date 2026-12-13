from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str
    redis_url: str
    smtp_host: str = "localhost"
    smtp_port: int = 1025
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_from: str = "GitHub Tracker <noreply@localhost>"
    smtp_tls: bool = False

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()