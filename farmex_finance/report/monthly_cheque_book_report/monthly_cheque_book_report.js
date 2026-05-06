// Copyright (c) 2024, Pooja Vadher and contributors
// For license information, please see license.txt

frappe.query_reports["Monthly Cheque Book Report"] = {
	"filters": [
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
		}
	]
};