import frappe
import json
from frappe import _

# ---------------------------------------------------------
# GET LIST OF SOCIETIES WITH CHILD TABLE
# ---------------------------------------------------------
@frappe.whitelist()
def get_societies(filters=None):
    """
    Returns all societies with generated_structure child table.
    filters: optional JSON string
    """
    filters = json.loads(filters) if filters else {}

    societies = frappe.get_all(
        "society_structure",
        filters=filters,
        fields=["*"]
    )

    for s in societies:
        s["generated_structure"] = frappe.get_all(
            "appartment_flat_structure",
            filters={"parent": s["name"]},
            fields=["*"],
            order_by="idx asc"
        )

    return societies

# ---------------------------------------------------------
# GET SINGLE SOCIETY
# ---------------------------------------------------------
@frappe.whitelist()
def get_single_society(name):
    if not name:
        frappe.throw("Society name is required")

    doc = frappe.get_doc("society_structure", name)
    data = doc.as_dict()

    # Attach child table
    data["generated_structure"] = frappe.get_all(
        "appartment_flat_structure",
        filters={"parent": name},
        fields=["*"],
        order_by="idx asc"
    )

    return data

# ---------------------------------------------------------
# CREATE SOCIETY
# ---------------------------------------------------------
@frappe.whitelist()
def create_society(data):
    """
    Creates society_structure with child table
    data: JSON string or dict
    """
    if isinstance(data, str):
        try:
            data = json.loads(data)
        except:
            frappe.throw("Invalid JSON")

    generated_structure = data.pop("generated_structure", [])
    if not isinstance(generated_structure, list):
        frappe.throw("generated_structure must be a list")

    # Create parent
    doc = frappe.get_doc({
        "doctype": "society_structure",
        **data
    })
    doc.insert()

    # Create child rows
    for idx, row in enumerate(generated_structure, start=1):
        clean_child_row(row)
        row_doc = frappe.get_doc({
            "doctype": "appartment_flat_structure",
            "parent": doc.name,
            "parentfield": "generated_structure",
            "parenttype": "society_structure",
            "idx": idx,
            **row
        })
        row_doc.insert()

    return {"status": "success", "name": doc.name}



@frappe.whitelist()
def api_generate_structure(docname, block_count=None, floors=None, floor_per_flats=None, block_seq=None, flat_seq=None):
    doc = frappe.get_doc("society_structure", docname)

    # Overwrite doc fields with API parameters if provided
    if block_count: doc.block_count = cint(block_count)
    if floors: doc.floors = cint(floors)
    if floor_per_flats: doc.floor_per_flats = cint(floor_per_flats)
    if block_seq: doc.block_seq = block_seq
    if flat_seq: doc.flat_seq = flat_seq

    doc.generated_structure = []

    # Block sequence logic
    block_names = []
    bc = cint(doc.block_count)
    if (doc.block_seq or "").upper() == "A-Z":
        block_names = [chr(65 + i) for i in range(bc)]
    else:
        block_names = [f"{doc.block_seq}{i+1}" if doc.block_seq else str(i+1) for i in range(bc)]

    flrs = cint(doc.floors)
    flats_per_flr = cint(doc.floor_per_flats)
    raw_flat_seq = (doc.flat_seq or "").strip()
    
    try:
        flat_seq_val = int(raw_flat_seq)
    except:
        flat_seq_val = 1

    for block_name in block_names:
        for f in range(flrs):
            floor_no = f + 1
            flat_numbers = []

            if flat_seq_val == 1:
                base = (floor_no - 1) * flats_per_flr
                flat_numbers = [str(base + fl + 1) for fl in range(flats_per_flr)]
            else:
                start = flat_seq_val + ((floor_no - 1) * 10)
                flat_numbers = [str(start + fl) for fl in range(flats_per_flr)]

            doc.append("generated_structure", {
                "block": block_name,
                "floor": floor_no,
                "flat_no": ", ".join(flat_numbers)
            })

    doc.save()
    return {"rows": len(doc.generated_structure)}

# ---------------------------------------------------------
# UPDATE SOCIETY
# ---------------------------------------------------------
@frappe.whitelist()
def update_society(name, data):
    """
    Updates society_structure + child table (delete & replace style)
    """
    if isinstance(data, str):
        try:
            data = json.loads(data)
        except:
            frappe.throw("Invalid JSON")

    generated_structure = data.pop("generated_structure", [])
    if not isinstance(generated_structure, list):
        frappe.throw("generated_structure must be a list")

    # Load parent
    doc = frappe.get_doc("society_structure", name)
    for key, val in data.items():
        doc.set(key, val)
    doc.save()

    # Delete old child rows
    frappe.db.sql(
        "DELETE FROM `tabappartment_flat_structure` WHERE parent=%s",
        (name,)
    )

    # Insert new child rows
    for idx, row in enumerate(generated_structure, start=1):
        clean_child_row(row)
        row_doc = frappe.get_doc({
            "doctype": "appartment_flat_structure",
            "parent": name,
            "parentfield": "generated_structure",
            "parenttype": "society_structure",
            "idx": idx,
            **row
        })
        row_doc.insert()

    return {"status": "success", "name": doc.name}

# ---------------------------------------------------------
# DELETE SOCIETY
# ---------------------------------------------------------
@frappe.whitelist()
def delete_society(name):
    frappe.delete_doc("society_structure", name, force=True)
    return {"status": "deleted", "name": name}

# ---------------------------------------------------------
# CLEAN CHILD ROW INPUT
# ---------------------------------------------------------
def clean_child_row(row):
    """
    Removes system fields from child row before insert/update
    """
    for key in ["name", "creation", "modified", "modified_by", "owner",
                "_assign", "_comments", "_liked_by", "_user_tags"]:
        row.pop(key, None)
    return row
