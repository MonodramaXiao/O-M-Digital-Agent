from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    SECRET_KEY: str = "change-me-in-production-secret-key-32chars"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 8

    # Ollama 配置
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "qwen2.5-coder:7b"

    # ChromaDB 持久化路径
    CHROMA_PERSIST_DIR: str = "./chroma_db"

    # 嵌入模型（本地，首次运行自动下载）
    EMBED_MODEL: str = "BAAI/bge-small-zh-v1.5"

    DATABASE_URL: str = "sqlite:///./ops.db"

    class Config:
        env_file = ".env"

settings = Settings()
