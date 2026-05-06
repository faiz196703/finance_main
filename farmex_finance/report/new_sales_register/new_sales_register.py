import frappe
from frappe.utils import flt
from erpnext.stock.utils import get_incoming_rate

def execute(filters=None):
	if not filters:
		filters = {}

	columns = [
		{"label": "Vch No", "fieldname": "voucher_no", "fieldtype": "Link", "options": "Sales Invoice", "width": 150},
		{"label": "Date", "fieldname": "posting_date", "fieldtype": "Date", "width": 100},
		{"label": "Party Name", "fieldname": "customer", "fieldtype": "Link", "options": "Customer", "width": 200},
		{"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 200},
		{"label": "Item Group", "fieldname": "item_group", "fieldtype": "Link", "options": "Item Group", "width": 150},
		{"label": "Brand", "fieldname": "brand", "fieldtype": "Link", "options": "Brand", "width": 120},
		{"label": "Supplier Name", "fieldname": "supplier_name", "fieldtype": "Link", "options": "Supplier", "width": 180},
		{"label": "UOM", "fieldname": "uom", "fieldtype": "Data", "width": 80},
		{"label": "Quantity", "fieldname": "qty", "fieldtype": "Float", "width": 100},
		{"label": "Rate", "fieldname": "rate", "fieldtype": "Currency", "width": 100},
		{"label": "Cost Per Unit", "fieldname": "valuation_rate", "fieldtype": "Currency", "width": 100},
		{"label": "Amount", "fieldname": "amount", "fieldtype": "Currency", "width": 100},
		{"label": "Total Cost", "fieldname": "total_cost", "fieldtype": "Currency", "width": 100},
		{"label": "Profit", "fieldname": "profit", "fieldtype": "Currency", "width": 100},
		{"label": "Profit %", "fieldname": "profit_percent", "fieldtype": "Percent", "width": 100},
		{"label": "Salesman", "fieldname": "salesman_name", "fieldtype": "Data", "width": 120},
		{"label": "Department", "fieldname": "department", "fieldtype": "Data", "width": 120},
		{"label": "Territory", "fieldname": "territory", "fieldtype": "Data", "width": 120},
		{"label": "Area", "fieldname": "area", "fieldtype": "Data", "width": 120},
	]

	data = []

	# Normalize MultiSelect filters (convert comma-separated strings to lists)
	for key in ["voucher_no", "customer", "supplier", "item", "item_group", "sales_person", "department", "territory"]:
		if filters.get(key) and isinstance(filters[key], str):
			filters[key] = [x.strip() for x in filters[key].split(",") if x.strip()]

	invoice_filters = {
		"docstatus": 1,
		"custom_is_expense_invoice": 0,
		"posting_date": ["between", [filters.get("from_date"), filters.get("to_date")]],
	}

	if filters.get("voucher_no"):
		invoice_filters["name"] = ["in", filters["voucher_no"]]

	if filters.get("customer"):
		invoice_filters["customer"] = ["in", filters["customer"]]

	if filters.get("territory"):
		invoice_filters["territory"] = ["in", filters["territory"]]

	if filters.get("sales_person"):
		invoice_filters["custom_sales_person"] = ["in", filters["sales_person"]]

	sales_invoices = frappe.get_all("Sales Invoice", filters=invoice_filters, fields=["name", "posting_date", "customer", "territory","custom_sales_person"])

	customer_salesman_map = frappe._dict()
	customer_docs = frappe.get_all("Customer", fields=["name", "custom_sales_person"])
	for cust in customer_docs:
		customer_salesman_map[cust.name] = cust.custom_sales_person

	salesman_department_map = frappe._dict()
	sp_docs = frappe.get_all("Sales Person", fields=["name", "department"])
	for sp in sp_docs:
		salesman_department_map[sp.name] = sp.department

	item_detail_map = frappe._dict()
	item_defaults = frappe.get_all("Item", fields=["name", "item_group", "brand"])
	for item in item_defaults:
		item_detail_map[item.name] = (item.item_group, item.brand)

	for inv in sales_invoices:
		invoice_doc = frappe.get_doc("Sales Invoice", inv.name)
		salesman = inv.custom_sales_person
		department = salesman_department_map.get(salesman, "")
		territory = invoice_doc.territory or ""
		area = ""

		for item in invoice_doc.items:
			if not item.item_code:
				continue

			# Apply item-level filters
			if filters.get("item") and item.item_code not in filters["item"]:
				continue
			if filters.get("item_group") and item_detail_map.get(item.item_code, [""])[0] not in filters["item_group"]:
				continue

			item_group, brand = item_detail_map.get(item.item_code, ("", ""))

			try:
				valuation_rate = get_incoming_rate({
					"item_code": item.item_code,
					"warehouse": item.warehouse,
					"posting_date": invoice_doc.posting_date,
					"posting_time": invoice_doc.posting_time,
					"qty": item.qty,
					"voucher_type": "Sales Invoice",
					"voucher_no": invoice_doc.name,
					"voucher_detail_no": item.name,
				}) or 0
			except Exception:
				valuation_rate = 0

			cost_per_unit = valuation_rate * (item.conversion_factor or 1)
			total_cost = cost_per_unit * item.qty
			amount = item.amount
			profit = flt(amount - total_cost)
			profit_percent = (profit / amount * 100) if amount else 0

			# Skip if supplier filter exists and doesn't match (requires separate logic if you store supplier in Item Default)
			if filters.get("supplier"):
				# Optional: fetch supplier via Item Default
				continue  # Or implement logic to include supplier_name

			data.append({
				"voucher_no": invoice_doc.name,
				"posting_date": invoice_doc.posting_date,
				"customer": invoice_doc.customer,
				"item_name": item.item_name,
				"item_group": item_group,
				"brand": brand,
				"supplier_name": "",  # Optionally fill from Item Default
				"uom": item.uom,
				"qty": item.qty,
				"rate": item.rate,
				"valuation_rate": cost_per_unit,
				"amount": amount,
				"total_cost": total_cost,
				"profit": profit,
				"profit_percent": profit_percent,
				"salesman_name": salesman,
				"department": department,
				"territory": territory,
				"area": area,
			})

	return columns, data
