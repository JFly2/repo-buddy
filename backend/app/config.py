from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL: str
    JWT_SECRET_KEY: str

    GITHUB_TOKEN: str | None = None
    GITHUB_WEBHOOK_SECRET: str | None = None

    OPENAI_API_KEY: str
    OPENAI_MODEL: str = "gpt-5.6-terra"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
