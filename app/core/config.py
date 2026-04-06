import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


def _to_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _to_list(value: str | None) -> tuple[str, ...]:
    if value is None:
        return ()
    items = [item.strip() for item in value.split(",") if item.strip()]
    return tuple(items)


@dataclass(frozen=True)
class Settings:
    app_name: str = os.getenv("APP_NAME", "College Backend API")
    app_version: str = os.getenv("APP_VERSION", "0.1.0")
    api_v1_prefix: str = os.getenv("API_V1_PREFIX", "/api/v1")
    debug: bool = _to_bool(os.getenv("DEBUG"), default=False)
    cors_origins: tuple[str, ...] = _to_list(
        os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
    )
    mqtt_enabled: bool = _to_bool(os.getenv("MQTT_ENABLED"), default=True)
    mqtt_host: str = os.getenv("MQTT_HOST", "127.0.0.1")
    mqtt_port: int = int(os.getenv("MQTT_PORT", "1883"))
    mqtt_topic: str = os.getenv("MQTT_TOPIC", "rfid/#")
    mqtt_topic_scan: str = os.getenv("MQTT_TOPIC_SCAN", "rfid/scan")
    mqtt_topic_status: str = os.getenv("MQTT_TOPIC_STATUS", "rfid/status")
    mqtt_username: str | None = os.getenv("MQTT_USERNAME")
    mqtt_password: str | None = os.getenv("MQTT_PASSWORD")
    mqtt_client_id: str = os.getenv("MQTT_CLIENT_ID", "college-backend-consumer")


settings = Settings()
