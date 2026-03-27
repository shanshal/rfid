#!/usr/bin/env python3
import os
import sys
import time
from pathlib import Path

import paho.mqtt.client as mqtt
from dotenv import load_dotenv


load_dotenv(Path(__file__).resolve().parents[2] / ".env")

HOST = os.getenv("MQTT_HOST", "127.0.0.1")
PORT = int(os.getenv("MQTT_PORT", "1883"))
TOPIC = os.getenv("MQTT_TOPIC", "rfid/#")
USERNAME = os.getenv("MQTT_USERNAME")
PASSWORD = os.getenv("MQTT_PASSWORD")


def on_connect(client, userdata, flags, reason_code, properties):
    client.subscribe(TOPIC)
    print(f"Subscribed to '{TOPIC}'. Waiting for message...")


def emit_scan_sound():
    sys.stdout.write("\a")
    sys.stdout.flush()


def on_message(client, userdata, msg):
    if msg.topic.endswith("/scan"):
        emit_scan_sound()
    print(msg.payload.decode())


if __name__ == "__main__":
    client = mqtt.Client(callback_api_version=mqtt.CallbackAPIVersion.VERSION2)
    if USERNAME:
        client.username_pw_set(USERNAME, PASSWORD)

    client.on_connect = on_connect
    client.on_message = on_message

    while True:
        try:
            print(f"Connecting to MQTT broker at {HOST}:{PORT}...")
            client.connect(HOST, PORT, 60)
            client.loop_forever()
        except KeyboardInterrupt:
            print("Stopped subscriber")
            break
        except OSError as error:
            print(f"Connection failed: {error}. Retrying in 3 seconds...")
            time.sleep(3)
