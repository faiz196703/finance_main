// Copyright (c) 2025, Pooja Vadher and contributors
// For license information, please see license.txt

frappe.query_reports["New Sales Register"] = {
	"filters": [
		{
			"fieldname": "from_date",
			"label": "From Date",
			"fieldtype": "Date",
			"default": frappe.datetime.add_months(frappe.datetime.get_today(), -1),
			"reqd": 1
		},
		{
			"fieldname": "to_date",
			"label": "To Date",
			"fieldtype": "Date",
			"default": frappe.datetime.get_today(),
			"reqd": 1
		},
		{
			"fieldname": "voucher_no",
			"label": "Voucher No",
			"fieldtype": "MultiSelectList",
			"get_data": function(txt) {
				return frappe.db.get_link_options('Sales Invoice', txt);
			}
		},
		{
			"fieldname": "customer",
			"label": "Customer",
			"fieldtype": "MultiSelectList",
			"get_data": function(txt) {
				return frappe.db.get_link_options('Customer', txt);
			}
		},
		{
			"fieldname": "supplier",
			"label": "Supplier",
			"fieldtype": "MultiSelectList",
			"get_data": function(txt) {
				return frappe.db.get_link_options('Supplier', txt);
			}
		},
		{
			"fieldname": "item",
			"label": "Item",
			"fieldtype": "MultiSelectList",
			"get_data": function(txt) {
				return frappe.db.get_link_options('Item', txt);
			}
		},
		{
			"fieldname": "item_group",
			"label": "Item Group",
			"fieldtype": "MultiSelectList",
			"get_data": function(txt) {
				return frappe.db.get_link_options('Item Group', txt);
			}
		},
		{
			"fieldname": "sales_person",
			"label": "Sales Person",
			"fieldtype": "MultiSelectList",
			"get_data": function(txt) {
				return frappe.db.get_link_options('Sales Person', txt);
			}
		},
		{
			"fieldname": "department",
			"label": "Department",
			"fieldtype": "MultiSelectList",
			"get_data": function(txt) {
				return frappe.db.get_link_options('Department', txt);
			}
		},
		{
			"fieldname": "territory",
			"label": "Territory",
			"fieldtype": "MultiSelectList",
			"get_data": function(txt) {
				return frappe.db.get_link_options('Territory', txt);
			}
		},
		{
			"fieldname": "include_foc",
			"label": "Include FOC in report",
			"fieldtype": "Check",
			"default": 0
		}
	]
}
