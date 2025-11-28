frappe.ui.form.on("Sales Invoice", {
    validate(frm) {
        // Remove mandatory from ANY field dynamically
        removeAllMandatory(frm);
    }
});

function removeAllMandatory(frm) {
    // Step 1: Remove reqd flags from all fields at runtime
    frm.fields_dict && Object.keys(frm.fields_dict).forEach(key => {
        let df = frm.fields_dict[key].df;
        df.reqd = 0;
        df.mandatory_depends_on = null;
        df.depends_on = null;
    });

    // Step 2: Also fix mandatory inside child tables
    frm.meta.fields.forEach(df => {
        if (df.fieldtype === "Table") {
            let childMeta = frappe.get_meta(df.options);
            childMeta.fields.forEach(cdf => {
                cdf.reqd = 0;
                cdf.mandatory_depends_on = null;
                cdf.depends_on = null;
            });
        }
    });

    // Step 3: Remove frontend red highlights
    frm.$wrapper.find('.reqd').removeClass('reqd');
    frm.$wrapper.find('.has-error').removeClass('has-error');
}
