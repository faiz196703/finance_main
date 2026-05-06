// Copyright (c) 2025, Pooja Vadher and contributors
// For license information, please see license.txt

frappe.query_reports["PDC Register"] = {
	"filters": [
        {
            "fieldname": "company",
            "label": __("Company"),
            "fieldtype": "Link",
            "options": "Company",
            "reqd": 1,
            "default": frappe.defaults.get_user_default("Company")
        },
        {
            "fieldname": "from_posting_date",
            "label": __("From Posting Date"),
            "fieldtype": "Date",
            "reqd": 1,
            "default": frappe.datetime.add_months(frappe.datetime.get_today(), -1)  // One month before today
        },
        {
            "fieldname": "to_posting_date",
            "label": __("To Posting Date"),
            "fieldtype": "Date",
            "reqd": 1,
            "default": frappe.datetime.get_today()  // Today's date
        },
        {
            "fieldname": "from_cheque_date",
            "label": __("From Check Date"),
            "fieldtype": "Date"
        },
        {
            "fieldname": "to_cheque_date",
            "label": __("To Check Date"),
            "fieldtype": "Date"
        },
        {
            "fieldname": "party",
            "label": __("Party"),
            "fieldtype": "Link",
            "options": "Customer",
            "get_query": function () {
                return {
                    "filters": {
                        "disabled": 0
                    }
                };
            }
        },
        {
            "fieldname": "mode_of_payment",
            "label": __("Mode of Payment"),
            "fieldtype": "Select",
            "options": ["", "Received PDC", "Paid PDC","Cheque"],  // Only these two options
            "default": ""
        }
    ]
};
