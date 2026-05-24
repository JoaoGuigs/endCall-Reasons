from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    db_host: str = Field(validation_alias="DATABASE_HOST")
    db_port: int = Field(validation_alias="DATABASE_PORT")
    db_user: str = Field(validation_alias="DATABASE_USER")
    db_password: str = Field(validation_alias="DATABASE_PASSWORD")
    db_name: str = Field(validation_alias="DATABASE_NAME")
    api_key: str = Field(validation_alias="API_KEY")
    redis_url: str = Field(default="redis://localhost:6379/0", validation_alias="REDIS_URL")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

# Cria uma variável global "settings" com todas as senhas prontas para usar
settings = Settings()