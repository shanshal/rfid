import json
import logging

import paho.mqtt.client as mqtt

from app.core.config import settings
from app.services.tracking_service import create_alert, ingest_scan, ingest_status

logger = logging.getLogger(__name__)


class MQTTIngestionService:
    def __init__(self) -> None:
        self._client: mqtt.Client | None = None
        self._running = False

    def start(self) -> None:
        if not settings.mqtt_enabled or self._running:
            return

        client = mqtt.Client(
            callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
            client_id=settings.mqtt_client_id,
        )
        if settings.mqtt_username:
            client.username_pw_set(settings.mqtt_username, settings.mqtt_password)

        client.reconnect_delay_set(min_delay=1, max_delay=30)
        client.on_connect = self._on_connect
        client.on_disconnect = self._on_disconnect
        client.on_message = self._on_message

        client.connect_async(settings.mqtt_host, settings.mqtt_port, 60)
        client.loop_start()
        self._client = client
        self._running = True
        logger.info("MQTT ingestion service started")

    def stop(self) -> None:
        if not self._running or self._client is None:
            return

        self._client.loop_stop()
        self._client.disconnect()
        self._running = False
        logger.info("MQTT ingestion service stopped")

    def _on_connect(self, client, userdata, flags, reason_code, properties) -> None:
        if reason_code == 0:
            client.subscribe(settings.mqtt_topic)
            logger.info("Subscribed to MQTT topic '%s'", settings.mqtt_topic)
            return

        create_alert(
            level="warning",
            title="MQTT Connect Warning",
            message=f"MQTT connection failed with reason code {reason_code}.",
        )

    def _on_disconnect(self, client, userdata, flags, reason_code, properties) -> None:
        if reason_code != 0:
            create_alert(
                level="warning",
                title="MQTT Disconnected",
                message=f"MQTT disconnected unexpectedly with reason code {reason_code}.",
            )

    def _on_message(self, client, userdata, msg) -> None:
        try:
            payload = json.loads(msg.payload.decode())
        except json.JSONDecodeError:
            create_alert(
                level="warning",
                title="Invalid MQTT Payload",
                message=f"Non-JSON payload received on topic '{msg.topic}'.",
            )
            return

        if msg.topic == settings.mqtt_topic_scan:
            self._handle_scan(payload)
            return

        if msg.topic == settings.mqtt_topic_status:
            self._handle_status(payload)

    def _handle_scan(self, payload: dict[str, object]) -> None:
        device_id = str(payload.get("device_id", "unknown-reader"))
        uid = payload.get("rfid_uid")
        if not isinstance(uid, str) or not uid.strip():
            create_alert(
                level="warning",
                title="Invalid Scan Payload",
                message="Scan payload missing 'rfid_uid'.",
            )
            return

        instrument_name = payload.get("instrument")
        room = payload.get("room")

        ingest_scan(
            device_id=device_id,
            rfid_uid=uid,
            instrument_name=instrument_name if isinstance(instrument_name, str) else None,
            room=room if isinstance(room, str) else None,
        )

    def _handle_status(self, payload: dict[str, object]) -> None:
        device_id = str(payload.get("device_id", "unknown-reader"))
        status = payload.get("status")
        if not isinstance(status, str) or not status.strip():
            create_alert(
                level="warning",
                title="Invalid Status Payload",
                message="Status payload missing 'status'.",
            )
            return

        ingest_status(device_id=device_id, status=status)
