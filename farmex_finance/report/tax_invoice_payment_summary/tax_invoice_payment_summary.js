frappe.query_reports["Tax Invoice Payment Summary"] = {
	"filters": [
		{
			"fieldname": "invoice_from_date",
			"label": "Tax Invoice From Date",
			"fieldtype": "Date",
			"default": frappe.datetime.add_months(frappe.datetime.get_today(), -1)
		},
		{
			"fieldname": "invoice_to_date",
			"label": "Tax Invoice To Date",
			"fieldtype": "Date",
			"default": frappe.datetime.get_today()
		},
		{
			"fieldname": "payment_from_date",
			"label": "Payment From Date",
			"fieldtype": "Date"
		},
		{
			"fieldname": "payment_to_date",
			"label": "Payment To Date",
			"fieldtype": "Date"
		},
		{
			"fieldname": "customer",
			"label": "Customer",
			"fieldtype": "Link",
			"options": "Customer"
		},
		{
			"fieldname": "sales_invoice",
			"label": "Sales Invoice",
			"fieldtype": "Link",
			"options": "Sales Invoice"
		},
		{
			"fieldname": "sales_person",
			"label": "Sales Person",
			"fieldtype": "Link",
			"options": "Sales Person"
		}
	]
};
