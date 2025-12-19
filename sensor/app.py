import time
import random
import psutil
from prometheus_client import start_http_server, Counter, Gauge
from flask import Flask

app = Flask(__name__)

# ---------------- Metrics ----------------
REQUESTS = Counter('sensor_requests_total', 'Total sensor read requests')
FAILED_EVENTS = Counter('sensor_failed_events_total', 'Total failed sensor events')
CPU_USAGE = Gauge('sensor_cpu_usage_percent', 'CPU usage percentage')
MEMORY_USAGE = Gauge('sensor_memory_mb', 'Memory usage in MB')

# ------------- Sensor Simulation -------------
def read_sensor():
    REQUESTS.inc()
    if random.random() < 0.05:  # 5% chance of failure
        FAILED_EVENTS.inc()

def update_system_metrics():
    CPU_USAGE.set(psutil.cpu_percent())
    MEMORY_USAGE.set(psutil.virtual_memory().used / 1024 / 1024)  # MB

# ------------- Flask Routes -------------
@app.route("/")
def home():
    return "Sensor is running!"

# ------------- Main -------------
if __name__ == "__main__":
    # Start Prometheus metrics server on a different port
    start_http_server(8001)

    # Background metrics loop using threading
    import threading
    def metrics_loop():
        while True:
            read_sensor()
            update_system_metrics()
            time.sleep(1)
    t = threading.Thread(target=metrics_loop, daemon=True)
    t.start()

    # Start Flask server on port 8000
    app.run(host="0.0.0.0", port=8000)
