# your_app/your_app/utils/mandatory_remove.py

import frappe

def remove_mandatory_fields(doctype_name: str):
    """
    Remove all mandatory (reqd) flags from both standard DocFields
    and Custom Fields for the given DocType.
    """

    # Verify doctype exists
    if not frappe.db.exists("DocType", doctype_name):
        frappe.throw(f"DocType '{doctype_name}' does not exist.")

    # ----------------------------
    # Standard Fields
    # ----------------------------
    std_fields = frappe.get_all(
        "DocField",
        filters={"parent": doctype_name, "reqd": 1},
        fields=["name"]
    )
    for df in std_fields:
        frappe.db.set_value("DocField", df.name, "reqd", 0)

    # ----------------------------
    # Custom Fields
    # ----------------------------
    cust_fields = frappe.get_all(
        "Custom Field",
        filters={"dt": doctype_name, "reqd": 1},
        fields=["name"]
    )
    for cf in cust_fields:
        frappe.db.set_value("Custom Field", cf.name, "reqd", 0)

    # ----------------------------
    # Apply Changes
    # ----------------------------
    frappe.clear_cache(doctype=doctype_name)
