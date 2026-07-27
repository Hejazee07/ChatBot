from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # Database Config
    DATABASE_URL: str
    
    # JWT Auth Config
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 10080 
    
    # AI Provider Keys
    MISTRAL_API_KEY: str
    GEMINI_API_KEY: str
    LLAMA_API_KEY: str

    # Tells Pydantic to read from the .env file in the root folder
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

settings = Settings()