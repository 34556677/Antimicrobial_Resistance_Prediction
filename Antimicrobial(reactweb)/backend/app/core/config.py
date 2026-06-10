from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "AMR-Insight"
    VERSION: str = "1.0.0"

    DATABASE_URL: str = "sqlite:///./app.db"

    SECRET_KEY: str = "CHANGE_THIS_IN_PRODUCTION"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24

    class Config:
        env_file = ".env"

settings = Settings()
