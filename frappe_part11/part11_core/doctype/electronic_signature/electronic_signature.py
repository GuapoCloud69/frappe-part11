import hashlib, json
import frappe
from frappe.model.document import Document
from frappe.utils import now_datetime

class ElectronicSignature(Document):
    def before_save(self):
        if not self.is_new():
            frappe.throw("Electronic Signatures are immutable.", frappe.PermissionError)
    def before_trash(self):
        frappe.throw("Electronic Signatures cannot be deleted.", frappe.PermissionError)

@frappe.whitelist()
def sign_document(doctype, docname, meaning, reason=None, password=None):
    if not password:
        frappe.throw("Password is required for electronic signature.")
    user = frappe.session.user
    if not frappe.local.login_manager.check_password(user, password):
        frappe.throw("Authentication failed.")
    doc = frappe.get_doc(doctype, docname)
    doc_snapshot = json.dumps(doc.as_dict(), default=str, sort_keys=True)
    document_hash = hashlib.sha256(doc_snapshot.encode("utf-8")).hexdigest()
    sig_payload = f"{user}|{meaning}|{document_hash}|{now_datetime()}"
    signature_hash = hashlib.sha256(sig_payload.encode("utf-8")).hexdigest()
    sig = frappe.get_doc({
        "doctype": "Electronic Signature",
        "reference_doctype": doctype,
        "reference_name": docname,
        "signer": user,
        "signed_at": now_datetime(),
        "signing_meaning": meaning,
        "signing_reason": reason or "",
        "auth_method": "Password Re-entry",
        "document_hash": document_hash,
        "signature_hash": signature_hash,
    }).insert(ignore_permissions=True)
    return {"signature": sig.name, "hash": signature_hash}
