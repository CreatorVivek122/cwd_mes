#!/bin/bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BASE_DIR="$(dirname "$SCRIPT_DIR")"

echo "=================================================="
echo " Starting CWDIN MES Simulation Platform"
echo "=================================================="

# 1. Start Docker Infrastructure (Mosquitto & StreamPipes)
echo "[1/3] Starting Mosquitto & StreamPipes containers..."
docker compose -f "$BASE_DIR/docker/docker-compose.mes.yml" up -d

# 2. Wait for Broker & StreamPipes readiness
echo "[2/3] Verifying broker and StreamPipes readiness..."
sleep 3
until curl -s -I http://localhost:8082 >/dev/null 2>&1; do
    echo "Waiting for StreamPipes UI..."
    sleep 2
done
echo "StreamPipes UI is active at http://localhost:8082"

# 3. Check ERPNext installation if configured
ERPNEXT_URL="${ERPNEXT_API_URL:-http://localhost:8000}"
echo "[3/3] Verifying ERPNext instance at ${ERPNEXT_URL}..."
if curl -s -I "${ERPNEXT_URL%/}/mes_dashboard" >/dev/null 2>&1; then
    echo "ERPNext MES Dashboard is reachable at ${ERPNEXT_URL%/}/mes_dashboard"
else
    echo "Note: Could not reach ERPNext at ${ERPNEXT_URL} (set ERPNEXT_API_URL if hosted remotely)"
fi

echo ""
echo "=================================================="
echo " CWDIN MES Edge Stack is UP and RUNNING!"
echo " - Mosquitto MQTT: localhost:1883"
echo " - StreamPipes UI: http://localhost:8082"
echo " - ERPNext Target: ${ERPNEXT_URL%/}"
echo "=================================================="

