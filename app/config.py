from pydantic_settings import BaseSettings
from pydantic import Field
import os

class Settings(BaseSettings):
    google_api_key: str = Field(..., env="GOOGLE_API_KEY")
    milvus_host: str = Field(default="localhost", env="MILVUS_HOST")
    milvus_port: str = Field(default="19530", env="MILVUS_PORT")
    debug: bool = Field(default=True, env="DEBUG")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

# Create settings instance
settings = Settings()