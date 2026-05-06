// Copyright (c) 2024, Pooja Vadher and contributors
// For license information, please see license.txt

frappe.ui.form.on("Cheque Book Manager", {
    validate: function (frm) {
        if (!/^\d+$/.test(frm.doc.from_number) || !/^\d+$/.test(frm.doc.to_number)) {
            frappe.msgprint(__('The "From Number" or "To Number" field must contain only numeric values.'));
            frappe.validated = false;
        }
        frm.set_value('available_cheques', parseInt(frm.doc.to_number - frm.doc.from_number) + 1);
    },
    from_number: function (frm) {
        frm.set_value('last_cheque_no', parseInt(frm.doc.from_number - 1));
    },
    to_number: function (frm) {
        frm.set_value('no_of_cheques', parseInt(frm.doc.to_number - frm.doc.from_number) + 1);
    }
});
