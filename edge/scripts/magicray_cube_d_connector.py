#!/usr/bin/env python3
"""
=============================================================================
CWD MES — MagicRay "CUBE-D" 3D AOI Machine Integration Agent
=============================================================================
Connects physical MagicRay CUBE-D 3D AOI machine to CWD MES.
Supports:
  1. Live Directory Watcher (Monitors MagicRay CSV/XML/JSON inspection export folder)
  2. Direct REST Ingestion to CWD MES (`/api/method/cwd_mes.api.ingest_machine_event`)
  3. Interactive Test Simulation for connection verification
=============================================================================
"""

import os
import sys
import time
import json
import uuid
import glob
import shutil
import urllib.request
import urllib.error
import argparse
from datetime import datetime

DEFAULT_MES_URL = os.getenv("MES_SERVER_URL", "http://localhost:8000")
DEFAULT_MACHINE_ID = "MAGICRAY_CUBE_D_01"
DEFAULT_DROP_FOLDER = os.getenv("MAGICRAY_DROP_FOLDER", "./magicray_export_drop")
DEFAULT_API_TOKEN = os.getenv("ERPNEXT_API_TOKEN", "")
DEFAULT_API_KEY = os.getenv("ERPNEXT_API_KEY", "")
DEFAULT_API_SECRET = os.getenv("ERPNEXT_API_SECRET", "")


def build_auth_headers(api_token: str = "", api_key: str = "", api_secret: str = "") -> dict:
    """Build ERPNext API token Authorization header when configured."""
    token = api_token.strip() or (
        f"{api_key.strip()}:{api_secret.strip()}" if api_key.strip() and api_secret.strip() else ""
    )
    if token:
        return {"Authorization": f"token {token}"}
    return {}


def send_to_mes(mes_url: str, payload: dict, auth_headers: dict = None) -> dict:
    """Send JSON event to CWD MES ingestion endpoint."""
    endpoint = f"{mes_url.rstrip('/')}/api/method/cwd_mes.api.ingest_machine_event"
    data = json.dumps(payload).encode("utf-8")
    headers = {"Content-Type": "application/json"}
    if auth_headers:
        headers.update(auth_headers)
    req = urllib.request.Request(
        endpoint,
        data=data,
        headers=headers,
    )
    try:
        with urllib.request.urlopen(req, timeout=8) as response:
            res_body = response.read().decode("utf-8")
            return json.loads(res_body)
    except urllib.error.HTTPError as e:
        err_msg = e.read().decode("utf-8")
        return {"status": "error", "code": e.code, "message": err_msg}
    except Exception as e:
        return {"status": "error", "message": str(e)}


def create_inspection_payload(
    machine_id: str,
    board_serial: str,
    is_pass: bool,
    defect_code: str = None,
    inspected_joints: int = 1420,
    cycle_time_sec: float = 18.5,
    work_order: str = "MFG-WO-2026-00001",
    operator: str = "AOI Line Inspector",
    product_model: str = None
) -> dict:
    """Format MagicRay CUBE-D inspection result into standard CWD MES schema."""
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    event_id = str(uuid.uuid4())

    good_delta = 1 if is_pass else 0
    reject_delta = 0 if is_pass else 1

    payload = {
        "schema_version": "1.0.0",
        "event_id": event_id,
        "event_type": "production_count",
        "source_mode": "physical",
        "machine_id": machine_id,
        "manufacturer": "MagicRay",
        "model": "CUBE-D 3D AOI",
        "machine_type": "aoi_inspection",
        "event_time": now_str,
        "status": "RUNNING",
        "work_context": {
            "work_order": work_order,
            "operation": "3D Optical Inspection",
            "operator": operator,
            "board_serial": board_serial,
            "item_code": product_model or "SB-MINI-ML160"
        },
        "production": {
            "delta_good_count": good_delta,
            "delta_reject_count": reject_delta,
            "cumulative_count": 0
        },
        "quality": {
            "inspection_type": "3D_AOI",
            "board_serial": board_serial,
            "product_model": product_model,
            "result": "PASS" if is_pass else "FAIL",
            "defect_code": defect_code if not is_pass else None,
            "inspected_joints": inspected_joints,
            "cycle_time_sec": cycle_time_sec
        }
    }
    return payload


