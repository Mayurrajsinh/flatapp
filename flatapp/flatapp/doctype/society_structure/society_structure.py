import frappe
from frappe.model.document import Document
from frappe.utils import cint

class society_structure(Document):
    pass

@frappe.whitelist()
def generate_structure(docname):
    doc = frappe.get_doc("society_structure", docname)

    doc.generated_structure = []

    block_count = cint(doc.block_count)
    floors = cint(doc.floors)
    flats_per_floor = cint(doc.floor_per_flats)

    # Block sequence logic
    block_seq = doc.block_seq or ""
    block_names = []

    if block_seq.upper() == "A-Z":
        for i in range(block_count):
            block_names.append(chr(65 + i))
    else:
        for i in range(block_count):
            block_names.append(f"{block_seq}{i+1}" if block_seq else str(i+1))

    # Flat sequence logic
    raw_flat_seq = (doc.flat_seq or "").strip()

    # default
    flat_seq = 1

    # If select box has numeric values like 1,10,50,100…
    try:
        flat_seq = int(raw_flat_seq)
    except:
        flat_seq = 1

    for block_name in block_names:
        for f in range(floors):
            floor_no = f + 1
            flat_numbers = []

            if flat_seq == 1:
                # Case: pure continuous numbering
                base = (floor_no - 1) * flats_per_floor
                for fl in range(flats_per_floor):
                    flat_numbers.append(str(base + fl + 1))

            else:
                # Case: floor jump always 10
                # Example: flat_seq = 50
                # floor 1 --> 51,52,53
                # floor 2 --> 61,62,63
                # floor 3 --> 71,72,73
                start = flat_seq + ((floor_no - 1) * 10)
                for fl in range(flats_per_floor):
                    flat_numbers.append(str(start + fl))

            doc.append("generated_structure", {
                "block": block_name,
                "floor": floor_no,
                "flat_no": ", ".join(flat_numbers)
            })

    doc.save()
    return {"rows": len(doc.generated_structure)}
