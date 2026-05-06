frappe.query_reports["Pending Delivery of Sales Orders"] = {
		"filters": [
			{
				"fieldname": "sales_order",
				"label": "Sales Order",
				"fieldtype": "Link",
				"options": "Sales Order"
			},
			{
				"fieldname": "item_code",
				"label": "Item",
				"fieldtype": "Link",
				"options": "Item"
			},
			{
				"fieldname": "branch",
				"label": "Branch",
				"fieldtype": "Link",
				"options": "Branch"
			},
			{
				"fieldname": "from_date",
				"label": "From Date",
				"fieldtype": "Date",
				"default": frappe.datetime.month_start()
			},
			{
				"fieldname": "to_date",
				"label": "To Date",
				"fieldtype": "Date",
				"default": frappe.datetime.month_end()
			}
		]
	};
	