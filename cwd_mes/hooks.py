app_name = "cwd_mes"
app_title = "CWD MES"
app_publisher = "CWDIN Engineering"
app_description = "CWDIN MES Manufacturing Execution System"
app_email = "engineering@cwdin.com"
app_license = "MIT"

required_apps = ["erpnext"]

app_logo_url = "/assets/cwd_mes/images/cwd-mes-logo.svg"

# Includes in <head>
# ------------------
# include js, css files in header of desk.html
app_include_js = "/assets/cwd_mes/js/cwd_mes_desk.js"

add_to_apps_screen = [
    {
        "name": "cwd_mes",
        "logo": "/assets/cwd_mes/images/cwd-mes-logo.svg",
        "title": "CWD MES",
        "route": "/desk/mes-dashboard",
        "has_permission": "cwd_mes.setup.has_app_permission",
    }
]

# Installation / Migration / Uninstall Hooks
# ------------------------------------------
after_install = "cwd_mes.setup.after_install"
after_migrate = "cwd_mes.setup.after_migrate"
before_uninstall = "cwd_mes.setup.before_uninstall"

# Website route rules
website_route_rules = [
    {"from_route": "/mes-dashboard", "to_route": "mes_dashboard"}
]