def parse_magicray_file(filepath: str, machine_id: str, work_order: str) -> dict:
    """
    Parse MagicRay CUBE-D exported file (TXT Key:Value, JSON, CSV, or XML).
    """
    filename = os.path.basename(filepath)
    ext = os.path.splitext(filename)[1].lower()

    board_serial = f"PCB-{int(time.time())}"
    is_pass = True
    defect_code = None
    inspected_joints = 32
    cycle_time_sec = 18.5
    operator = "AOI Line Inspector"
    product_model = None

    if ext == ".txt":
        # Native MagicRay CUBE-D Key:Value text format & Component CSV Table
        kv = {}
        component_defects = []
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            in_csv = False
            csv_headers = []
            for line in f:
                line = line.strip()
                if not line:
                    continue
                if line.startswith("ComponentName,"):
                    in_csv = True
                    csv_headers = [h.strip() for h in line.split(",")]
                    continue
                if in_csv:
                    parts = [p.strip() for p in line.split(",")]
                    if len(parts) >= len(csv_headers):
                        row = dict(zip(csv_headers, parts))
                        conf_res = row.get("ConfirmedResult", "").upper()
                        # If confirmed result is NOT OK / PASS / 0, it is a confirmed component defect
                        if conf_res and conf_res not in ["OK", "PASS", "P", "0"]:
                            comp = row.get("ComponentName", "")
                            def_name = row.get("ReportResult") or conf_res
                            pn = row.get("PN") or row.get("LibraryModel") or ""
                            component_defects.append(f"{comp}:{def_name}" + (f"({pn})" if pn else ""))
                elif ":" in line:
                    key, val = line.split(":", 1)
                    kv[key.strip()] = val.strip()

        product_model = kv.get("ModelName")

        # Serial / Barcode extraction: PanelSN or MainSN
        main_sn = kv.get("MainSN")
        panel_sn = kv.get("PanelSN")
        if main_sn and main_sn.lower() != "null" and main_sn.strip():
            board_serial = main_sn.strip()
        elif panel_sn and panel_sn.lower() != "null" and panel_sn.strip():
            board_serial = panel_sn.strip()
        else:
            # Fallback to model name + timestamp from filename
            clean_base = os.path.splitext(filename)[0].strip("._")
            model_slug = (product_model or "PCBA").replace(" ", "-")
            board_serial = f"{model_slug}-{clean_base}"

        # Result extraction: ConfirmedResult takes precedence over ReportResult
        confirmed = kv.get("ConfirmedResult", "").upper()
        reported = kv.get("ReportResult", "").upper()
        if confirmed:
            is_pass = (confirmed == "P" or confirmed == "PASS" or confirmed == "OK")
        elif reported:
            is_pass = (reported == "P" or reported == "PASS" or reported == "OK")

        # Defect tracking with exact component names if available
        confirmed_fail_cnt = int(kv.get("ConfirmedFailComponent", 0) or 0)
        report_fail_cnt = int(kv.get("ReportFailComponent", 0) or 0)
        if not is_pass:
            if component_defects:
                defect_code = ", ".join(component_defects[:5])
            else:
                defect_code = f"AOI_DEFECT_{confirmed_fail_cnt or report_fail_cnt}_COMPONENTS"

        # Telemetry metrics
        try:
            cycle_time_sec = float(kv.get("CycleTimeSec", 23.15))
        except (ValueError, TypeError):
            cycle_time_sec = 23.15

        try:
            inspected_joints = int(kv.get("TotalComponent", 32))
        except (ValueError, TypeError):
            inspected_joints = 32

        operator = kv.get("Operator") or kv.get("Programer") or operator

    elif ext == ".json":
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
            board_serial = data.get("barcode") or data.get("serial_number") or board_serial
            res = (data.get("result") or "PASS").upper()
            is_pass = (res == "PASS" or res == "OK" or res == "GOOD")
            defect_code = data.get("defect_type") or data.get("defect_code")

    elif ext == ".csv":
        with open(filepath, "r", encoding="utf-8") as f:
            lines = [l.strip() for l in f.readlines() if l.strip()]
            if lines:
                parts = lines[0].split(",")
                if len(parts) >= 2:
                    board_serial = parts[0].strip()
                    res = parts[1].strip().upper()
                    is_pass = (res == "PASS" or res == "OK" or res == "GOOD")
                if len(parts) >= 3 and not is_pass:
                    defect_code = parts[2].strip()

    elif ext == ".xml":
        import xml.etree.ElementTree as ET
        try:
            tree = ET.parse(filepath)
            root = tree.getroot()
            barcode_el = root.find(".//Barcode") or root.find(".//SerialNumber")
            if barcode_el is not None and barcode_el.text:
                board_serial = barcode_el.text.strip()
            result_el = root.find(".//Result") or root.find(".//Status")
            if result_el is not None and result_el.text:
                res = result_el.text.strip().upper()
                is_pass = (res == "PASS" or res == "OK" or res == "GOOD")
            defect_el = root.find(".//DefectType") or root.find(".//DefectCode")
            if defect_el is not None and defect_el.text:
                defect_code = defect_el.text.strip()
        except Exception as e:
            print(f"[MagicRay Connector] XML parse warning: {e}")

    return create_inspection_payload(
        machine_id=machine_id,
        board_serial=board_serial,
        is_pass=is_pass,
        defect_code=defect_code,
        inspected_joints=inspected_joints,
        cycle_time_sec=cycle_time_sec,
        work_order=work_order,
        operator=operator,
        product_model=product_model
    )


