frappe.ui.form.on("society_structure", {
    refresh(frm) {
        frm.add_custom_button("Generate Structure", () => {

            // Ensure document is saved
            if (!frm.doc.name) {
                frappe.msgprint("Please save the document first.");
                return;
            }

            // Determine method to call:
            // Option 1: Python method in app
            const pythonMethod = "flatapp.flatapp.doctype.society_structure.society_structure.generate_structure"


            // Option 2: Server Script API (uncomment if using Server Script)
            // const pythonMethod = "frappe.server_script.api.execute_api_script";

            // Build arguments
            const args = { docname: frm.doc.name };
            // If using Server Script API, pass script_name and kwargs
            // const args = { script_name: "generate_society_structure", kwargs: { docname: frm.doc.name } };

            frappe.call({
                method: pythonMethod,
                args: args,
                freeze: true,
                freeze_message: "Generating structure...",
                callback: function(r) {
                    console.log("generate_structure response:", r);
                    if (r && r.message) {
                        frappe.msgprint(`Generated ${r.message.rows || 0} rows.`);
                    }
                    frm.reload_doc();
                },
                error: function(err) {
                    console.error("generate_structure error:", err);
                    frappe.msgprint("Error generating structure — check server logs.");
                }
            });
        });
    }
});
