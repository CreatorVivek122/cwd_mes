# CWD MES (Frappe App + Edge Stack)

Complete Manufacturing Execution System package for Frappe / ERPNext v16, bundling both the installable **Frappe App (`cwd_mes/`)** and the **Shop-Floor Edge Stack (`edge/`)**.

## Repository Layout

- **`cwd_mes/`**: Frappe / ERPNext v16 custom app (React Dashboard UI bundled in `cwd_mes/public/`, `/desk/mes-dashboard`, 6 MES DocTypes, REST APIs, MariaDB index hooks, per-site JSON store).
- **`edge/`**: External shop-floor services & connectors:
  - `edge/docker/` — Docker Compose stack for **Eclipse Mosquitto** (MQTT) + **Apache StreamPipes** + **CouchDB**
  - `edge/integration-service/` — Python MQTT-to-ERPNext validated event forwarder (`app.main`)
  - `edge/scripts/` — MagicRay CUBE-D file watcher connector (`magicray_cube_d_connector.py`), lifecycle scripts (`start.sh`, `stop.sh`, `status.sh`), and StreamPipes utilities
  - `edge/simulator/` — Optional synthetic virtual-factory simulator for staging/demo testing

---

## 1. Install the ERPNext App

```bash
bench get-app https://github.com/CreatorVivek122/cwd_mes.git --branch main
bench build --app cwd_mes
bench --site <your-site> install-app cwd_mes
bench --site <your-site> migrate
bench --site <your-site> clear-cache
```

Requires `erpnext` installed on the bench/site.

---

## 2. Run Mosquitto, StreamPipes & Connectors (`edge/`)

See [edge/README.md](edge/README.md) for quick-start commands to bring up Mosquitto (`1883`/`9002`), Apache StreamPipes (`8082`), the MQTT bridge (`integration-service`), and the MagicRay CUBE-D file-drop agent authenticated via `ERPNEXT_API_TOKEN`.

---

## 3. Show / Hide the CWD MES Icon on Frappe Desk

`hooks.py` registers `cwd_mes.setup.has_app_permission` under `add_to_apps_screen` so you can toggle the **CWD MES** app icon without uninstalling the app:

### Option A — Manual Toggle (`enable_mes`)
```bash
# Hide the CWD MES icon
bench --site <your-site> set-config enable_mes 0

# Show the CWD MES icon (default)
bench --site <your-site> set-config enable_mes 1
```

### Option B — Show Icon Only When Edge Service Is Running (`mes_require_edge`)
If you want the icon to appear only when Mosquitto / the edge stack is running:
```bash
# Enable edge-service check (defaults to 172.17.0.1:1883)
bench --site <your-site> set-config mes_require_edge 1

# Optional: customize broker host/port checked by ERPNext
bench --site <your-site> set-config mes_mqtt_host 172.17.0.1
bench --site <your-site> set-config mes_mqtt_port 1883
```

If running in Docker (`frappe_docker`), prefix commands with `docker exec frappe_docker-backend-1`:
```bash
docker exec frappe_docker-backend-1 bench --site frontend set-config enable_mes 0
docker exec frappe_docker-backend-1 bench --site frontend set-config mes_require_edge 1
```
