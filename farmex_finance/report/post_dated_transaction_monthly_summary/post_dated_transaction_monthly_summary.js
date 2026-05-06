// Copyright (c) 2024, Pooja Vadher and contributors
// For license information, please see license.txt

frappe.query_reports["Post-Dated Transaction Monthly Summary"] = {
	"filters": [
		{
			"fieldname": "company",
			"label": __("Company"),
			"fieldtype": "Link",
			"options": "Company",
			"default": frappe.defaults.get_user_default("Company")
		},
		{
			"fieldname": "month",
			"label": __("Month"),
			"fieldtype": "Select",
			"options": "January\nFebruary\nMarch\nApril\nMay\nJune\nJuly\nAugust\nSeptember\nOctober\nNovember\nDecember",
			"default": new Date().toLocaleString('default', { month: 'long' }),
		},
		{
			"fieldname": "year",
			"label": __("Year"),
			"fieldtype": "Int",
			"default": new Date().getFullYear(),
		},
		{
			"fieldname": "bank_account",
			"label": __("Bank Account"),
			"fieldtype": "Link",
			"options": "Account",
			"filters": {
				"account_type": "Bank"
			},
			"default": "Bank Account - GPTL"
		}
	]
};
