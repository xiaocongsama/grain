from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

_BACKEND_DIR = Path(__file__).resolve().parent.parent
_REPO_ROOT = _BACKEND_DIR.parent

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(
            str(_REPO_ROOT / ".env"),
            str(_BACKEND_DIR / ".env"),
        ),
        env_file_encoding="utf-8",
        extra="ignore",
    )
    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_user: str = "neo4j"
    neo4j_password: str = "changeme"  # 必须与 Neo4j 实例一致；docker-compose 默认同名变量

    # 阿里云百炼 / DashScope：设置 DASHSCOPE_API_KEY 后走真实模型与 embedding
    dashscope_api_key: str = ""

    # 本地 Ollama：用于备用或私有化推理（http://host:11434）
    ollama_base_url: str = "http://127.0.0.1:11434"
    ollama_model: str = "qwen2.5:latest"

    grpc_alert_listen: str = "0.0.0.0:50051"


settings = Settings()
