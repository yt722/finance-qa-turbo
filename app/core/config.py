from pydantic_settings import BaseSettings
from typing import List, Optional


class Settings(BaseSettings):
    PROJECT_NAME: str = "金融智能问答风控系统"
    VERSION: str = "1.0.0"
    DEBUG: bool = True
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # Database
    DATABASE_URL: str = "mysql+aiomysql://root:password@localhost:3306/finance_qa"
    REDIS_URL: str = "redis://localhost:6379/0"

    # LLM API Keys
    DASHSCOPE_API_KEY: Optional[str] = None
    OPENAI_API_KEY: Optional[str] = None

    # Model Paths
    BASE_MODEL_PATH: str = "./models/base"
    LORA_MODEL_PATH: str = "./models/lora"
    BERT_MODEL_PATH: str = "./models/bert"
    ONNX_MODEL_PATH: str = "./models/onnx"

    # RAG
    VECTOR_DB_PATH: str = "./data/vector_db"
    EMBEDDING_MODEL: str = "BAAI/bge-large-zh"
    RAG_TOP_K: int = 5
    RAG_RERANK_TOP_K: int = 3

    # Agent
    MAX_ITERATIONS: int = 10
    AGENT_TIMEOUT: int = 30

    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
