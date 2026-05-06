# farmex_finance/overrides/sales_register_override.py

import frappe
from frappe.query_builder.custom import ConstantColumn
from erpnext.accounts.report.sales_register.sales_register import (
	get_conditions,
	apply_common_conditions,
)

def custom_get_invoices(filters, additional_query_columns):
	si = frappe.qb.DocType("Sales Invoice")
	query = (
		frappe.qb.from_(si)
		.select(
			ConstantColumn("Sales Invoice").as_("doctype"),
			si.name,
			si.posting_date,
			si.debit_to,
			si.project,
			si.customer,
			si.customer_name,
			si.owner,
			si.remarks,
			si.territory,
			si.tax_id,
			si.customer_group,
			si.base_net_total,
			si.base_grand_total,
			si.base_rounded_total,
			si.outstanding_amount,
			si.is_internal_customer,
			si.represents_company,
			si.company,
		)
		.where(si.docstatus == 1)
	)

	if additional_query_columns:
		for col in additional_query_columns:
			query = query.select(col)

	if filters.get("customer"):
		query = query.where(si.customer == filters.customer)

	if filters.get("customer_group"):
		query = query.where(si.customer_group == filters.customer_group)

	# Your custom condition
	query = query.where(si.custom_is_expense_invoice == 0)

	query = get_conditions(filters, query, "Sales Invoice")
	query = apply_common_conditions(
		filters, query, doctype="Sales Invoice", child_doctype="Sales Invoice Item"
	)

	from frappe.desk.reportview import build_match_conditions

	query, params = query.walk()
	match_conditions = build_match_conditions("Sales Invoice")

	if match_conditions:
		query += " and " + match_conditions

	query += " order by posting_date desc, name desc"
	frappe.log_error("Query",query)
	return frappe.db.sql(query, params, as_dict=True)
