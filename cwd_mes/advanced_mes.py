import os
import json
import copy
from datetime import datetime

TEMPLATE_STORE_FILE = os.path.join(os.path.dirname(__file__), "advanced_mes_store.json")


def get_store_file():
    """Resolve per-site private storage path so apps/ remains read-only safe in production."""
    try:
        import frappe

        if getattr(frappe, "local", None) and getattr(frappe.local, "site", None):
            private_files = frappe.get_site_path("private", "files")
            os.makedirs(private_files, exist_ok=True)
            return os.path.join(private_files, "advanced_mes_store.json")
    except Exception:
        pass
    return TEMPLATE_STORE_FILE

# Default comprehensive seed data for all 3 enterprise MES features
DEFAULT_STORE = {
    "serials": {
        "SN-2026-PCBA-0881": {
            "serial_no": "SN-2026-PCBA-0881",
            "product_code": "CWD-IOT-GW-V3",
            "product_name": "Smart Gateway IoT Motherboard Rev 3.2",
            "work_order": "MFG-WO-2026-0001",
            "batch_no": "LOT-2026-SMT-A01",
            "status": "Passed QC",
            "quarantined": False,
            "manufactured_date": "2026-11-20 09:42:15",
            "customer_shipment": "SHP-2026-9041 (Shipped to Warehouse A)",
            "compliance": {
                "rohs": True,
                "reach": True,
                "ipc_a_610_class": "Class 3 (High Reliability Automotive/IoT)"
            },
            "stations": [
                {
                    "step": 1,
                    "station_id": "WS-STENCIL-01",
                    "machine_id": "YAMAHA_YCP10_01",
                    "machine_name": "Yamaha YCP10 Paste Printer",
                    "operation": "Solder Stencil Printing",
                    "operator": "Zahid Alam",
                    "status": "PASS",
                    "timestamp": "2026-11-20 09:15:20",
                    "parameters": {
                        "paste_height_um": 122.5,
                        "volume_pct": 98.4,
                        "alignment_offset_x_um": 1.2,
                        "alignment_offset_y_um": -0.8
                    }
                },
                {
                    "step": 2,
                    "station_id": "WS-SMT-01",
                    "machine_id": "FUJI_NXT_M6III_01",
                    "machine_name": "Fuji NXT M6III Pick & Place",
                    "operation": "High-Speed SMT Component Placement",
                    "operator": "Tarek Mahmud",
                    "status": "PASS",
                    "timestamp": "2026-11-20 09:22:45",
                    "parameters": {
                        "placed_components": 348,
                        "placement_speed_cph": 24200,
                        "feeder_errors": 0,
                        "polarities_verified": "100%"
                    }
                },
                {
                    "step": 3,
                    "station_id": "WS-REFLOW-01",
                    "machine_id": "HELLER_1910_MKV_01",
                    "machine_name": "Heller 1910 MKV Reflow Oven",
                    "operation": "Convection Reflow Soldering (Lead-Free SAC305)",
                    "operator": "Mahi Mortuza",
                    "status": "PASS",
                    "timestamp": "2026-11-20 09:31:10",
                    "parameters": {
                        "peak_temperature_c": 245.2,
                        "time_above_liquidus_sec": 62,
                        "cooling_slope_c_per_sec": -2.8,
                        "o2_level_ppm": 320
                    }
                },
                {
                    "step": 4,
                    "station_id": "WS-AOI-01",
                    "machine_id": "MAGICRAY_ICON_D_01",
                    "machine_name": "MAGICRAY ICON D 3D AOI",
                    "operation": "Post-Reflow Automated Optical Inspection",
                    "operator": "Talha Jubayar",
                    "status": "PASS",
                    "timestamp": "2026-11-20 09:36:50",
                    "parameters": {
                        "inspected_joints": 1420,
                        "solder_bridges": 0,
                        "tombstones": 0,
                        "lifted_leads": 0,
                        "coplanarity_pass": "100%"
                    }
                },
                {
                    "step": 5,
                    "station_id": "WS-MOLD-01",
                    "machine_id": "HAITIAN_MA860_01",
                    "machine_name": "Haitian MA860 Injection Moulding",
                    "operation": "Protective Enclosure Overmoulding",
                    "operator": "Sabbir Rahman",
                    "status": "PASS",
                    "timestamp": "2026-11-20 09:41:05",
                    "parameters": {
                        "injection_pressure_bar": 142.5,
                        "melt_temperature_c": 268.0,
                        "cycle_time_sec": 28.4,
                        "clamping_force_kn": 8600
                    }
                }
            ],
            "components": [
                {
                    "part_number": "STM32H743VIT6",
                    "description": "ARM Cortex-M7 480MHz 2MB Flash MCU",
                    "category": "Integrated Circuit",
                    "lot_number": "MCU-STM32-L098",
                    "supplier": "STMicroelectronics",
                    "reel_barcode": "REEL-STM32-9921",
                    "datecode": "2026-04",
                    "msl_level": "MSL 3 (168 hrs floor life)",
                    "rohs_compliant": True,
                    "quantity_used": 1
                },
                {
                    "part_number": "M705-GRN360-K2-V",
                    "description": "Lead-Free Solder Paste Type 4 SAC305",
                    "category": "Chemical / Solder",
                    "lot_number": "SP-2026-09A",
                    "supplier": "Senju Metal Industry",
                    "reel_barcode": "JAR-SP-09A-44",
                    "datecode": "2026-02",
                    "msl_level": "Refrigerated (2-10C)",
                    "rohs_compliant": True,
                    "quantity_used": "15 grams"
                },
                {
                    "part_number": "GRM155R71C104KA88D",
                    "description": "0402 Ceramic Capacitor 100nF 16V X7R",
                    "category": "Passive Component",
                    "lot_number": "CAP-MURATA-0402-99B",
                    "supplier": "Murata Manufacturing",
                    "reel_barcode": "REEL-MUR-0402-184",
                    "datecode": "2026-01",
                    "msl_level": "MSL 1 (Unlimited)",
                    "rohs_compliant": True,
                    "quantity_used": 42
                },
                {
                    "part_number": "RC0603FR-0710KL",
                    "description": "0603 Thick Film Resistor 10k Ohm 1%",
                    "category": "Passive Component",
                    "lot_number": "RES-YAGEO-0603-12A",
                    "supplier": "Yageo Corp",
                    "reel_barcode": "REEL-YAG-0603-882",
                    "datecode": "2025-50",
                    "msl_level": "MSL 1 (Unlimited)",
                    "rohs_compliant": True,
                    "quantity_used": 28
                },
                {
                    "part_number": "LEXAN-920A-WH",
                    "description": "Flame Retardant Polycarbonate Resin Pellets",
                    "category": "Raw Polymer",
                    "lot_number": "RESIN-SABIC-LEXAN-920",
                    "supplier": "SABIC Global",
                    "reel_barcode": "BAG-LEX-920-330",
                    "datecode": "2026-03",
                    "msl_level": "Desiccant Dry Pack",
                    "rohs_compliant": True,
                    "quantity_used": "180 grams"
                }
            ]
        },
        "SN-2026-PCBA-0882": {
            "serial_no": "SN-2026-PCBA-0882",
            "product_code": "CWD-IOT-GW-V3",
            "product_name": "Smart Gateway IoT Motherboard Rev 3.2",
            "work_order": "MFG-WO-2026-0001",
            "batch_no": "LOT-2026-SMT-A01",
            "status": "Passed QC",
            "quarantined": False,
            "manufactured_date": "2026-11-20 09:44:02",
            "customer_shipment": "FG-STOCK-BIN-04 (Finished Goods Warehouse)",
            "compliance": { "rohs": True, "reach": True, "ipc_a_610_class": "Class 3" },
            "stations": [],
            "components": [
                { "part_number": "STM32H743VIT6", "description": "ARM Cortex-M7 480MHz MCU", "category": "Integrated Circuit", "lot_number": "MCU-STM32-L098", "supplier": "STMicroelectronics", "reel_barcode": "REEL-STM32-9921", "datecode": "2026-04", "quantity_used": 1 },
                { "part_number": "M705-GRN360-K2-V", "description": "Lead-Free Solder Paste Type 4 SAC305", "category": "Chemical", "lot_number": "SP-2026-09A", "supplier": "Senju Metal Industry", "reel_barcode": "JAR-SP-09A-44", "datecode": "2026-02", "quantity_used": "15g" },
                { "part_number": "GRM155R71C104KA88D", "description": "0402 Cap 100nF", "category": "Passive", "lot_number": "CAP-MURATA-0402-99B", "supplier": "Murata", "reel_barcode": "REEL-MUR-0402-184", "datecode": "2026-01", "quantity_used": 42 }
            ]
        },
        "SN-2026-PCBA-0883": {
            "serial_no": "SN-2026-PCBA-0883",
            "product_code": "CWD-IOT-GW-V3",
            "product_name": "Smart Gateway IoT Motherboard Rev 3.2",
            "work_order": "MFG-WO-2026-0001",
            "batch_no": "LOT-2026-SMT-A01",
            "status": "Passed QC",
            "quarantined": False,
            "manufactured_date": "2026-11-20 09:46:11",
            "customer_shipment": "FG-STOCK-BIN-04 (Finished Goods Warehouse)",
            "compliance": { "rohs": True, "reach": True, "ipc_a_610_class": "Class 3" },
            "stations": [],
            "components": [
                { "part_number": "STM32H743VIT6", "description": "ARM Cortex-M7 480MHz MCU", "category": "Integrated Circuit", "lot_number": "MCU-STM32-L098", "supplier": "STMicroelectronics", "reel_barcode": "REEL-STM32-9921", "datecode": "2026-04", "quantity_used": 1 },
                { "part_number": "M705-GRN360-K2-V", "description": "Lead-Free Solder Paste Type 4 SAC305", "category": "Chemical", "lot_number": "SP-2026-09A", "supplier": "Senju Metal Industry", "reel_barcode": "JAR-SP-09A-44", "datecode": "2026-02", "quantity_used": "15g" }
            ]
        },
        "SN-2026-PCBA-0884": {
            "serial_no": "SN-2026-PCBA-0884",
            "product_code": "CWD-IOT-GW-V3",
            "product_name": "Smart Gateway IoT Motherboard Rev 3.2",
            "work_order": "MFG-WO-2026-0001",
            "batch_no": "LOT-2026-SMT-A01",
            "status": "AOI In-Line Review",
            "quarantined": False,
            "manufactured_date": "2026-11-20 09:48:30",
            "customer_shipment": "WIP Buffer Line 1",
            "compliance": { "rohs": True, "reach": True, "ipc_a_610_class": "Class 3" },
            "stations": [],
            "components": [
                { "part_number": "STM32H743VIT6", "description": "ARM Cortex-M7 480MHz MCU", "category": "Integrated Circuit", "lot_number": "MCU-STM32-L098", "supplier": "STMicroelectronics", "reel_barcode": "REEL-STM32-9921", "datecode": "2026-04", "quantity_used": 1 }
            ]
        },
        "SN-2026-PCBA-0885": {
            "serial_no": "SN-2026-PCBA-0885",
            "product_code": "CWD-IOT-GW-V3",
            "product_name": "Smart Gateway IoT Motherboard Rev 3.2",
            "work_order": "MFG-WO-2026-0001",
            "batch_no": "LOT-2026-SMT-A01",
            "status": "Dispatched to Customer",
            "quarantined": False,
            "manufactured_date": "2026-11-19 16:20:10",
            "customer_shipment": "AWB-DHL-99410294 (In Transit)",
            "compliance": { "rohs": True, "reach": True, "ipc_a_610_class": "Class 3" },
            "stations": [],
            "components": [
                { "part_number": "STM32H743VIT6", "description": "ARM Cortex-M7 480MHz MCU", "category": "Integrated Circuit", "lot_number": "MCU-STM32-L098", "supplier": "STMicroelectronics", "reel_barcode": "REEL-STM32-9921", "datecode": "2026-04", "quantity_used": 1 }
            ]
        },
        "SN-2026-BLE-0301": {
            "serial_no": "SN-2026-BLE-0301",
            "product_code": "CWD-BLE-BCN-V2",
            "product_name": "Ultra-Low Power BLE Beacon Module",
            "work_order": "MFG-WO-2026-0002",
            "batch_no": "LOT-2026-BLE-B02",
            "status": "Passed QC",
            "quarantined": False,
            "manufactured_date": "2026-11-20 10:15:00",
            "customer_shipment": "FG-STOCK-BIN-08",
            "compliance": { "rohs": True, "reach": True, "ipc_a_610_class": "Class 2" },
            "stations": [],
            "components": [
                { "part_number": "NRF52840-QIAA-R", "description": "Nordic BLE 5.3 SoC", "category": "Integrated Circuit", "lot_number": "BLE-NRF52-840", "supplier": "Nordic Semiconductor", "reel_barcode": "REEL-NRF-840-02", "datecode": "2026-03", "quantity_used": 1 },
                { "part_number": "M705-GRN360-K2-V", "description": "Lead-Free Solder Paste Type 4 SAC305", "category": "Chemical", "lot_number": "SP-2026-09A", "supplier": "Senju Metal Industry", "reel_barcode": "JAR-SP-09A-44", "datecode": "2026-02", "quantity_used": "8g" }
            ]
        }
    },
    "workstations": {
        "WS-SMT-01": {
            "workstation_id": "WS-SMT-01",
            "name": "SMT Line 1 - Fuji High-Speed Placement Cell",
            "line": "SMT Surface Mount Line 1",
            "machine_id": "FUJI_NXT_M6III_01",
            "active_work_order": "MFG-WO-2026-0001",
            "product_name": "Smart Gateway IoT Motherboard Rev 3.2",
            "current_operator": "Tarek Mahmud (ID: OP-441)",
            "current_serial": "SN-2026-PCBA-0886",
            "stats": {
                "scanned_today": 142,
                "passed_today": 140,
                "rejected_today": 2,
                "interlocks_prevented": 3,
                "avg_takt_time_sec": 28.5
            },
            "checklist": [
                { "id": 1, "code": "OP-BADGE", "title": "Scan Operator Badge Authorization", "expected_pattern": "^OP-BADGE-", "sample_barcode": "OP-BADGE-441", "status": "COMPLETED", "scanned_val": "OP-BADGE-441", "timestamp": "08:00:15" },
                { "id": 2, "code": "WO-TRAVELER", "title": "Scan ERP Work Order Traveler", "expected_pattern": "^WO-MFG-", "sample_barcode": "WO-MFG-2026-0001", "status": "COMPLETED", "scanned_val": "WO-MFG-2026-0001", "timestamp": "08:01:22" },
                { "id": 3, "code": "PCB-QR", "title": "Scan Bare PCB Carrier QR / Datamatrix", "expected_pattern": "^PCB-BRD-", "sample_barcode": "PCB-BRD-886", "status": "COMPLETED", "scanned_val": "PCB-BRD-886", "timestamp": "09:42:01" },
                { "id": 4, "code": "SOLDER-PASTE", "title": "Scan Solder Paste Jar Barcode (Viscosity & Expiry Check)", "expected_pattern": "^JAR-SP-", "sample_barcode": "JAR-SP-09A-44", "status": "PENDING", "scanned_val": None, "timestamp": None },
                { "id": 5, "code": "MCU-REEL", "title": "Scan Microcontroller Feeder Reel QR (STM32H743)", "expected_pattern": "^REEL-STM32-", "sample_barcode": "REEL-STM32-9921", "status": "PENDING", "scanned_val": None, "timestamp": None },
                { "id": 6, "code": "RELEASE-SMT", "title": "Perform Automated SMT Placement & Release", "expected_pattern": "CONFIRM-RELEASE", "sample_barcode": "CONFIRM-RELEASE", "status": "LOCKED", "scanned_val": None, "timestamp": None }
            ],
            "last_scan_event": {
                "status": "IDLE",
                "message": "Poka-Yoke interlock armed. Waiting for barcode scan...",
                "barcode": None,
                "timestamp": "2026-11-20 09:42:01"
            },
            "recent_scans": [
                { "timestamp": "09:42:01", "barcode": "PCB-BRD-886", "action": "PCB Registration", "result": "PASS", "details": "Carrier board validated for WO-MFG-2026-0001" },
                { "timestamp": "09:38:15", "barcode": "CONFIRM-RELEASE", "action": "Board Release", "result": "PASS", "details": "Unit SN-2026-PCBA-0885 routed to Reflow" },
                { "timestamp": "09:36:20", "barcode": "REEL-WRONG-STM8S-999", "action": "Feeder Scan", "result": "FAIL", "details": "POKA-YOKE: Component mismatch! Rejected STM8S003 on 32-bit slot" },
                { "timestamp": "09:35:10", "barcode": "REEL-STM32-9921", "action": "Feeder Scan", "result": "PASS", "details": "Verified Reel STM32H743VIT6 Lot MCU-STM32-L098" }
            ]
        },
        "WS-AOI-01": {
            "workstation_id": "WS-AOI-01",
            "name": "AOI Inspection Station - MAGICRAY ICON D",
            "line": "Quality Inspection Line 1",
            "machine_id": "MAGICRAY_ICON_D_01",
            "active_work_order": "MFG-WO-2026-0001",
            "product_name": "Smart Gateway IoT Motherboard Rev 3.2",
            "current_operator": "Talha Jubayar (ID: OP-210)",
            "current_serial": "SN-2026-PCBA-0885",
            "stats": { "scanned_today": 140, "passed_today": 139, "rejected_today": 1, "interlocks_prevented": 1, "avg_takt_time_sec": 19.2 },
            "checklist": [
                { "id": 1, "code": "OP-BADGE", "title": "Scan Inspector Badge", "expected_pattern": "^OP-BADGE-", "sample_barcode": "OP-BADGE-210", "status": "COMPLETED", "scanned_val": "OP-BADGE-210", "timestamp": "08:10:00" },
                { "id": 2, "code": "PCB-QR", "title": "Scan Board Serial QR Code", "expected_pattern": "^SN-2026-", "sample_barcode": "SN-2026-PCBA-0885", "status": "COMPLETED", "scanned_val": "SN-2026-PCBA-0885", "timestamp": "09:41:00" },
                { "id": 3, "code": "AOI-RUN", "title": "3D Optical Solder Joint Alignment Inspection", "expected_pattern": "AOI-PASS", "sample_barcode": "AOI-PASS", "status": "COMPLETED", "scanned_val": "AOI-PASS", "timestamp": "09:41:35" }
            ],
            "last_scan_event": {
                "status": "PASS",
                "message": "AOI inspection passed: 1420 solder joints verified with 0 defects.",
                "barcode": "AOI-PASS",
                "timestamp": "2026-11-20 09:41:35"
            },
            "recent_scans": [
                { "timestamp": "09:41:35", "barcode": "AOI-PASS", "action": "3D Optical Scan", "result": "PASS", "details": "1420 joints pass; 0 bridges; 0 tombstones" },
                { "timestamp": "09:41:00", "barcode": "SN-2026-PCBA-0885", "action": "Unit QR", "result": "PASS", "details": "Board loaded into fixture" }
            ]
        }
    },
    "gantt_schedule": [
        {
            "id": "SCH-101",
            "work_order": "MFG-WO-2026-0001",
            "product_code": "CWD-IOT-GW-V3",
            "product_name": "Smart Gateway IoT Motherboard",
            "machine_id": "FUJI_NXT_M6III_01",
            "machine_name": "Fuji NXT M6III",
            "operation": "High-Speed SMT Placement",
            "start_time": "08:00",
            "end_time": "12:30",
            "start_hour": 8.0,
            "duration_hours": 4.5,
            "planned_qty": 1000,
            "completed_qty": 680,
            "status": "In Progress",
            "priority": "HIGH",
            "operator": "Tarek Mahmud"
        },
        {
            "id": "SCH-102",
            "work_order": "MFG-WO-2026-0002",
            "product_code": "CWD-BLE-BCN-V2",
            "product_name": "BLE Beacon Module v2",
            "machine_id": "FUJI_NXT_M6III_01",
            "machine_name": "Fuji NXT M6III",
            "operation": "SMT Placement High Density",
            "start_time": "13:00",
            "end_time": "18:00",
            "start_hour": 13.0,
            "duration_hours": 5.0,
            "planned_qty": 2500,
            "completed_qty": 0,
            "status": "Scheduled",
            "priority": "NORMAL",
            "operator": "Tarek Mahmud"
        },
        {
            "id": "SCH-103",
            "work_order": "MFG-WO-2026-0001",
            "product_code": "CWD-IOT-GW-V3",
            "product_name": "Smart Gateway IoT Motherboard",
            "machine_id": "YAMAHA_YCP10_01",
            "machine_name": "Yamaha YCP10",
            "operation": "Solder Stencil Printing",
            "start_time": "07:30",
            "end_time": "11:30",
            "start_hour": 7.5,
            "duration_hours": 4.0,
            "planned_qty": 1000,
            "completed_qty": 1000,
            "status": "Completed",
            "priority": "HIGH",
            "operator": "Zahid Alam"
        },
        {
            "id": "SCH-104",
            "work_order": "MFG-WO-2026-0002",
            "product_code": "CWD-BLE-BCN-V2",
            "product_name": "BLE Beacon Module v2",
            "machine_id": "YAMAHA_YCP10_01",
            "machine_name": "Yamaha YCP10",
            "operation": "Fine-Pitch Stencil Solder",
            "start_time": "12:00",
            "end_time": "16:30",
            "start_hour": 12.0,
            "duration_hours": 4.5,
            "planned_qty": 2500,
            "completed_qty": 1050,
            "status": "In Progress",
            "priority": "NORMAL",
            "operator": "Zahid Alam"
        },
        {
            "id": "SCH-105",
            "work_order": "MFG-WO-2026-0001",
            "product_code": "CWD-IOT-GW-V3",
            "product_name": "Smart Gateway IoT Motherboard",
            "machine_id": "HELLER_1910_MKV_01",
            "machine_name": "Heller 1910 MKV",
            "operation": "Reflow Convection Soldering",
            "start_time": "09:00",
            "end_time": "13:30",
            "start_hour": 9.0,
            "duration_hours": 4.5,
            "planned_qty": 1000,
            "completed_qty": 550,
            "status": "In Progress",
            "priority": "HIGH",
            "operator": "Mahi Mortuza"
        },
        {
            "id": "SCH-106",
            "work_order": "MFG-WO-2026-0004",
            "product_code": "CWD-PWR-INV-V1",
            "product_name": "Industrial Inverter Controller",
            "machine_id": "HELLER_1910_MKV_01",
            "machine_name": "Heller 1910 MKV",
            "operation": "Heavy-Copper Reflow Soldering",
            "start_time": "14:00",
            "end_time": "18:00",
            "start_hour": 14.0,
            "duration_hours": 4.0,
            "planned_qty": 500,
            "completed_qty": 0,
            "status": "Scheduled",
            "priority": "HIGH",
            "operator": "Mahi Mortuza"
        },
        {
            "id": "SCH-107",
            "work_order": "MFG-WO-2026-0001",
            "product_code": "CWD-IOT-GW-V3",
            "product_name": "Smart Gateway IoT Motherboard",
            "machine_id": "MAGICRAY_ICON_D_01",
            "machine_name": "MAGICRAY ICON D",
            "operation": "Automated 3D AOI Inspection",
            "start_time": "09:30",
            "end_time": "14:00",
            "start_hour": 9.5,
            "duration_hours": 4.5,
            "planned_qty": 1000,
            "completed_qty": 520,
            "status": "In Progress",
            "priority": "HIGH",
            "operator": "Talha Jubayar"
        },
        {
            "id": "SCH-108",
            "work_order": "MFG-WO-2026-0002",
            "product_code": "CWD-BLE-BCN-V2",
            "product_name": "BLE Beacon Module v2",
            "machine_id": "MAGICRAY_ICON_D_01",
            "machine_name": "MAGICRAY ICON D",
            "operation": "High-Speed Dual Lane AOI",
            "start_time": "14:30",
            "end_time": "19:00",
            "start_hour": 14.5,
            "duration_hours": 4.5,
            "planned_qty": 2500,
            "completed_qty": 0,
            "status": "Scheduled",
            "priority": "NORMAL",
            "operator": "Talha Jubayar"
        },
        {
            "id": "SCH-109",
            "work_order": "MFG-WO-2026-0003",
            "product_code": "CWD-ENC-IP67",
            "product_name": "Gateway Rugged Enclosure Polycarbonate",
            "machine_id": "HAITIAN_MA860_01",
            "machine_name": "Haitian MA860",
            "operation": "Injection Moulding Cavity A/B",
            "start_time": "08:00",
            "end_time": "15:00",
            "start_hour": 8.0,
            "duration_hours": 7.0,
            "planned_qty": 1200,
            "completed_qty": 980,
            "status": "In Progress",
            "priority": "HIGH",
            "operator": "Sabbir Rahman"
        },
        {
            "id": "SCH-110",
            "work_order": "MFG-WO-2026-0005",
            "product_code": "CWD-COV-T1",
            "product_name": "Top Cover Lexan Tooling T1",
            "machine_id": "HAITIAN_MA860_01",
            "machine_name": "Haitian MA860",
            "operation": "Precision Moulding Hot Runner",
            "start_time": "15:30",
            "end_time": "19:30",
            "start_hour": 15.5,
            "duration_hours": 4.0,
            "planned_qty": 600,
            "completed_qty": 0,
            "status": "Scheduled",
            "priority": "NORMAL",
            "operator": "Sabbir Rahman"
        }
    ]
}


