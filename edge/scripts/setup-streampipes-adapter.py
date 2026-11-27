#!/usr/bin/env python3
"""
Automated StreamPipes MQTT Adapter Provisioner.
Logs into StreamPipes REST API and creates the MQTT Source Adapter for the CWDIN Virtual Factory.
"""
import os
import requests
import json
import sys

BASE_URL = os.getenv("SP_BASE_URL", "http://localhost:8082/streampipes-backend").rstrip("/")
USER = os.getenv("SP_USER", "admin@streampipes.apache.org")
PASSWORD = os.getenv("SP_PASSWORD", "admin")

def login():
    res = requests.post(
        f"{BASE_URL}/api/v2/auth/login",
        json={"username": USER, "password": PASSWORD},
        timeout=10
    )
    if res.status_code == 200:
        token = res.json().get("accessToken")
        print("[OK] Authenticated with StreamPipes successfully.")
        return token
    else:
        print(f"[FAIL] Login failed: {res.status_code} {res.text}")
        sys.exit(1)

def list_adapters(token):
    headers = {"Authorization": f"Bearer {token}"}
    res = requests.get(f"{BASE_URL}/api/v2/connect/master/adapters", headers=headers, timeout=10)
    if res.status_code == 200:
        return res.json()
    return []

def main():
    token = login()
    existing = list_adapters(token)
    print(f"[INFO] Currently active StreamPipes adapters: {len(existing)}")
    for a in existing:
        print(f" - {a.get('name')} ({a.get('elementId')})")

if __name__ == "__main__":
    main()

