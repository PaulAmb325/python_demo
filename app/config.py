from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = (
        "postgresql+asyncpg://todo_user:todo_password@localhost:5433/todo_db"
    )

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()
