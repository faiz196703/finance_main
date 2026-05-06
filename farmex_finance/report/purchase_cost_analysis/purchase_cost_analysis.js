frappe.query_reports["Purchase Cost Analysis"] = {
    "filters": [
        {
            "fieldname": "voucher_type",
            "label": "Voucher Type",
            "fieldtype": "Select",
            "options": ["Purchase Receipt", "Purchase Invoice"],
            "default":"Purchase Receipt",
            "reqd": 1
        },
        {
            "fieldname": "from_date",
            "label": "From Date",
            "fieldtype": "Date",
            "default": frappe.datetime.get_today(),
            "reqd": 1
        },
        {
            "fieldname": "to_date",
            "label": "To Date",
            "fieldtype": "Date",
            "default": frappe.datetime.get_today(),
            "reqd": 1
        }
    ]
};
