import requests
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

# Adjust to wherever your Flask server is running locally
url = "http://127.0.0.1:5000/data"

try:
    res = requests.get(url)
    data = res.json()

    print(f"Total data points retrieved: {len(data)}")

    if len(data) >= 9:
        rssi_values = [d['rssi'] for d in data[:9]]  # sample grid
        grid = np.array(rssi_values).reshape(3,3)

        plt.imshow(grid)
        plt.colorbar()
        plt.title("Live WiFi Heatmap")
        plt.savefig('heatmap_output.png')
    else:
        print(f"Not enough data points yet. Found {len(data)}, need 9.")
        
except requests.exceptions.RequestException as e:
    print(f"Failed to connect to backend: {e}")
