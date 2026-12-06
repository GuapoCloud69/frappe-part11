app_name = "frappe_part11"
app_title = "21 CFR Part 11 Compliance"
app_publisher = "Sui-Generis LLC"
app_description = "FDA 21 CFR Part 11 electronic records and signatures compliance for ERPNext"
app_email = "andrew@hermesrelay.dev"
app_license = "MIT"
required_apps = ["frappe", "erpnext"]

doc_events = {
    "*": {
        "after_insert": "frappe_part11.part11_core.audit.capture_event",
        "on_update": "frappe_part11.part11_core.audit.capture_event",
        "on_submit": "frappe_part11.part11_core.audit.capture_event",
        "on_cancel": "frappe_part11.part11_core.audit.capture_event",
        "on_trash": "frappe_part11.part11_core.audit.capture_event",
    }
}

scheduler_events = {
    "daily": ["frappe_part11.part11_core.integrity.verify_chain"]
}

app_include_js = "/assets/frappe_part11/js/esignature.js"
app_include_css = "/assets/frappe_part11/css/part11.css"
