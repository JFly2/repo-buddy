from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL: str
    JWT_SECRET_KEY: str

    # GitHub integration values can be added once the GitHub App/webhook is configured.
    GITHUB_TOKEN: str | None = None
    GITHUB_WEBHOOK_SECRET: str | None = None

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
