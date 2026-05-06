frappe.query_reports["VAT Report"] = {
    "filters": [
        {
            "fieldname": "voucher_type",
            "label": "Voucher Type",
            "fieldtype": "Select",
            "options": "\nSales Invoice\nSales Credit Note\nPurchase Invoice\nPurchase Invoice Import\nPurchase Return",
            "default": "Sales Invoice",
            "reqd": 1
        },
        {
            "fieldname": "from_date",
            "label": "From Date",
            "fieldtype": "Date",
            "default": frappe.datetime.month_start(),
            "reqd": 1
        },
        {
            "fieldname": "to_date",
            "label": "To Date",
            "fieldtype": "Date",
            "default": frappe.datetime.month_end(),
            "reqd": 1
        }
    ]
};
