#!/usr/bin/env python3
import json
import os
from pathlib import Path
import sys

import paho.mqtt.client as mqtt
from dotenv import load_dotenv


load_dotenv(Path(__file__).resolve().parents[2] / ".env")

HOST = os.getenv("MQTT_HOST", "127.0.0.1")
PORT = int(os.getenv("MQTT_PORT", "1883"))
TOPIC = os.getenv("MQTT_TOPIC_SCAN") or os.getenv("MQTT_TOPIC") or "rfid/scan"
USERNAME = os.getenv("MQTT_USERNAME")
PASSWORD = os.getenv("MQTT_PASSWORD")
DEVICE_ID = os.getenv("MQTT_DEVICE_ID", "esp32-01")


def normalize_uid(uid: str) -> str:
    return uid.replace(" ", "").upper()


def build_payload(uid: str) -> str:
    return json.dumps({"device_id": DEVICE_ID, "rfid_uid": normalize_uid(uid)})


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python app/utils/publisher.py '<UID>'")
        print("Example: python app/utils/publisher.py '2E D0 2C 1F'")
        raise SystemExit(1)

    payload = build_payload(sys.argv[1])
    client = mqtt.Client()
    if USERNAME:
        client.username_pw_set(USERNAME, PASSWORD)

    print(f"Connecting to MQTT broker at {HOST}:{PORT}...")
    client.connect(HOST, PORT, 60)
    client.loop_start()

    result = client.publish(TOPIC, payload, qos=1)
    result.wait_for_publish()

    client.loop_stop()
    client.disconnect()
    print(f"Published: {payload}")
