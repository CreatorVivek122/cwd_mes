import os
import frappe


INDEX_SPECS = [
    ("Machine Data Log", "idx_machine_creation", ("machine", "creation")),
    ("Machine Data Log", "idx_machine_event_time", ("machine", "event_time")),
    ("Machine Production Log", "idx_prod_machine_creation", ("machine", "creation")),
    ("Machine Production Log", "idx_prod_machine_event_time", ("machine", "event_time")),
]


def ensure_db_indexes():
    """Ensure high-volume MES log tables have composite (machine, creation/event_time) indexes."""
    for doctype, index_name, columns in INDEX_SPECS:
        if not frappe.db.table_exists(doctype):
            continue
        table = f"tab{doctype}"
        existing = frappe.db.sql(
            f"SHOW INDEX FROM `{table}` WHERE Key_name = %s",
            (index_name,),
        )
        if not existing:
            cols_sql = ", ".join(f"`{col}`" for col in columns)
            frappe.db.sql_ddl(f"ALTER TABLE `{table}` ADD INDEX `{index_name}` ({cols_sql})")


def after_install():
    """Post-install hook: add performance indexes and initialize per-site MES store."""
    ensure_db_indexes()
    from cwd_mes import advanced_mes

    advanced_mes.load_store()
    frappe.db.commit()


def after_migrate():
    """Post-migrate hook: verify composite indexes and per-site store exist across updates."""
    ensure_db_indexes()
    from cwd_mes import advanced_mes

    advanced_mes.load_store()


def before_uninstall():
    """Cleanup cached telemetry keys and per-site store on app uninstall."""
    try:
        cache = frappe.cache()
        if hasattr(cache, "delete_keys"):
            cache.delete_keys("mes_live_telemetry:*")
    except Exception:
        pass

    try:
        store_path = frappe.get_site_path("private", "files", "advanced_mes_store.json")
        if os.path.exists(store_path):
            os.remove(store_path)
    except Exception:
        pass
