#include <WiFi.h>
#include <PubSubClient.h>
#include <SPI.h>
#include <MFRC522.h>

// WiFi credentials
const char* WIFI_SSID = "Ts1000";
const char* WIFI_PASSWORD = "20004000";

// MQTT broker settings
const char* MQTT_BROKER = "192.168.0.125";
const int MQTT_PORT = 1883;
const char* MQTT_CLIENT_ID = "esp32-rfid-publisher";

const char* MQTT_TOPIC_SCAN = "rfid/scan";
const char* MQTT_TOPIC_STATUS = "rfid/status"; // heartbeat topic

// RFID pins
#define RST_PIN 22
#define SS_PIN 5

WiFiClient wifiClient;
PubSubClient mqttClient(wifiClient);
MFRC522 rfid(SS_PIN, RST_PIN);

// Heartbeat timing
unsigned long lastHeartbeat = 0;
const long heartbeatInterval = 5000; // 5 seconds

void connectWiFi() {
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  Serial.print("Connecting to WiFi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("\nWiFi connected, IP: " + WiFi.localIP().toString());
}

void connectMQTT() {
  while (!mqttClient.connected()) {
    Serial.print("Connecting to MQTT...");
    if (mqttClient.connect(MQTT_CLIENT_ID)) {
      Serial.println("connected!");
    } else {
      Serial.print("failed, state=");
      Serial.println(mqttClient.state());
      delay(2000);
    }
  }
}

void setup() {
  Serial.begin(115200);

  SPI.begin(18, 19, 23, SS_PIN); // Important for ESP32
  rfid.PCD_Init();

  // Check RFID version
  byte v = rfid.PCD_ReadRegister(rfid.VersionReg);
  Serial.print("MFRC522 Version: 0x");
  Serial.println(v, HEX);

  connectWiFi();
  mqttClient.setServer(MQTT_BROKER, MQTT_PORT);
  connectMQTT();

  Serial.println("System ready. Scan RFID or wait for heartbeat...");
}

void loop() {
  if (WiFi.status() != WL_CONNECTED) connectWiFi();
  if (!mqttClient.connected()) connectMQTT();
  mqttClient.loop();

  // Heartbeat publish
  if (millis() - lastHeartbeat > heartbeatInterval) {
    lastHeartbeat = millis();

    const char* heartbeatMsg = "{\"device_id\":\"esp32-01\",\"status\":\"alive\"}";
    mqttClient.publish(MQTT_TOPIC_STATUS, heartbeatMsg);

    Serial.println("Heartbeat sent");
  }

  // RFID scan publish
  if (rfid.PICC_IsNewCardPresent() && rfid.PICC_ReadCardSerial()) {
    Serial.print("Tag UID: ");

    String uidStr = "";
    for (byte i = 0; i < rfid.uid.size; i++) {
      Serial.print(rfid.uid.uidByte[i], HEX);
      uidStr += String(rfid.uid.uidByte[i], HEX);
    }
    Serial.println();

    uidStr.toUpperCase();

    char payload[128];
    snprintf(payload, sizeof(payload),
             "{\"device_id\":\"esp32-01\",\"rfid_uid\":\"%s\"}",
             uidStr.c_str());

    mqttClient.publish(MQTT_TOPIC_SCAN, payload);

    Serial.print("Published: ");
    Serial.println(payload);

    rfid.PICC_HaltA();
    rfid.PCD_StopCrypto1();
  }
}
