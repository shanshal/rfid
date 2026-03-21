ESP32 MQTT Publisher

Required Arduino libraries:
- PubSubClient (by Nick O'Leary)

Setup:
1) Open esp32_mqtt_publisher.ino in Arduino IDE.
2) Set WIFI_SSID and WIFI_PASSWORD.
3) Set MQTT_BROKER to your broker IP/hostname.
   - If broker runs on your laptop/PC, use that machine LAN IP (for example 192.168.1.50).
   - Do not use 127.0.0.1 for ESP32.
4) Keep MQTT_PORT as 1883 unless your broker uses another port.
5) Upload to ESP32.

Backend utility subscriber defaults:
- MQTT_HOST=127.0.0.1
- MQTT_PORT=1883
- MQTT_TOPIC=hello/world

To read ESP32 messages in your backend project terminal:
python app/utils/subscriber.py
