import os
import frappe

def get_context(context):
    if frappe.session.user == "Guest":
        frappe.local.flags.redirect_location = "/login?redirect-to=/mes_dashboard"
        raise frappe.Redirect

    user_theme = (frappe.db.get_value("User", frappe.session.user, "desk_theme") or "Light").lower()
    if user_theme == "automatic":
        user_theme = "dark"
    context.desk_theme = user_theme

    # Discover built bundles dynamically from public/assets
    app_path = frappe.get_app_path("cwd_mes")
    assets_dir = os.path.join(app_path, "public", "assets")

    js_files = []
    css_files = []

    if os.path.exists(assets_dir):
        # Sort files by modification time descending to grab latest build
        files = sorted(
            os.listdir(assets_dir),
            key=lambda x: os.path.getmtime(os.path.join(assets_dir, x)),
            reverse=True,
        )
        for f in files:
            if f.startswith("index-") and f.endswith(".js") and not js_files:
                js_files.append(f"/assets/cwd_mes/assets/{f}")
            elif f.startswith("index-") and f.endswith(".css") and not css_files:
                css_files.append(f"/assets/cwd_mes/assets/{f}")

    context.js_files = js_files
    context.css_files = css_files
    return context

