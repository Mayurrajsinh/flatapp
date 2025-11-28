# flatapp/api/event_plaining.py
import frappe
from frappe import _

@frappe.whitelist(allow_guest=False)
def get_event_plaining(filters=None):
    """
    GET all event_plaining with child tables
    filters: JSON string to filter
    """
    import json
    filters = json.loads(filters) if filters else {}

    events = frappe.get_all(
        "event_plaining",
        filters=filters,
        fields=["*"]
    )

    # fetch child tables
    for evt in events:
        evt["payments"] = frappe.get_all("event_payment", filters={"parent": evt["name"]}, fields=["*"])
        evt["used_resources"] = frappe.get_all("resources", filters={"parent": evt["name"]}, fields=["*"])
        evt["crockry"] = frappe.get_all("resources_crockery_types", filters={"parent": evt["name"]}, fields=["*"])
    
    return events

# @frappe.whitelist(allow_guest=False)
# def create_event_plaining(data):
#     """
#     Create event_plaining with child tables
#     data: JSON string with parent + child tables
#     """
#     import json
#     data = json.loads(data)
#     parent_data = data.copy()
#     data = json.loads(data["data"])
#     child_tables = {}

#     # Extract child tables
#     for table_name in ["payments", "used_resources", "crockry"]:
#         child_tables[table_name] = parent_data.pop(table_name, [])

#     # create parent
#     doc = frappe.get_doc({"doctype": "event_plaining", **parent_data})
#     doc.insert()

#     # insert child tables
#     for table_name, rows in child_tables.items():
#         for row in rows:
#             row_doc = frappe.get_doc({
#                 "doctype": frappe.get_meta(table_name).name,
#                 "parent": doc.name,
#                 "parentfield": table_name,
#                 "parenttype": "event_plaining",
#                 **row
#             })
#             row_doc.insert()
    
#     return {"status": "success", "name": doc.name}
@frappe.whitelist(allow_guest=False)
def create_event_plaining(data):
    import frappe, json
    if isinstance(data, str):
        try:
            data = json.loads(data)
        except:
            frappe.throw("Invalid JSON")

    # Separate flag from child tables
    resources_flag = data.pop("resources", 0)

    child_tables = {
        "event_payment": data.pop("event_payment", []),
        "resources_crockery_types": data.pop("resources_crockery_types", [])
    }

    # Create parent
    doc = frappe.get_doc({"doctype": "event_plaining", **data, "resources": resources_flag})
    doc.insert()

    # Insert child tables
    for table_name, rows in child_tables.items():
        if not isinstance(rows, list):
            frappe.throw(f"{table_name} must be a list")
        for idx, row in enumerate(rows, start=1):
            for key in ["name", "creation", "modified", "modified_by", "owner", "idx",
                        "_assign", "_comments", "_liked_by", "_user_tags"]:
                row.pop(key, None)
            row["idx"] = idx
            row_doc = frappe.get_doc({
                "doctype": table_name,
                "parent": doc.name,
                "parentfield": table_name,
                "parenttype": "event_plaining",
                **row
            })
            row_doc.insert()

    return {"status": "success", "name": doc.name}

@frappe.whitelist(allow_guest=False)
def update_event_plaining(name, data):
    """
    Update parent and child tables (like create_event_plaining)
    """
    import frappe, json

    # If data is string, parse JSON
    if isinstance(data, str):
        try:
            data = json.loads(data)
        except:
            frappe.throw("Invalid JSON")

    # Separate flag from child tables
    resources_flag = data.pop("resources", 0)

    # Map child tables
    child_tables = {
        "event_payment": data.pop("event_payment", []),
        "resources_crockery_types": data.pop("resources_crockery_types", [])
    }

    # Load parent doc
    doc = frappe.get_doc("event_plaining", name)

    # Update parent fields
    for key, value in data.items():
        doc.set(key, value)
    doc.set("resources", resources_flag)
    doc.save()

    # Update child tables: clear old rows and insert new
    for table_name, rows in child_tables.items():
        if not isinstance(rows, list):
            frappe.throw(f"{table_name} must be a list")

        # Delete old rows
        frappe.db.sql(f"DELETE FROM `tab{table_name}` WHERE parent=%s", doc.name)

        # Insert new rows
        for idx, row in enumerate(rows, start=1):
            for key in ["name", "creation", "modified", "modified_by", "owner", "idx",
                        "_assign", "_comments", "_liked_by", "_user_tags"]:
                row.pop(key, None)
            row["idx"] = idx
            row_doc = frappe.get_doc({
                "doctype": table_name,
                "parent": doc.name,
                "parentfield": table_name,
                "parenttype": "event_plaining",
                **row
            })
            row_doc.insert()

    return {"status": "success", "name": doc.name}

@frappe.whitelist(allow_guest=False)
def delete_event_plaining(name):
    frappe.delete_doc("event_plaining", name, force=True)
    return {"status": "deleted", "name": name}
