#!/bin/bash
# CWDIN MES Status Checker

echo "=================================================="
echo " CWDIN MES Simulation Platform Health Status"
echo "=================================================="

echo ""
echo "[1] Docker Container Health:"
docker ps --filter "name=cwdin-mes" --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"

echo ""
echo "[2] ERPNext Installation Health:"
docker ps --filter "name=erpnext-bench" --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"

echo ""
echo "[3] Active Port Listeners:"
ss -tulpn | grep -E "1883|8082|8000|8080|9000|8085" || true

echo ""
echo "[4] StreamPipes Web UI Endpoint:"
curl -s -I http://localhost:8082 | head -n 1

echo ""
echo "[5] ERPNext MES API Endpoint:"
ERPNEXT_URL="${ERPNEXT_API_URL:-http://127.0.0.1:8000}"
AUTH_ARGS=()
if [ -n "${ERPNEXT_API_TOKEN:-}" ]; then
    AUTH_ARGS=(-H "Authorization: token ${ERPNEXT_API_TOKEN}")
fi
curl -s -o /dev/null -w "HTTP %{http_code}\n" "${AUTH_ARGS[@]}" "${ERPNEXT_URL%/}/api/method/cwd_mes.api.get_mes_overview" || echo "Unreachable"

echo ""
echo "=================================================="