def run_watcher(mes_url: str, machine_id: str, watch_dir: str, work_order: str, poll_interval: float = 2.0, auth_headers: dict = None):
    """
    Continuous folder watcher monitoring MagicRay CUBE-D file export directory.
    """
    os.makedirs(watch_dir, exist_ok=True)
    archive_dir = os.path.join(watch_dir, "archive")
    os.makedirs(archive_dir, exist_ok=True)

    print(f"============================================================")
    print(f" CWD MES — MagicRay CUBE-D Live Ingestion Agent")
    print(f" Target MES Server : {mes_url}")
    print(f" Machine ID        : {machine_id} (Physical)")
    print(f" Auth Token        : {'Configured' if auth_headers else 'Not configured (cookie/guest)'}")
    print(f" Watching Folder   : {os.path.abspath(watch_dir)}")
    print(f" Work Order        : {work_order}")
    print(f"============================================================")
    print(f"Ready. Waiting for MagicRay CUBE-D inspection output files...\n")

    while True:
        try:
            files = []
            for ext in ("*.txt", "*.json", "*.csv", "*.xml"):
                files.extend(glob.glob(os.path.join(watch_dir, ext)))

            for fpath in files:
                fname = os.path.basename(fpath)
                print(f"[AOI Event] Detected new inspection file: {fname}")
                try:
                    payload = parse_magicray_file(fpath, machine_id, work_order)
                    res = send_to_mes(mes_url, payload, auth_headers=auth_headers)

                    res_status = res.get("message", {}).get("status") or res.get("status")
                    qc_result = payload["quality"]["result"]
                    serial = payload["quality"]["board_serial"]

                    print(f"  -> Processed PCB [{serial}] - Result: {qc_result} (MES Response: {res_status})")

                    # Move processed file to archive
                    dest_path = os.path.join(archive_dir, f"{int(time.time())}_{fname}")
                    shutil.move(fpath, dest_path)
                except Exception as ex:
                    print(f"  -> Error processing file {fname}: {ex}")

            time.sleep(poll_interval)
        except KeyboardInterrupt:
            print("\nShutting down MagicRay watcher.")
            break
        except Exception as e:
            print(f"[Watcher Error] {e}")
            time.sleep(poll_interval)


