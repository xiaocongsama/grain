from typing import List, Union
from pydantic import AnyHttpUrl, field_validator
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "粮食仓储智能感知与安全管控平台"
    
    # CORS
    BACKEND_CORS_ORIGINS: List[AnyHttpUrl] = ["http://localhost:5173"]

    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> Union[List[str], str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)

    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./grain_management.db"

    # DashScope (Alibaba Bailian)
    DASHSCOPE_API_KEY: str = ""

    # Qdrant Vector DB Config
    QDRANT_URL: str = "http://localhost:6333"
    QDRANT_API_KEY: str = ""
    QDRANT_COLLECTION_NAME: str = "grain_knowledge"

    # MQTT（订阅边缘设备上报；可用环境变量覆盖）
    MQTT_ENABLED: bool = True
    MQTT_HOST: str = "175.24.227.49"
    MQTT_PORT: int = 1883
    MQTT_USERNAME: str | None = "admin"
    MQTT_PASSWORD: str | None = "public"
    # 订阅通配，例如 granary/+/telemetry 对应设备 topic granary/<driver_id>/telemetry
    MQTT_TOPIC: str = "granary/+/telemetry"
    MQTT_CLIENT_ID: str = "grain-backend-mqtt"
    # driver_id -> bin_id，MQTT 才会同步写入 env_data / gas_data，前端「实时」卡片才有数据
    MQTT_DRIVER_BIN_MAP: str = '{"m2Yc2W_user01": 1}'

    # Logging Switches
    LOG_SQL: bool = False
    LOG_MQTT: bool = False
    LOG_QDRANT: bool = False

    class Config:
        case_sensitive = True
        env_file = ".env"

settings = Settings()
