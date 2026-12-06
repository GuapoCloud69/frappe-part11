import frappe
from frappe.model.document import Document

class Part11AuditRecord(Document):
    def before_save(self):
        if not self.is_new():
            frappe.throw("Part 11 Audit Records are immutable.", frappe.PermissionError)
    def before_cancel(self):
        frappe.throw("Part 11 Audit Records cannot be cancelled.", frappe.PermissionError)
    def before_trash(self):
        frappe.throw("Part 11 Audit Records cannot be deleted.", frappe.PermissionError)
