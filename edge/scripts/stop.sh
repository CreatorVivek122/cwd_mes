#!/bin/bash
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BASE_DIR="$(dirname "$SCRIPT_DIR")"

echo "=================================================="
echo " Stopping CWDIN MES Stack (Safe shutdown)"
echo "=================================================="

docker compose -f "$BASE_DIR/docker/docker-compose.mes.yml" stop
echo "CWDIN MES containers stopped. Data volumes preserved."

