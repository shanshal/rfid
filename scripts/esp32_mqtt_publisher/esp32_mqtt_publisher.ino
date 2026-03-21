#include <WiFi.h>
#include <PubSubClient.h>

const char* WIFI_SSID = "YOUR_WIFI_SSID";
const char* WIFI_PASSWORD = "YOUR_WIFI_PASSWORD";

// Use your broker machine LAN IP.
// Current backend host IP on wlan0 is 192.168.0.107.
// Do NOT use 127.0.0.1 here unless the broker runs on the ESP32 itself.
const char* MQTT_BROKER = "192.168.0.107";
const int MQTT_PORT = 1883;
const char* MQTT_CLIENT_ID = "esp32-publisher-01";
const char* MQTT_TOPIC = "hello/world";
const char* MQTT_USERNAME = "";
const char* MQTT_PASSWORD = "";

WiFiClient wifiClient;
PubSubClient mqttClient(wifiClient);

unsigned long lastPublishMs = 0;
const unsigned long PUBLISH_INTERVAL_MS = 5000;

void printNetworkDebug() {
  Serial.println("--- Network Debug ---");
  Serial.print("SSID: ");
  Serial.println(WiFi.SSID());
  Serial.print("ESP32 IP: ");
  Serial.println(WiFi.localIP());
  Serial.print("Gateway: ");
  Serial.println(WiFi.gatewayIP());
  Serial.print("Subnet: ");
  Serial.println(WiFi.subnetMask());
  Serial.print("DNS: ");
  Serial.println(WiFi.dnsIP());
  Serial.print("RSSI: ");
  Serial.println(WiFi.RSSI());
  Serial.print("Broker: ");
  Serial.print(MQTT_BROKER);
  Serial.print(":");
  Serial.println(MQTT_PORT);
  Serial.println("---------------------");
}

void connectWiFi() {
  WiFi.mode(WIFI_STA);
  WiFi.setSleep(false);

  Serial.print("Connecting WiFi to SSID: ");
  Serial.println(WIFI_SSID);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);

  while (WiFi.status() != WL_CONNECTED) {
    Serial.print(".");
    delay(500);
  }

  Serial.println();
  Serial.print("WiFi connected. ESP32 IP: ");
  Serial.println(WiFi.localIP());
  printNetworkDebug();
}

void connectMQTT() {
  while (!mqttClient.connected()) {
    Serial.print("Connecting MQTT to ");
    Serial.print(MQTT_BROKER);
    Serial.print(":");
    Serial.print(MQTT_PORT);
    Serial.println(" ...");

    bool connected = false;
    if (strlen(MQTT_USERNAME) > 0) {
      connected = mqttClient.connect(MQTT_CLIENT_ID, MQTT_USERNAME, MQTT_PASSWORD);
    } else {
      connected = mqttClient.connect(MQTT_CLIENT_ID);
    }

    if (connected) {
      Serial.println("MQTT connected.");
      Serial.print("MQTT client id: ");
      Serial.println(MQTT_CLIENT_ID);
      Serial.print("MQTT topic: ");
      Serial.println(MQTT_TOPIC);
      break;
    }

    Serial.print("MQTT connect failed, state=");
    Serial.println(mqttClient.state());
    Serial.println("Retrying in 2 seconds...");
    delay(2000);
  }
}

void setup() {
  Serial.begin(115200);
  delay(1000);
  Serial.println("Booting ESP32 MQTT publisher...");

  randomSeed((uint32_t)esp_random());

  connectWiFi();

  mqttClient.setServer(MQTT_BROKER, MQTT_PORT);
  connectMQTT();
}

void loop() {
  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("WiFi disconnected. Reconnecting...");
    connectWiFi();
  }

  if (!mqttClient.connected()) {
    Serial.print("MQTT disconnected, state=");
    Serial.println(mqttClient.state());
    printNetworkDebug();
    connectMQTT();
  }

  mqttClient.loop();

  const unsigned long now = millis();
  if (now - lastPublishMs >= PUBLISH_INTERVAL_MS) {
    lastPublishMs = now;

    const float fakeTempC = 20.0 + ((float)random(0, 150) / 10.0);
    const float fakeHumidity = 40.0 + ((float)random(0, 300) / 10.0);

    char payload[160];
    snprintf(
      payload,
      sizeof(payload),
      "{\"device_id\":\"esp32-01\",\"temp_c\":%.1f,\"humidity\":%.1f,\"uptime_ms\":%lu}",
      fakeTempC,
      fakeHumidity,
      now
    );

    const bool published = mqttClient.publish(MQTT_TOPIC, payload);
    if (published) {
      Serial.print("Published to ");
      Serial.print(MQTT_TOPIC);
      Serial.print(": ");
      Serial.println(payload);
    } else {
      Serial.print("Publish failed, state=");
      Serial.println(mqttClient.state());
    }
  }
}
