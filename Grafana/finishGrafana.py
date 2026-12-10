
import requests
import time

grafana_url = "http://localhost:3000"
auth = ("admin", "admin")

# Wait until Grafana is ready
for attempt in range(10):
    try:
        response = requests.get(
            f"{grafana_url}/api/health", timeout=10
        )
        if response.status_code == 200:
            break
    except requests.RequestException:
        pass
    time.sleep(5)
else:
    raise SystemExit("Grafana is not responding.")

print("Grafana is healthy.")

# Step 1: Add Loki data source if missing
check = requests.get(
    f"{grafana_url}/api/datasources/name/Loki",
    auth=auth, timeout=15
)

if check.status_code == 404:
    loki_ds = {
        "name": "Loki",
        "type": "loki",
        "url": "http://loki:3100",
        "access": "proxy"
    }

    response = requests.post(
        f"{grafana_url}/api/datasources",
        auth=auth, json=loki_ds, timeout=20
    )
    print("Loki:", response.status_code, response.text)
else:
    print("Loki data source already exists.")

# Step 2: Create the four-panel dashboard
dashboard = {
    "dashboard": {
        "id": None,
        "title": "Monitoring Lab Dashboard",
        "panels": [
            {
                "title": "CPU Usage",
                "type": "graph",
                "datasource": "Prometheus",
                "targets": [
                    {"expr": "rate(node_cpu_seconds_total[1m])"}
                ],
                "gridPos": {"x": 0, "y": 0, "w": 12, "h": 8}
            },
            {
                "title": "Memory Usage",
                "type": "graph",
                "datasource": "Prometheus",
                "targets": [
                    {"expr": "node_memory_MemAvailable_bytes"}
                ],
                "gridPos": {"x": 12, "y": 0, "w": 12, "h": 8}
            },
            {
                "title": "Disk I/O",
                "type": "graph",
                "datasource": "Prometheus",
                "targets": [
                    {
                        "expr":
                        "rate(node_disk_io_time_seconds_total[1m])"
                    }
                ],
                "gridPos": {"x": 0, "y": 8, "w": 12, "h": 8}
            },
            {
                "title": "Application Errors",
                "type": "logs",
                "datasource": "Loki",
                "targets": [
                    {"expr": '{app="myapp"} |= "ERROR"'}
                ],
                "gridPos": {"x": 12, "y": 8, "w": 12, "h": 8}
            }
        ]
    },
    "overwrite": True
}

response = requests.post(
    f"{grafana_url}/api/dashboards/db",
    auth=auth,
    json=dashboard,
    timeout=30
)

print("\nDashboard creation:")
print("Status:", response.status_code)
print(response.text)

if response.status_code not in (200, 201):
    raise SystemExit("Dashboard creation failed.")

print("\nLab 8 dashboard configuration completed.")
