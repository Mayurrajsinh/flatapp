import frappe
import json
from frappe import _


# ---------------------------------------------------------
# GET LIST OF TICKETS WITH CHILD TABLE
# ---------------------------------------------------------
@frappe.whitelist()
def get_maintenance_tickets(filters=None):
    """
    Returns all flat_maintanace_ticket with child table images.
    filters is optional JSON string.
    """
    filters = json.loads(filters) if filters else {}

    tickets = frappe.get_all(
        "flat_maintanace_ticket",
        filters=filters,
        fields=["*"]
    )

    for t in tickets:
        t["problem_proof"] = frappe.get_all(
            "flat_maintanace_ticket_img",
            filters={"parent": t["name"]},
            fields=["*"]
        )

    return tickets



# ---------------------------------------------------------
# GET SINGLE TICKET
# ---------------------------------------------------------
@frappe.whitelist()
def get_single_ticket(name):
    if not name:
        frappe.throw("Ticket name is required")

    doc = frappe.get_doc("flat_maintanace_ticket", name)
    data = doc.as_dict()

    # Attach child images
    data["problem_proof"] = frappe.get_all(
        "flat_maintanace_ticket_img",
        filters={"parent": name},
        fields=["*"]
    )

    return data



# ---------------------------------------------------------
# CREATE
# ---------------------------------------------------------
@frappe.whitelist()
def create_maintenance_ticket(data):
    """
    Creates parent + child table rows for flat_maintanace_ticket
    data: JSON string or object
    """
    if isinstance(data, str):
        try:
            data = json.loads(data)
        except:
            frappe.throw("Invalid JSON")

    # Extract child table list safely
    problem_proof = data.pop("problem_proof", [])

    if not isinstance(problem_proof, list):
        frappe.throw("problem_proof must be a list")

    # Create parent
    doc = frappe.get_doc({
        "doctype": "flat_maintanace_ticket",
        **data
    })
    doc.insert()

    # Insert child table rows
    for idx, row in enumerate(problem_proof, start=1):
        clean_child_row(row)

        row_doc = frappe.get_doc({
            "doctype": "flat_maintanace_ticket_img",
            "parent": doc.name,
            "parentfield": "problem_proof",
            "parenttype": "flat_maintanace_ticket",
            "idx": idx,
            **row
        })
        row_doc.insert()

    return {
        "status": "success",
        "name": doc.name
    }



# ---------------------------------------------------------
# UPDATE
# ---------------------------------------------------------
@frappe.whitelist()
def update_maintenance_ticket(name, data):
    """
    Updates parent + children (delete & replace style)
    """
    if isinstance(data, str):
        try:
            data = json.loads(data)
        except:
            frappe.throw("Invalid JSON")

    problem_proof = data.pop("problem_proof", [])

    if not isinstance(problem_proof, list):
        frappe.throw("problem_proof must be a list")

    # Load and update parent
    doc = frappe.get_doc("flat_maintanace_ticket", name)

    for key, val in data.items():
        doc.set(key, val)

    doc.save()

    # Delete old child rows
    frappe.db.sql(
        "DELETE FROM `tabflat_maintanace_ticket_img` WHERE parent=%s",
        (name,)
    )

    # Insert new child rows
    for idx, row in enumerate(problem_proof, start=1):
        clean_child_row(row)

        row_doc = frappe.get_doc({
            "doctype": "flat_maintanace_ticket_img",
            "parent": name,
            "parentfield": "problem_proof",
            "parenttype": "flat_maintanace_ticket",
            "idx": idx,
            **row
        })
        row_doc.insert()

    return {
        "status": "success",
        "name": doc.name
    }



# ---------------------------------------------------------
# DELETE
# ---------------------------------------------------------
@frappe.whitelist()
def delete_maintenance_ticket(name):
    frappe.delete_doc("flat_maintanace_ticket", name, force=True)
    return {"status": "deleted", "name": name}



# ---------------------------------------------------------
# CLEAN CHILD TABLE ROW INPUT
# ---------------------------------------------------------
def clean_child_row(row):
    """
    Removes fields that should never be carried in API update/create
    """
    for key in [
        "name", "creation", "modified", "modified_by", "owner",
        "_assign", "_comments", "_liked_by", "_user_tags"
    ]:
        row.pop(key, None)

    return row