def run_simulation(mes_url: str, machine_id: str, work_order: str, count: int = 5, auth_headers: dict = None):
    """
    Send sample live test boards (both PASS and FAIL) to verify MES dashboard reception.
    """
    print(f"[*] Sending {count} test inspection events for {machine_id} to {mes_url}...\n")

    for i in range(1, count + 1):
        board_id = f"SN-2026-PCBA-{890 + i:04d}"
        # 4th board is a realistic solder bridge defect to test defect Pareto
        is_pass = (i != 4)
        defect = "SOLDER_BRIDGE" if not is_pass else None

        payload = create_inspection_payload(
            machine_id=machine_id,
            board_serial=board_id,
            is_pass=is_pass,
            defect_code=defect,
            work_order=work_order
        )

        res = send_to_mes(mes_url, payload, auth_headers=auth_headers)
        status = res.get("message", {}).get("status") or res.get("status")
        tag = "PASS (Good Joint)" if is_pass else "FAIL (Defect: Solder Bridge)"
        print(f"[{i}/{count}] Dispatched Board {board_id} -> Result: {tag} | MES: {status}")
        time.sleep(1.0)

    print("\n[+] Verification run complete! Check your MES Dashboard at /desk/mes-dashboard to view live counts.")


def main():
    parser = argparse.ArgumentParser(description="CWD MES — MagicRay CUBE-D 3D AOI Connector")
    parser.add_argument("--mode", choices=["watcher", "simulate", "ping"], default="watcher",
                        help="Operation mode: 'watcher' (watch folder), 'simulate' (send test boards), or 'ping'")
    parser.add_argument("--mes-url", default=DEFAULT_MES_URL, help="URL of CWD MES Server (default: http://localhost:8000)")
    parser.add_argument("--machine-id", default=DEFAULT_MACHINE_ID, help="Machine ID in MES (default: MAGICRAY_CUBE_D_01)")
    parser.add_argument("--watch-dir", default=DEFAULT_DROP_FOLDER, help="Directory where MagicRay exports files")
    parser.add_argument("--work-order", default="MFG-WO-2026-00001", help="Active ERPNext Work Order")
    parser.add_argument("--count", type=int, default=5, help="Number of boards for simulation mode")
    parser.add_argument("--token", default=DEFAULT_API_TOKEN, help="ERPNext API token in key:secret format (or ERPNEXT_API_TOKEN env)")
    parser.add_argument("--api-key", default=DEFAULT_API_KEY, help="ERPNext API key (or ERPNEXT_API_KEY env)")
    parser.add_argument("--api-secret", default=DEFAULT_API_SECRET, help="ERPNext API secret (or ERPNEXT_API_SECRET env)")

    args = parser.parse_args()
    auth_headers = build_auth_headers(args.token, args.api_key, args.api_secret)

    if args.mode == "ping":
        # Test connectivity
        try:
            ping_req = urllib.request.Request(
                f"{args.mes_url.rstrip('/')}/api/method/cwd_mes.api.get_traceability_summary",
                headers=auth_headers,
            )
            with urllib.request.urlopen(ping_req, timeout=5) as resp:
                print(f"[+] Successfully connected to CWD MES at {args.mes_url} (HTTP {resp.status})")
        except Exception as e:
            print(f"[-] Connection failed to {args.mes_url}: {e}")
            sys.exit(1)

    elif args.mode == "simulate":
        run_simulation(args.mes_url, args.machine_id, args.work_order, count=args.count, auth_headers=auth_headers)

    elif args.mode == "watcher":
        run_watcher(args.mes_url, args.machine_id, args.watch_dir, args.work_order, auth_headers=auth_headers)


if __name__ == "__main__":
    main()

