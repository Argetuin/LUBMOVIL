import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    LUBMOVIL_BCV_API_KEY: str = ""

    class Config:
        env_file = ".env"

settings = Settings()
