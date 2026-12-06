import hashlib
import json
import frappe

def verify_chain():
    records = frappe.get_all("Part11 Audit Record",fields=["name","record_hash","previous_hash","snapshot"],order_by="creation asc")
    if not records:
        return
    violations = []
    expected_previous = "0"*64
    for record in records:
        if record.previous_hash != expected_previous:
            violations.append({"record":record.name,"type":"CHAIN_BREAK"})
        recomputed = hashlib.sha256((record.snapshot + record.previous_hash).encode("utf-8")).hexdigest()
        if recomputed != record.record_hash:
            violations.append({"record":record.name,"type":"HASH_MISMATCH"})
        expected_previous = record.record_hash
    if violations:
        for v in violations:
            frappe.log_error(title=f"Part 11 Integrity Violation: {v['type']}",message=json.dumps(v,indent=2))
