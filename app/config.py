from pydantic import SecretStr
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    OPENAI_API_KEY: SecretStr = SecretStr("my-secret-api-key")
    OPENAI_BASE_URL: str = "http://localhost:11434/v1"
    OPENAI_MODEL: str = "gpt-oss:latest"


settings = Settings()
