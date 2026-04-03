#include <ESP8266WiFi.h>
#include <ESP8266HTTPClient.h>

const char* ssid = "YOUR_SSID_HERE";
const char* password = "YOUR_PASSWORD_HERE";

const char* targetNetwork = "Home"; // Only track this exact network!

const char* serverName = "http://192.168.0.110:5000/upload";

WiFiClient client;

void setup() {
  Serial.begin(115200);
  delay(1000);

  WiFi.begin(ssid, password);

  while (WiFi.status() != WL_CONNECTED) {
    delay(1000);
    Serial.println("Connecting to WiFi...");
  }

  Serial.println("Connected to WiFi!");
}

void loop() {
  int n = WiFi.scanNetworks();

  if (WiFi.status() == WL_CONNECTED) {
    for (int i = 0; i < n; i++) {
      if (WiFi.SSID(i) == targetNetwork) {
        HTTPClient http;

        http.begin(client, serverName);
        http.addHeader("Content-Type", "application/json");

        String node_id = "NODE_ALPHA";
        String json = "{\"node_id\":\"" + node_id + "\",\"ssid\":\"" + WiFi.SSID(i) +
                      "\",\"rssi\":" + String(WiFi.RSSI(i)) + "}";

        int httpResponseCode = http.POST(json);

        Serial.print("Sent target: ");
        Serial.print(WiFi.SSID(i));
        Serial.print(" | HTTP Code: ");
        Serial.println(httpResponseCode);

        http.end();
        // Remove inner delay entirely for maximum speed
      }
    }
  }

  // Turn it into an active high-frequency radar
  // 10ms delay gives us a hyper-dense radar field (Weapons-grade)
  delay(10);
}
