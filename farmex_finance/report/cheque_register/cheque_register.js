// Copyright (c) 2024, Pooja Vadher and contributors
// For license information, please see license.txt

frappe.query_reports["Cheque Register"] = {
	"filters": [
		{
			"fieldname": "bank_account",
			"label": __("Bank Account"),
			"fieldtype": "Link",
			"options": "Account",
			"get_query": function () {
				return {
					filters: {
						account_type: "Bank"
					}
				};
			}
		},
		{
			"fieldname": "cheque_book_name",
			"label": __("Cheque Book Name"),
			"fieldtype": "Link",
			"options": "Cheque Book Manager",
		},
		{
			"fieldname": "min_available_cheques",
			"label": __("Min Available Cheques"),
			"fieldtype": "Int",
			"reqd": 0,
			"default": 0,
			"description": __("Filter cheques where available cheques are greater than this number.")
		},
		{
			"fieldname": "group_by",
			"label": __("Group By"),
			"fieldtype": "Select",
			"options": [
				{ "label": __("Cheque Book Name"), "value": "cheque_book_name" },
				{ "label": __("Bank Account"), "value": "bank_account" }
			],
			"default": "cheque_book_name",
			"description": __("Group the report by Cheque Book Name or Bank Account.")
		}
	]
};
