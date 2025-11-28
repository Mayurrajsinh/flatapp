# flatapp/api/announcement.py
import frappe
from frappe import _
from frappe.utils import today

@frappe.whitelist()
def get_announcements(block=None):
    if not block:
        frappe.throw(_("Block is required"))

    today_date = today()
    try:
        announcements = frappe.get_all(
            "Announcement",
            filters={
                "block_number": block,
                "is_active": 1,
                "start_date": ["<=", today_date],
                "end_date": [">=", today_date]
            },
            fields=["name", "title", "message", "start_date", "end_date", "is_active"]
        )
        return {"message": announcements}
    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "get_announcements_error")
        frappe.throw(_("Something went wrong"))
