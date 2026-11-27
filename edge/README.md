# CWD MES Edge Stack (Mosquitto, Apache StreamPipes & Machine Connectors)

Run these services on your factory gateway / server alongside your ERPNext installation (e.g., `apps/cwd_mes/edge/` on the server, or cloned on a shop-floor PC).

## 1. Configure Environment

Copy `.env.example` to `.env` and fill in your ERPNext URL and Integration User `api_key:api_secret`:

```bash
cp .env.example .env
set -a && source .env && set +a
```

## 2. Start Mosquitto MQTT + Apache StreamPipes

```bash
./scripts/start.sh
```

- **Mosquitto MQTT Broker:** `localhost:1883` (WebSocket: `localhost:9002`)
- **Apache StreamPipes UI:** `http://localhost:8082`

*(In production, review `docker/mosquitto/config/mosquitto.prod.conf.example` and update default CouchDB/StreamPipes passwords in `docker/docker-compose.mes.yml` before exposing ports.)*

## 3. Start the MQTT-to-ERPNext Bridge (`integration-service`)

```bash
python3 -m venv .venv
.venv/bin/pip install -r integration-service/requirements.txt

PYTHONPATH=./integration-service \
ERPNEXT_API_URL="$ERPNEXT_API_URL" \
ERPNEXT_API_TOKEN="$ERPNEXT_API_TOKEN" \
MQTT_BROKER_HOST="${MQTT_BROKER_HOST:-127.0.0.1}" \
.venv/bin/python -m app.main
```

## 4. Direct File-Drop Connector (MagicRay `CUBE-D` 3D AOI)

Uses Python 3 standard library only (no extra dependencies needed):

```bash
# Test authenticated API connectivity
python3 scripts/magicray_cube_d_connector.py \
  --mode ping \
  --mes-url "$ERPNEXT_API_URL" \
  --token "$ERPNEXT_API_TOKEN"

# Watch live AOI export folder
python3 scripts/magicray_cube_d_connector.py \
  --mode watcher \
  --mes-url "$ERPNEXT_API_URL" \
  --token "$ERPNEXT_API_TOKEN" \
  --machine-id "MAGICRAY_CUBE_D_01" \
  --watch-dir "$MAGICRAY_DROP_FOLDER" \
  --work-order "MFG-WO-2026-00001"
```

## 5. Stop / Check Status

```bash
./scripts/status.sh
./scripts/stop.sh
```

