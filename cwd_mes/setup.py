import os
import socket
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


def _is_truthy(val, default=True):
    if val is None:
        return default
    if isinstance(val, bool):
        return val
    if isinstance(val, (int, float)):
        return bool(val)
    return str(val).strip().lower() not in ("0", "false", "no", "off", "")


def has_app_permission():
    """Control CWD MES icon visibility on the Frappe Desk app screen.

    Controlled by site_config.json keys:
      - enable_mes (default True): set to 0/false to hide the icon without uninstalling.
      - mes_require_edge (default False): set to 1/true to show the icon only when the
        MES MQTT/edge broker (mes_mqtt_host:mes_mqtt_port) is reachable.
    """
    if frappe.session.user == "Guest":
        return False

    if not _is_truthy(frappe.conf.get("enable_mes"), default=True):
        return False

    if _is_truthy(frappe.conf.get("mes_require_edge"), default=False):
        host = frappe.conf.get("mes_mqtt_host") or "172.17.0.1"
        port = int(frappe.conf.get("mes_mqtt_port") or 1883)
        try:
            with socket.create_connection((host, port), timeout=0.3):
                return True
        except OSError:
            return False

    return True
