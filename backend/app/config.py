from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./appzeon.db"
    SECRET_KEY: str = "replace-with-a-strong-256-bit-secret-key"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 120
    CORS_ORIGINS: str = "http://localhost:3000"

    class Config:
        env_file = "../.env"
        extra = "ignore"


settings = Settings()
