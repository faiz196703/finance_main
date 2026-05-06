import frappe

def execute(filters=None):
    if not filters:
        filters = {}

    # Define Report Columns
    columns = [
        {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Data", "width": 150},
        {"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 200},
        {"label": "Purchase Receipt", "fieldname": "purchase_receipt", "fieldtype": "Link", "options": "Purchase Receipt", "width": 150},
        {"label": "Supplier", "fieldname": "supplier", "fieldtype": "Link", "options": "Supplier", "width": 200},
        {"label": "Qty", "fieldname": "qty", "fieldtype": "Float", "width": 100},
        {"label": "Rate", "fieldname": "rate", "fieldtype": "Currency", "width": 120},
        {"label": "Amount", "fieldname": "amount", "fieldtype": "Currency", "width": 150},
        {"label": "Landed Cost Voucher", "fieldname": "landed_cost_voucher", "fieldtype": "Link", "options": "Landed Cost Voucher", "width": 180},
        {"label": "Landed Cost Amount", "fieldname": "landed_cost_amount", "fieldtype": "Currency", "width": 150},
        {"label": "Company", "fieldname": "company", "fieldtype": "Link", "options": "Company", "width": 180},
    ]

    # Apply Filters
    conditions = {"docstatus": 1}

    if filters.get("from_date") and filters.get("to_date"):
        conditions["posting_date"] = ["between", [filters["from_date"], filters["to_date"]]]

    if filters.get("company"):
        conditions["company"] = filters["company"]

    # Fetch Purchase Receipts matching filters
    purchase_receipt_filters = conditions.copy()

    if filters.get("supplier"):
        purchase_receipt_filters["supplier"] = filters["supplier"]

    purchase_receipt_names = frappe.get_all(
        "Purchase Receipt",
        filters=purchase_receipt_filters,
        pluck="name"
    )

    if not purchase_receipt_names:
        return columns, []  # No matching receipts, return empty result

    # Fetch Purchase Receipt Items
    purchase_receipt_item_filters = {
        "docstatus": 1,
        "parent": ["in", purchase_receipt_names]
    }

    if filters.get("item_code"):
        purchase_receipt_item_filters["item_code"] = filters["item_code"]

    purchase_receipt_items = frappe.get_all(
        "Purchase Receipt Item",
        fields=["item_code", "item_name", "parent as purchase_receipt", "qty", "rate", "amount"],
        filters=purchase_receipt_item_filters,
        ignore_permissions=True
    )

    if not purchase_receipt_items:
        return columns, []  # No matching items, return empty result

    # Get related Purchase Receipts & Suppliers
    purchase_receipts = {
        pr.name: {"supplier": pr.supplier, "company": pr.company} 
        for pr in frappe.get_all(
            "Purchase Receipt",
            fields=["name", "supplier", "company"],
            filters={"name": ["in", purchase_receipt_names]}
        )
    }

    # Get Landed Cost Items linked to items
    landed_cost_items = frappe.get_all(
        "Landed Cost Item",
        fields=["parent as landed_cost_voucher", "item_code"],
    )

    # Get Landed Cost Voucher details
    landed_cost_vouchers = {
        lc.name: lc.total_taxes_and_charges
        for lc in frappe.get_all("Landed Cost Voucher", fields=["name", "total_taxes_and_charges"])
    }

    # Prepare Data
    data = []
    for item in purchase_receipt_items:
        landed_cost_voucher = next(
            (lci["landed_cost_voucher"] for lci in landed_cost_items if lci["item_code"] == item["item_code"]),
            None,
        )
        landed_cost_amount = landed_cost_vouchers.get(landed_cost_voucher, 0)

        purchase_receipt_data = purchase_receipts.get(item["purchase_receipt"], {})
        data.append({
            "item_code": item["item_code"],
            "item_name": item["item_name"],
            "purchase_receipt": item["purchase_receipt"],
            "supplier": purchase_receipt_data.get("supplier"),
            "qty": item["qty"],
            "rate": item["rate"],
            "amount": item["amount"],
            "landed_cost_voucher": landed_cost_voucher,
            "landed_cost_amount": landed_cost_amount,
            "company": purchase_receipt_data.get("company"),
        })

    return columns, data
