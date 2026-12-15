from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg2://postgres:postgres@localhost:5432/stocks"
    market_provider: str = "mock"  # mock | finnhub
    finnhub_api_key: str = ""
    quote_ttl: int = 30
    candle_ttl: int = 900
    news_ttl: int = 600
    alert_check_seconds: int = 30
    cors_origins: str = "http://localhost:5173"


settings = Settings()
