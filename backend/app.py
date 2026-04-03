import io
import os
import time
import requests
import statistics
import datetime
import subprocess
import threading
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from flask import Flask, request, jsonify, render_template, send_file
from flask_socketio import SocketIO
from pymongo import MongoClient

app = Flask(__name__)
# Enable SocketIO for real-time pushing
socketio = SocketIO(app, cors_allowed_origins="*")

# MongoDB Setup
MONGO_URI = os.environ.get('MONGO_URI', 'mongodb://localhost:27017/')
try:
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=2000)
    db = client['iot_database']
    scans_collection = db['scans']
    # Check connection
    client.server_info() 
    db_connected = True
except Exception as e:
    print(f"⚠️ MongoDB not connected: {e}")
    db_connected = False

# Fallback memory just in case DB drops
# LEVEL 12: Multi-Node Swarm Dictionary
data_store = {}

# LEVEL 6: Discord API & Cooldown Configuration
DISCORD_WEBHOOK_URL = 'https://discord.com/api/webhooks/your_webhook_here'
discord_message_ids = {}
discord_last_states = {}

# LEVEL 12: IDS Authorized MAC Whitelist
AUTHORIZED_WHITELIST = ['54:3a:d6:fb:d4:19', 'c0:06:c3:34:80:8a', '4c:eb:d6:1f:ae:78']
ghosts_triggered = set()

# LEVEL 8: Background Network Reconnaissance Thread
active_network_clients = "Scanning network..."
active_client_count = 0
mac_vendor_cache = {}

def network_sniffing_daemon():
    global active_network_clients, active_client_count
    while True:
        try:
            # Ghost passive sweep on Kali's ARP table 
            result = subprocess.run(['ip', 'neigh'], text=True, capture_output=True, timeout=5)
            lines = result.stdout.strip().split('\n')
            
            macs = []
            for line in lines:
                parts = line.split()
                if len(parts) >= 5 and "lladdr" in parts:
                    mac_index = parts.index("lladdr") + 1
                    status = parts[-1]
                    # Filter out dead ghosts
                    if status in ["REACHABLE", "STALE", "DELAY", "PROBE"]:
                        macs.append(parts[mac_index])
            
            unique_macs = list(set(macs))
            active_client_count = len(unique_macs)
            
            if active_client_count > 0:
                formatted_macs = []
                for m in unique_macs[:8]: # Stop payload string from getting too huge
                    vendor = "Ghost Device"
                    if m in mac_vendor_cache:
                        vendor = mac_vendor_cache[m]
                    else:
                        try:
                            # OS Fingerprint! Look up the physical manufacturer of this piece of hardware
                            r = requests.get(f"https://api.macvendors.com/{m}", timeout=2)
                            if r.status_code == 200:
                                vendor = r.text[:20] + "..." if len(r.text) > 20 else r.text
                                mac_vendor_cache[m] = vendor
                            time.sleep(1) # Prevent API rate limits
                        except Exception:
                            pass
                            
                    if m not in AUTHORIZED_WHITELIST and m not in ghosts_triggered:
                        ghosts_triggered.add(m)
                        try:
                            # Bypass all patches, drop an immediate mobile Ping payload!
                            alarm = {"content": f"@everyone 🚨 **IDS TRIGGERED: UNAUTHORIZED BOGEY CONNECTED** (`{m}` - {vendor})", "tts": True}
                            requests.post(DISCORD_WEBHOOK_URL, json=alarm, timeout=2)
                        except: pass
                        
                    formatted_macs.append(f"💻 `{m}` **[{vendor}]**")
                    
                active_network_clients = "\n".join(formatted_macs)
                if active_client_count > 8:
                    active_network_clients += f"\n*...and {active_client_count - 8} more ghost clients.*"
            else:
                active_network_clients = "No active broadcasts."
                
        except Exception:
            active_network_clients = "Sniff protocol failed."
        
        # Recon every 15 seconds so we don't crash Kali's IP tables
        time.sleep(15)

