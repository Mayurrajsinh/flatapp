import frappe
from erpnext.accounts.doctype.sales_invoice.sales_invoice import SalesInvoice

class CustomSalesInvoice(SalesInvoice):

    def validate(self):
        # FIRST: disable mandatory + validations
        self.apply_global_ignore_flags()

        # SECOND: ensure items table is never empty
        self.ensure_items_not_empty()

        # THIRD: auto-fill mandatory fields ERPNext expects
        self.auto_fill_missing_fields()

        # FINALLY: call ERPNext's validation AFTER fixing everything
        super().validate()


    # ---------------------------------------------------------------
    # 1. Disable ERPNext validation layers
    # ---------------------------------------------------------------
    def apply_global_ignore_flags(self):
        self.flags.ignore_mandatory = True
        self.flags.ignore_validate = True
        self.flags.ignore_validate_update_after_submit = True
        self.flags.ignore_links = True
        self.flags.ignore_on_update = True
        self.flags.ignore_permissions = True


    # ---------------------------------------------------------------
    # 2. If items list is empty → add placeholder row
    # ---------------------------------------------------------------
    def ensure_items_not_empty(self):
        if not self.items or len(self.items) == 0:
            income_account = (
                frappe.db.get_default("income_account")
                or frappe.db.get_value("Account", {"is_group": 0}, "name")
            )

            self.append("items", {
                "item_code": "DUMMY-ITEM",
                "item_name": "Placeholder Item",
                "description": "Auto-generated placeholder item",
                "qty": 1,
                "rate": 0,
                "uom": "Nos",
                "income_account": income_account,
            })


    # ---------------------------------------------------------------
    # 3. Fix missing fields (due_date, income account)
    # ---------------------------------------------------------------
    def auto_fill_missing_fields(self):

        # due date
        if not self.due_date:
            self.due_date = self.posting_date

        # fix missing income account for all items
        income_account = (
            frappe.db.get_default("income_account")
            or frappe.db.get_value("Account", {"is_group": 0}, "name")
        )

        for item in self.items:
            if not item.income_account:
                item.income_account = income_account
