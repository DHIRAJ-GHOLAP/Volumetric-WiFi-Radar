# Volumetric Wi-Fi Radar & Intrusion Detection System

An advanced IoT Intelligence tool that transforms cheap microcontrollers (like the ESP8266) into a high-frequency volumetric radar swarm. By analyzing Wi-Fi signal interference, it can detect physical movement through a radar field while concurrently monitoring the local network for unauthorized rogue devices using an Intrusion Detection System (IDS).

## 🚀 Features

*   **High-Frequency Volumetric Radar:** Utilizes ESP8266 nodes to extract sub-second RSSI (Received Signal Strength Indicator) telemetry from target networks, operating at a ~10ms sweep frequency.
*   **Z-Score Mathematical Prediction:** Uses Exponential Moving Averages (EMA), True Baseline calculations, and Room Variance Extraction to mathematically calculate local turbulence and signal drop, converting raw noise into physical movement alerts ("CLEAR", "MINOR ANOMALY", "MAJOR INTERFERENCE").
*   **Shadow Network Sniffing Daemon:** A background thread continuously sweeps the ARP tables to map active IP/MAC addresses without broadcasting noisy standard scans.
*   **IDS & Hardware Fingerprinting:** Any unauthorized MAC address that connects and isn't on the `AUTHORIZED_WHITELIST` triggers an immediate lookup against `macvendors.com` to identify the device manufacturer.
*   **Discord Webhook Integration:** Pushes persistent, dynamic state-machine data directly to Discord. Emits `@everyone` Text-To-Speech (TTS) strikes when the IDS detects a bogey or when a major radar tripwire is severed.
*   **Master Control Command Center:** A hacker-themed, dark mode web dashboard powered by Flask, real-time push analytics (`Socket.IO`), and 60 FPS hardware telemetry rendering (`Chart.js`). Features live multi-node waveform charts.

## 📁 System Architecture

The project is segmented into three primary components:

### 1. Sensor Nodes (`/esp32/wifi_scanner`)
Written in C++ for the ESP8266. This is the "Drone" firmware.
*   Connects to the operational Wi-Fi.
*   Scans exclusively for the `targetNetwork` string.
*   Blasts telemetry payload packs (SSID, RSSI, Node ID) to the Master Server.

### 2. Processing Engine (`/backend/app.py`)
Python Flask server acting as the intelligence core.
*   **Data Ingestion:** Catches hardware POST requests and stores telemetry persistently in MongoDB.
*   **Volumetric Math:** Executes real-time Z-score drop math to filter signal noise from true physical interference.
*   **Arp Sniffing:** Powers the network reconnaissance thread.
*   **Discord Uplink:** Manages the API calls to push intelligence out to mobile devices.

### 3. Master Control Dashboard (`/backend/templates/index.html`)
The frontend command center.
*   Connects natively via WebSockets for sub-millisecond data updates.
*   Draws visual representations of "True Baseline" vs "Active Drop".
*   Lists all dynamically identified active network targets.

## 🛠️ Installation & Deployment

### Backend (Docker Compose)
The fastest way to deploy the intelligence core is via Docker.

1.  Make sure Docker and Docker Compose are installed.
2.  Navigate to the project root directory.
3.  Deploy the stack:
    ```bash
    docker-compose up -d --build
    ```
This spins up the Flask intelligence core and the MongoDB database. The Master Control Panel will be accessible at `http://localhost:5000`.

### Node Firmware (ESP8266)
1.  Open `/esp32/wifi_scanner/wifi_scanner.ino` in the Arduino IDE.
2.  Update the network credentials:
    ```cpp
    const char* ssid = "YourWiFiName";
    const char* password = "YourWiFiPassword";
    ```
3.  Update the `targetNetwork` to the specific SSID you want the radar to bounce off of.
4.  Update the `serverName` to point to the IP address of the machine running your Docker container.
    ```cpp
    const char* serverName = "http://<YOUR_SERVER_IP>:5000/upload";
    ```
5.  Flash the firmware to your ESP8266 module.

## ⚙️ Configuration Notes

*   **IDS Whitelist:** Inside `backend/app.py`, modify the `AUTHORIZED_WHITELIST` array to include the MAC addresses of your known, safe devices. This stops the Discord engine from spam-pinging your own phone.
*   **Discord Webhook:** Inside `backend/app.py`, update `DISCORD_WEBHOOK_URL` to point to your own Discord channel's integration webhook.

## ⚖️ Disclaimer
This project handles continuous local network monitoring and arp table interactions. Ensure you have explicit authorization to deploy volumetric radar and network sniffing arrays on your operating network.
