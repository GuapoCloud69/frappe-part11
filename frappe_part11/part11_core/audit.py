import hashlib
import json
import frappe
from frappe.utils import now_datetime

SKIP_DOCTYPES = {
    "Part11 Audit Record", "Communication", "Activity Log",
    "Access Log", "Error Log", "Scheduled Job Log", "Version",
}

def capture_event(doc, method):
    if doc.doctype in SKIP_DOCTYPES:
        return
    event_type = _resolve_event_type(method)
    snapshot = _build_snapshot(doc, event_type)
    previous_hash = _get_previous_hash()
    record_hash = _compute_hash(snapshot, previous_hash)
    frappe.get_doc({
        "doctype": "Part11 Audit Record",
        "event_type": event_type,
        "reference_doctype": doc.doctype,
        "reference_name": doc.name,
        "user": frappe.session.user,
        "timestamp": now_datetime(),
        "snapshot": json.dumps(snapshot, default=str, sort_keys=True),
        "previous_hash": previous_hash,
        "record_hash": record_hash,
    }).insert(ignore_permissions=True)

def _resolve_event_type(method):
    return {"after_insert":"CREATE","on_update":"UPDATE","on_submit":"SUBMIT","on_cancel":"CANCEL","on_trash":"DELETE"}.get(method,"UNKNOWN")

def _build_snapshot(doc, event_type):
    return {"doctype":doc.doctype,"name":doc.name,"event":event_type,"owner":doc.owner,"modified_by":getattr(doc,"modified_by",frappe.session.user),"data":doc.as_dict()}

def _get_previous_hash():
    last = frappe.db.get_value("Part11 Audit Record",filters={},fieldname="record_hash",order_by="creation desc")
    return last or "0"*64

def _compute_hash(snapshot, previous_hash):
    payload = json.dumps(snapshot, default=str, sort_keys=True) + previous_hash
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()