# Ignite the background shadow thread
threading.Thread(target=network_sniffing_daemon, daemon=True).start()

@app.route('/')
def dashboard():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload():
    data = request.json
    if not data:
        return jsonify({"status": "failed"}), 400
        
    rssi = int(data.get('rssi', 0))
    ssid = data.get('ssid', 'UNKNOWN')
    node_id = data.get('node_id', 'NODE_ALPHA')
    
    if node_id not in data_store:
        data_store[node_id] = []
        
    data_store[node_id].append(data)
    node_array = data_store[node_id]
    
    # LEVEL 2: Store in MongoDB for permanent analytics
    if db_connected:
        scans_collection.insert_one(data.copy())

    # LEVEL 7: Z-Score Auto-Tuning Mathematical Filtering
    prediction = "CALIBRATING FILTER..."
    ui_telemetry = None
    
    # Need 50 pings to accurately calculate volatility and smooth moving averages
    if len(node_array) >= 50:
        # 1. Exponential Moving Average (EMA)
        recent_rssi = [int(d.get('rssi', -100)) for d in node_array[-15:]]
        ema = recent_rssi[0]
        alpha = 0.35 # High-tension snap coefficient
        for val in recent_rssi[1:]:
            ema = (val * alpha) + (ema * (1 - alpha))
        smoothed_rssi = ema
        
        # 2. Absolute True Baseline
        history_len = min(len(node_array), 500)
        recent_history = [int(d.get('rssi', -100)) for d in node_array[-history_len:]]
        true_baseline = statistics.median(recent_history)
        
        # 3. Environmental Variance Profiling
        baseline_mean = sum(recent_history) / len(recent_history)
        baseline_variance = sum((x - baseline_mean) ** 2 for x in recent_history) / len(recent_history)
        baseline_std_dev = max(baseline_variance ** 0.5, 0.2)
            
        # Immediate local turbulence
        volatility_slice = [int(d.get('rssi', -100)) for d in node_array[-30:]]
        mean_vol = sum(volatility_slice) / len(volatility_slice)
        variance = sum((x - mean_vol) ** 2 for x in volatility_slice) / len(volatility_slice)
        std_dev = variance ** 0.5
        
        # 4. Z-Score Extraction
        drop = true_baseline - smoothed_rssi
        z_score_drop = drop / baseline_std_dev
        z_score_turbulence = std_dev / baseline_std_dev
        
        # Hyper-Accurate Z-Score Thresholds
        if drop >= 4.0 or z_score_drop >= 4.0 or z_score_turbulence >= 3.0:
            prediction = "MAJOR INTERFERENCE"
        elif drop >= 1.5 or z_score_drop >= 2.0 or z_score_turbulence >= 1.8:
            prediction = "MINOR ANOMALY"
        else:
            prediction = "CLEAR"
            
        ui_telemetry = {
            "baseline": f"{true_baseline:.1f} dBm",
            "variance": f"{baseline_std_dev:.2f} σ",
            "turbulence": f"{std_dev:.2f} σ",
            "drop": f"{drop:.1f} dBm"
        }
            
        # Persistent Discord State-Machine Dashboard
        discord_message_id = discord_message_ids.get(node_id)
        discord_last_state = discord_last_states.get(node_id)
        
        if discord_message_id is None or prediction != discord_last_state:
            try:
                current_time = datetime.datetime.now().strftime("%Y-%m-%d %I:%M:%S %p")
                
                # Dynamic UI Generation for Mobile Discord Embed
                if prediction == "CLEAR":
                    embed_color = 3066993 # Hacker Green
                    status_title = "🟢 SECURE: ROOM CLEAR"
                    status_desc = "No anomalies in the volumetric field. Scanning baseline..."
                    drop_val = "0.0 dBm"
                elif prediction == "MINOR ANOMALY":
                    embed_color = 16753920 # Orange Warning
                    status_title = "⚠️ MINOR ANOMALY"
                    status_desc = "Soft interference detected. Target grazing the radar field."
                    drop_val = f"-{drop:.1f} dBm"
                else:
                    embed_color = 16711680 # Critical Red
                    status_title = "🚨 MAJOR INTERFERENCE"
                    status_desc = "Primary target activity verified. Main tripwire severed."
                    drop_val = f"-{drop:.1f} dBm"
                
                discord_data = {
                    "embeds": [{
                        "title": f"⚡ TACTICAL UI UPLINK - {node_id}",
                        "color": embed_color,
                        "fields": [
                            {
                                "name": "📡 RADAR STATUS",
                                "value": f"**{status_title}**\n{status_desc}",
                                "inline": False
                            },
                            {
                                "name": "🎛️ DEGRADATION",
                                "value": f"`{drop_val}`",
                                "inline": True
                            },
                            {
                                "name": "🌪️ TURBULENCE",
                                "value": f"`{std_dev:.2f} σ`",
                                "inline": True
                            },
                            {
                                "name": "📈 ADVANCED MEASURE",
                                "value": f"> **Raw Ping:** `{rssi} dBm`\n> **Smooth Line:** `{smoothed_rssi:.1f} dBm`",
                                "inline": False
                            },
                            {
                                "name": f"🖧 ACTIVE HOSTS ({active_client_count} DEVICES)",
                                "value": active_network_clients,
                                "inline": False
                            }
                        ],
                        "footer": {
                            "text": f"SYS CLOCK // {current_time}"
                        }
                    }]
                }
                
                if discord_message_id is None:
                    # Initial Boot: Send new embed to establish the persistent anchor
                    response = requests.post(DISCORD_WEBHOOK_URL + "?wait=true", json=discord_data, timeout=5)
                    if response.status_code in [200, 201]:
                        discord_message_ids[node_id] = response.json().get('id')
                        discord_last_states[node_id] = prediction
                else:
                    # State Change: Patch the existing active embed
                    edit_url = f"{DISCORD_WEBHOOK_URL}/messages/{discord_message_id}"
                    response = requests.patch(edit_url, json=discord_data, timeout=5)
                    if response.status_code == 404:
                        discord_message_ids.pop(node_id, None) # User deleted our message, rebuild the anchor
                    else:
                        # TACTICAL NATIVE NOTIFICATION ALARM
                        # If they just breached, bypass silent patch and FORCE a noisy mobile push ping + Text-To-Speech bot!
                        if prediction == "MAJOR INTERFERENCE" and discord_last_state != "MAJOR INTERFERENCE":
                            alarm_payload = {
                                "content": f"@everyone 🚨 **WARNING. TARGET HAS BREACHED {node_id} TRIPWIRE.**",
                                "tts": True
                            }
                            requests.post(DISCORD_WEBHOOK_URL, json=alarm_payload, timeout=3)
                            
                        discord_last_states[node_id] = prediction
                        
            except Exception as e:
                print("Discord Strike Failed: ", e)
        
    # LEVEL 3: Smart Alerts System
    alert_triggered = False
    alert_message = ""
    if rssi < -80:
        alert_triggered = True
        alert_message = f"CRITICAL: Signal strength degrading ({rssi} dBm) for {ssid}"
    elif ssid == "UNKNOWN" or ssid == "":
        alert_triggered = True
        alert_message = f"WARNING: Unknown ghost device detected bouncing signal."

    # LEVEL 1: Emit DB and Analytics payload directly to UI
    payload = {
        "node_id": node_id,
        "data": data,
        "alert": alert_message if alert_triggered else None,
        "prediction": prediction,
        "telemetry": ui_telemetry,
        "hosts": active_network_clients,
        "hosts_count": active_client_count
    }
    socketio.emit('new_data', payload)
    
    return jsonify({"status": "received"})

@app.route('/data')
def get_data():
    return jsonify({"error": "Deprecated for Multi-Node"})

@app.route('/heatmap.png')
def generate_heatmap():
    return jsonify({"error": "Deprecated. Chart.js fully integrated."})

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5000, allow_unsafe_werkzeug=True)