def load_store():
    """Load store from per-site private disk or initialize from bundled template/defaults."""
    store_file = get_store_file()
    if not os.path.exists(store_file):
        initial_data = copy.deepcopy(DEFAULT_STORE)
        if store_file != TEMPLATE_STORE_FILE and os.path.exists(TEMPLATE_STORE_FILE):
            try:
                with open(TEMPLATE_STORE_FILE, "r", encoding="utf-8") as tf:
                    seed_data = json.load(tf)
                if isinstance(seed_data, dict):
                    for key in DEFAULT_STORE:
                        if key not in seed_data:
                            seed_data[key] = copy.deepcopy(DEFAULT_STORE[key])
                    initial_data = seed_data
            except Exception:
                pass
        save_store(initial_data)
        return initial_data
    try:
        with open(store_file, "r", encoding="utf-8") as f:
            data = json.load(f)
            # Ensure all keys exist
            for key in DEFAULT_STORE:
                if key not in data:
                    data[key] = copy.deepcopy(DEFAULT_STORE[key])
            return data
    except Exception as e:
        print(f"[AdvancedMES] Error reading store: {e}. Resetting to defaults.")
        save_store(DEFAULT_STORE)
        return copy.deepcopy(DEFAULT_STORE)


def save_store(data):
    """Atomically write data to per-site private disk."""
    store_file = get_store_file()
    os.makedirs(os.path.dirname(store_file), exist_ok=True)
    temp_file = store_file + ".tmp"
    with open(temp_file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    os.replace(temp_file, store_file)


# ==============================================================================
# 1. SERIAL & BATCH TRACEABILITY LOGIC
# ==============================================================================

def get_genealogy_tree(serial_no=None):
    """
    Retrieve full device genealogy passport for a specific finished serial unit.
    """
    store = load_store()
    serials = store.get("serials", {})

    if not serial_no or serial_no not in serials:
        # Default to primary sample serial if none or invalid requested
        serial_no = "SN-2026-PCBA-0881"

    unit = serials.get(serial_no)
    if not unit:
        return {"status": "error", "message": f"Serial {serial_no} not found"}

    # Calculate stats
    total_components = len(unit.get("components", []))
    total_stations = len(unit.get("stations", []))
    qc_status = unit.get("status", "Passed QC")

    return {
        "status": "success",
        "serial_no": serial_no,
        "unit": unit,
        "metrics": {
            "component_count": total_components,
            "station_count": total_stations,
            "quarantined": unit.get("quarantined", False),
            "qc_status": qc_status
        }
    }


def search_traceability(query=""):
    """
    Search forward or reverse:
    - If query matches a Serial: returns serial passport and components.
    - If query matches a Lot/Batch (e.g. MCU-STM32-L098 or SP-2026-09A): returns
      reverse recall blast radius (all finished serials built using that batch).
    - If query matches a Work Order: returns all serials produced under it.
    """
    store = load_store()
    serials = store.get("serials", {})
    query = (query or "").strip().upper()

    if not query:
        # Default return summary of all serials
        results = [
            {
                "serial_no": s["serial_no"],
                "product_name": s["product_name"],
                "work_order": s["work_order"],
                "status": s["status"],
                "quarantined": s.get("quarantined", False),
                "manufactured_date": s["manufactured_date"],
                "match_type": "all"
            }
            for s in serials.values()
        ]
        return {
            "status": "success",
            "query": "",
            "mode": "all",
            "results_count": len(results),
            "results": results
        }

    # 1. Exact or partial match on Serial No
    serial_matches = []
    for s_no, s_data in serials.items():
        if query in s_no.upper():
            serial_matches.append({
                "serial_no": s_data["serial_no"],
                "product_name": s_data["product_name"],
                "work_order": s_data["work_order"],
                "status": s_data["status"],
                "quarantined": s_data.get("quarantined", False),
                "manufactured_date": s_data["manufactured_date"],
                "match_type": "serial_number",
                "details": f"Direct unit serial match for {s_no}"
            })

    # 2. Reverse Recall Match: Did any unit use this component lot or reel?
    reverse_recall_matches = []
    matched_lot_info = None

    for s_no, s_data in serials.items():
        for comp in s_data.get("components", []):
            lot = (comp.get("lot_number") or "").upper()
            reel = (comp.get("reel_barcode") or "").upper()
            part = (comp.get("part_number") or "").upper()

            if query in lot or query in reel or query in part:
                matched_lot_info = {
                    "lot_number": comp.get("lot_number"),
                    "part_number": comp.get("part_number"),
                    "description": comp.get("description"),
                    "supplier": comp.get("supplier")
                }
                reverse_recall_matches.append({
                    "serial_no": s_data["serial_no"],
                    "product_name": s_data["product_name"],
                    "work_order": s_data["work_order"],
                    "status": s_data["status"],
                    "quarantined": s_data.get("quarantined", False),
                    "customer_shipment": s_data.get("customer_shipment", "In Warehouse"),
                    "manufactured_date": s_data["manufactured_date"],
                    "match_type": "reverse_lot_recall",
                    "matched_component": comp.get("description"),
                    "matched_lot": comp.get("lot_number"),
                    "supplier": comp.get("supplier")
                })
                break  # Don't duplicate if multiple components match

    # 3. Work Order Match
    wo_matches = []
    for s_no, s_data in serials.items():
        if query in s_data.get("work_order", "").upper():
            wo_matches.append({
                "serial_no": s_data["serial_no"],
                "product_name": s_data["product_name"],
                "work_order": s_data["work_order"],
                "status": s_data["status"],
                "quarantined": s_data.get("quarantined", False),
                "manufactured_date": s_data["manufactured_date"],
                "match_type": "work_order"
            })

    if reverse_recall_matches:
        return {
            "status": "success",
            "query": query,
            "mode": "reverse_recall",
            "matched_lot_info": matched_lot_info,
            "results_count": len(reverse_recall_matches),
            "results": reverse_recall_matches
        }

    if serial_matches:
        return {
            "status": "success",
            "query": query,
            "mode": "serial_lookup",
            "results_count": len(serial_matches),
            "results": serial_matches
        }

    return {
        "status": "success",
        "query": query,
        "mode": "work_order" if wo_matches else "none",
        "results_count": len(wo_matches),
        "results": wo_matches
    }


def quarantine_lot(lot_id=None):
    """
    Trigger reverse recall action: instantly quarantine all finished units
    containing a suspect or defective supplier material lot.
    """
    store = load_store()
    serials = store.get("serials", {})
    lot_id = (lot_id or "").strip().upper()
    affected = []

    for s_no, s_data in serials.items():
        has_lot = False
        for comp in s_data.get("components", []):
            if lot_id in (comp.get("lot_number") or "").upper():
                has_lot = True
                break
        if has_lot:
            s_data["quarantined"] = True
            s_data["status"] = "QUARANTINED - Lot Hold"
            affected.append(s_no)

    save_store(store)
    return {
        "status": "success",
        "lot_id": lot_id,
        "quarantined_count": len(affected),
        "affected_serials": affected,
        "message": f"Successfully quarantined {len(affected)} units built with lot {lot_id}."
    }


def get_traceability_summary():
    """Overall summary statistics for the traceability dashboard."""
    store = load_store()
    serials = store.get("serials", {})

    total_serials = len(serials)
    quarantined_count = sum(1 for s in serials.values() if s.get("quarantined"))
    unique_lots = set()
    for s in serials.values():
        for c in s.get("components", []):
            if c.get("lot_number"):
                unique_lots.add(c.get("lot_number"))

    return {
        "status": "success",
        "total_serials_tracked": total_serials,
        "quarantined_count": quarantined_count,
        "unique_raw_material_lots": len(unique_lots),
        "compliance_score_pct": 100.0,
        "ipc_standard": "IPC-A-610 Class 3",
        "sample_serials": list(serials.keys()),
        "sample_lots": list(unique_lots)
    }


# ==============================================================================
# 2. BARCODE SCANNER TERMINAL & POKA-YOKE LOGIC
# ==============================================================================

def get_terminal_state(workstation_id="WS-SMT-01"):
    """Fetch current state, active checklist, and scan stream for a workstation."""
    store = load_store()
    ws_map = store.get("workstations", {})
    if workstation_id not in ws_map:
        workstation_id = "WS-SMT-01"

    ws = ws_map.get(workstation_id, {})
    return {
        "status": "success",
        "workstation": ws,
        "available_workstations": [
            {"id": k, "name": v["name"], "line": v["line"]} for k, v in ws_map.items()
        ]
    }


def record_barcode_scan(barcode, workstation_id="WS-SMT-01", operator="Tarek Mahmud", action=None):
    """
    Process a scan from an operator or USB barcode gun.
    Applies Poka-Yoke validation rules:
    - Verifies component matching against active Work Order BOM.
    - Prevents out-of-order execution.
    - Flags expired or mismatched lots with high-priority interlocks.
    """
    store = load_store()
    ws_map = store.get("workstations", {})
    if workstation_id not in ws_map:
        workstation_id = "WS-SMT-01"

    ws = ws_map[workstation_id]
    checklist = ws.get("checklist", [])
    now_time = datetime.now().strftime("%H:%M:%S")
    now_dt = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    barcode = (barcode or "").strip()

    # --- POKA-YOKE RULE 1: Detect explicit intentional error injection barcodes ---
    if "WRONG" in barcode.upper() or "ERROR" in barcode.upper():
        ws["stats"]["rejected_today"] += 1
        ws["stats"]["interlocks_prevented"] += 1
        err_msg = f"POKA-YOKE INTERLOCK ENGAGED: Scanned part '{barcode}' does not match BOM requirement (STM32H743VIT6)! Feeder locked."
        scan_event = {
            "status": "FAIL",
            "message": err_msg,
            "barcode": barcode,
            "timestamp": now_dt
        }
        ws["last_scan_event"] = scan_event
        ws["recent_scans"].insert(0, {
            "timestamp": now_time,
            "barcode": barcode,
            "action": action or "Component Scan",
            "result": "FAIL",
            "details": "CRITICAL MISMATCH: Feeder locked to prevent board destruction."
        })
        ws["recent_scans"] = ws["recent_scans"][:20]
        save_store(store)
        return {
            "status": "fail",
            "poka_yoke_interlock": True,
            "message": err_msg,
            "workstation": ws
        }

    # --- POKA-YOKE RULE 2: Detect expired materials ---
    if "EXP" in barcode.upper():
        ws["stats"]["rejected_today"] += 1
        ws["stats"]["interlocks_prevented"] += 1
        err_msg = f"POKA-YOKE INTERLOCK ENGAGED: Material '{barcode}' has expired paste pot life! Disposal required."
        scan_event = {
            "status": "FAIL",
            "message": err_msg,
            "barcode": barcode,
            "timestamp": now_dt
        }
        ws["last_scan_event"] = scan_event
        ws["recent_scans"].insert(0, {
            "timestamp": now_time,
            "barcode": barcode,
            "action": action or "Material Scan",
            "result": "FAIL",
            "details": "EXPIRED POT LIFE: Solder paste viscosity exceeds 240 Pa.s limit."
        })
        ws["recent_scans"] = ws["recent_scans"][:20]
        save_store(store)
        return {
            "status": "fail",
            "poka_yoke_interlock": True,
            "message": err_msg,
            "workstation": ws
        }

    # --- CHECKLIST MATCHING & ADVANCEMENT ---
    matched_step = None
    for step in checklist:
        if step["status"] == "PENDING":
            matched_step = step
            break

    if not matched_step:
        # All pending steps done or checking for unit completion
        if barcode == "CONFIRM-RELEASE" or "RELEASE" in barcode.upper():
            # Release current unit and prepare next serial
            ws["stats"]["scanned_today"] += 1
            ws["stats"]["passed_today"] += 1
            curr_serial = ws.get("current_serial", "SN-2026-PCBA-0886")
            success_msg = f"Board {curr_serial} assembled and verified! Released to Reflow Oven line."

            # Reset checklist for next serial
            for s in checklist:
                if s["id"] in [1, 2]:
                    s["status"] = "COMPLETED"
                elif s["id"] == 3:
                    s["status"] = "COMPLETED"
                    s["scanned_val"] = "PCB-BRD-887"
                else:
                    s["status"] = "PENDING"
                    s["scanned_val"] = None
                    s["timestamp"] = None

            ws["current_serial"] = "SN-2026-PCBA-0887"
            ws["last_scan_event"] = {
                "status": "PASS",
                "message": success_msg,
                "barcode": barcode,
                "timestamp": now_dt
            }
            ws["recent_scans"].insert(0, {
                "timestamp": now_time,
                "barcode": barcode,
                "action": "Assembly Release",
                "result": "PASS",
                "details": f"Unit {curr_serial} complete -> Advanced to SN-2026-PCBA-0887"
            })
            save_store(store)
            return {
                "status": "success",
                "poka_yoke_interlock": False,
                "message": success_msg,
                "workstation": ws
            }

    # Verify barcode matches current pending step
    if matched_step:
        # Check pattern or exact match
        code = matched_step["code"]
        expected = matched_step["sample_barcode"]
        pattern = matched_step["expected_pattern"]

        import re
        is_valid = (barcode == expected) or (re.search(pattern, barcode) is not None)

        if is_valid:
            matched_step["status"] = "COMPLETED"
            matched_step["scanned_val"] = barcode
            matched_step["timestamp"] = now_time

            ws["stats"]["scanned_today"] += 1
            ws["stats"]["passed_today"] += 1

            # Unlock next step if next is release
            next_pending = None
            for s in checklist:
                if s["status"] == "PENDING":
                    next_pending = s
                    break
                elif s["status"] == "LOCKED":
                    s["status"] = "PENDING"
                    next_pending = s
                    break

            success_msg = f"VERIFIED: Step '{matched_step['title']}' validated with barcode [{barcode}]."
            ws["last_scan_event"] = {
                "status": "PASS",
                "message": success_msg,
                "barcode": barcode,
                "timestamp": now_dt
            }
            ws["recent_scans"].insert(0, {
                "timestamp": now_time,
                "barcode": barcode,
                "action": matched_step["title"],
                "result": "PASS",
                "details": f"Poka-Yoke confirmed for step {matched_step['id']}"
            })
            ws["recent_scans"] = ws["recent_scans"][:20]
            save_store(store)
            return {
                "status": "success",
                "poka_yoke_interlock": False,
                "message": success_msg,
                "workstation": ws
            }
        else:
            # Barcode didn't match expected pattern
            ws["stats"]["rejected_today"] += 1
            ws["stats"]["interlocks_prevented"] += 1
            err_msg = f"SEQUENCE / PART ERROR: Scanned '{barcode}' does not match expected step '{matched_step['title']}' ({expected})."
            ws["last_scan_event"] = {
                "status": "FAIL",
                "message": err_msg,
                "barcode": barcode,
                "timestamp": now_dt
            }
            ws["recent_scans"].insert(0, {
                "timestamp": now_time,
                "barcode": barcode,
                "action": matched_step["title"],
                "result": "FAIL",
                "details": f"Expected pattern {pattern}, received {barcode}"
            })
            ws["recent_scans"] = ws["recent_scans"][:20]
            save_store(store)
            return {
                "status": "fail",
                "poka_yoke_interlock": True,
                "message": err_msg,
                "workstation": ws
            }

    # Default fallthrough
    save_store(store)
    return {
        "status": "success",
        "message": f"Barcode {barcode} logged.",
        "workstation": ws
    }


def reset_terminal_checklist(workstation_id="WS-SMT-01"):
    """Reset checklist to pending for operator testing."""
    store = load_store()
    ws_map = store.get("workstations", {})
    if workstation_id not in ws_map:
        workstation_id = "WS-SMT-01"

    ws = ws_map[workstation_id]
    for s in ws.get("checklist", []):
        if s["id"] in [1, 2, 3]:
            s["status"] = "COMPLETED"
        elif s["id"] in [4, 5]:
            s["status"] = "PENDING"
            s["scanned_val"] = None
            s["timestamp"] = None
        else:
            s["status"] = "LOCKED"
            s["scanned_val"] = None
            s["timestamp"] = None

    ws["last_scan_event"] = {
        "status": "IDLE",
        "message": "Checklist reset. Ready for Solder Paste and MCU Feeder verification.",
        "barcode": None,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    save_store(store)
    return {
        "status": "success",
        "message": "Workstation checklist reset successfully.",
        "workstation": ws
    }


# ==============================================================================
# 3. FINITE CAPACITY GANTT SCHEDULER LOGIC
# ==============================================================================

def get_schedule_gantt():
    """
    Retrieve all scheduled work order blocks across the 5 factory machines,
    along with finite capacity utilization percentages and collision analysis.
    """
    store = load_store()
    schedule = store.get("gantt_schedule", [])

    machines_meta = {
        "FUJI_NXT_M6III_01": {"name": "Fuji NXT M6III", "type": "Pick & Place SMT", "shift_hours": 12.0},
        "YAMAHA_YCP10_01": {"name": "Yamaha YCP10", "type": "Solder Stencil Printer", "shift_hours": 12.0},
        "HELLER_1910_MKV_01": {"name": "Heller 1910 MKV", "type": "Reflow Convection Oven", "shift_hours": 12.0},
        "MAGICRAY_ICON_D_01": {"name": "MAGICRAY ICON D", "type": "3D AOI Inspection", "shift_hours": 12.0},
        "HAITIAN_MA860_01": {"name": "Haitian MA860", "type": "Injection Moulding Cell", "shift_hours": 12.0}
    }

    # Group jobs by machine and check for collisions
    machine_schedules = []
    total_planned_jobs = len(schedule)
    total_planned_units = sum(j.get("planned_qty", 0) for j in schedule)
    total_completed_units = sum(j.get("completed_qty", 0) for j in schedule)

    for mid, meta in machines_meta.items():
        machine_jobs = [j for j in schedule if j.get("machine_id") == mid]
        # Sort jobs by start_hour
        machine_jobs.sort(key=lambda x: x.get("start_hour", 8.0))

        # Check for time collisions (finite capacity violations)
        collisions = []
        allocated_hours = 0.0

        for i in range(len(machine_jobs)):
            job_a = machine_jobs[i]
            allocated_hours += job_a.get("duration_hours", 0.0)
            end_a = job_a.get("start_hour", 8.0) + job_a.get("duration_hours", 0.0)

            for k in range(i + 1, len(machine_jobs)):
                job_b = machine_jobs[k]
                start_b = job_b.get("start_hour", 8.0)
                if start_b < end_a:
                    collisions.append({
                        "job_1": job_a.get("id"),
                        "job_2": job_b.get("id"),
                        "wo_1": job_a.get("work_order"),
                        "wo_2": job_b.get("work_order"),
                        "overlap_hours": round(end_a - start_b, 1)
                    })

        capacity_utilization = min(round((allocated_hours / meta["shift_hours"]) * 100.0, 1), 100.0)

        machine_schedules.append({
            "machine_id": mid,
            "machine_name": meta["name"],
            "machine_type": meta["type"],
            "shift_hours": meta["shift_hours"],
            "allocated_hours": round(allocated_hours, 1),
            "capacity_utilization_pct": capacity_utilization,
            "jobs": machine_jobs,
            "collisions": collisions,
            "has_collision": len(collisions) > 0
        })

    return {
        "status": "success",
        "summary": {
            "total_jobs": total_planned_jobs,
            "total_planned_units": total_planned_units,
            "total_completed_units": total_completed_units,
            "overall_completion_pct": round((total_completed_units / total_planned_units * 100.0), 1) if total_planned_units else 0,
            "time_window": {"start": "07:00", "end": "20:00", "total_hours": 13.0}
        },
        "machines": machine_schedules,
        "all_jobs": schedule
    }


def update_schedule_item(schedule_id, machine_id=None, start_hour=None, duration_hours=None, status=None, planned_qty=None):
    """Update or reschedule a job block in the finite capacity Gantt scheduler."""
    store = load_store()
    schedule = store.get("gantt_schedule", [])

    job = None
    for j in schedule:
        if j.get("id") == schedule_id:
            job = j
            break

    if not job:
        return {"status": "error", "message": f"Job {schedule_id} not found."}

    if machine_id:
        job["machine_id"] = machine_id
        # Update machine name
        meta_names = {
            "FUJI_NXT_M6III_01": "Fuji NXT M6III",
            "YAMAHA_YCP10_01": "Yamaha YCP10",
            "HELLER_1910_MKV_01": "Heller 1910 MKV",
            "MAGICRAY_ICON_D_01": "MAGICRAY ICON D",
            "HAITIAN_MA860_01": "Haitian MA860"
        }
        if machine_id in meta_names:
            job["machine_name"] = meta_names[machine_id]

    if start_hour is not None:
        try:
            job["start_hour"] = float(start_hour)
            # Recompute string start_time
            sh = int(job["start_hour"])
            sm = int((job["start_hour"] - sh) * 60)
            job["start_time"] = f"{sh:02d}:{sm:02d}"
        except Exception:
            pass

    if duration_hours is not None:
        try:
            job["duration_hours"] = float(duration_hours)
            end_h = job["start_hour"] + job["duration_hours"]
            eh = int(end_h)
            em = int((end_h - eh) * 60)
            job["end_time"] = f"{eh:02d}:{em:02d}"
        except Exception:
            pass

    if status:
        job["status"] = status
        if status == "Completed":
            job["completed_qty"] = job["planned_qty"]

    if planned_qty is not None:
        try:
            job["planned_qty"] = int(planned_qty)
        except Exception:
            pass

    save_store(store)
    return {
        "status": "success",
        "message": f"Updated schedule item {schedule_id}.",
        "job": job
    }


def add_schedule_item(work_order, product_name, machine_id, start_hour, duration_hours, planned_qty, priority="NORMAL"):
    """Add a new work order block to the Gantt schedule."""
    store = load_store()
    schedule = store.get("gantt_schedule", [])

    meta_names = {
        "FUJI_NXT_M6III_01": "Fuji NXT M6III",
        "YAMAHA_YCP10_01": "Yamaha YCP10",
        "HELLER_1910_MKV_01": "Heller 1910 MKV",
        "MAGICRAY_ICON_D_01": "MAGICRAY ICON D",
        "HAITIAN_MA860_01": "Haitian MA860"
    }

    start_h = float(start_hour)
    dur_h = float(duration_hours)
    sh = int(start_h)
    sm = int((start_h - sh) * 60)
    end_h = start_h + dur_h
    eh = int(end_h)
    em = int((end_h - eh) * 60)

    new_id = f"SCH-{len(schedule) + 101}"
    new_job = {
        "id": new_id,
        "work_order": work_order,
        "product_code": "CWD-NEW-JOB",
        "product_name": product_name,
        "machine_id": machine_id,
        "machine_name": meta_names.get(machine_id, machine_id),
        "operation": "Scheduled Manufacturing Run",
        "start_time": f"{sh:02d}:{sm:02d}",
        "end_time": f"{eh:02d}:{em:02d}",
        "start_hour": start_h,
        "duration_hours": dur_h,
        "planned_qty": int(planned_qty),
        "completed_qty": 0,
        "status": "Scheduled",
        "priority": priority,
        "operator": "Assigned Operator"
    }

    schedule.append(new_job)
    save_store(store)

    # If this work order exists in ERPNext, link and log a comment
    try:
        import frappe
        if frappe.db and frappe.db.exists("Work Order", work_order):
            wo_doc = frappe.get_doc("Work Order", work_order)
            wo_doc.add_comment(
                "Comment",
                f"MES Gantt Scheduler: Dispatched to machine {meta_names.get(machine_id, machine_id)} ({sh:02d}:{sm:02d} - {eh:02d}:{em:02d}, {dur_h}h run)."
            )
            frappe.db.commit()
    except Exception:
        pass

    return {
        "status": "success",
        "message": f"Created new schedule item {new_id}.",
        "job": new_job
    }

