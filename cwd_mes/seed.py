import frappe

def run():
    print("Seeding CWDIN demo manufacturing data...")
    # 1. Create demo Item if not exists
    if not frappe.db.exists("Item", "CWD-SOUNDBOX-MAIN-PCB"):
        item = frappe.get_doc({
            "doctype": "Item",
            "item_code": "CWD-SOUNDBOX-MAIN-PCB",
            "item_name": "CWD Soundbox Main PCB Assembly (Demo)",
            "item_group": "Products",
            "stock_uom": "Nos",
            "is_stock_item": 1
        })
        item.insert(ignore_permissions=True)
        print("Created demo Item: CWD-SOUNDBOX-MAIN-PCB")
    else:
        print("Demo Item exists.")

    # 2. Create demo Workstation if not exists
    if not frappe.db.exists("Workstation", "SMT-LINE-01"):
        ws = frappe.get_doc({
            "doctype": "Workstation",
            "workstation_name": "SMT-LINE-01",
            "hour_rate": 150.0
        })
        ws.insert(ignore_permissions=True)
        print("Created demo Workstation: SMT-LINE-01")
    else:
        print("Demo Workstation exists.")

    frappe.db.commit()
    print("Demo seed complete.")

