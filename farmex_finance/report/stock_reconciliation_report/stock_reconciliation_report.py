import frappe

def execute(filters=None):
    columns = get_columns()
    data = get_data(filters)
    return columns, data

def get_columns():
    return [
        {"label": "Stock Reconciliation", "fieldname": "voucher_no", "fieldtype": "Link", "options": "Stock Reconciliation", "width": 200},
        {"label": "Date", "fieldname": "posting_date", "fieldtype": "Date", "width": 120},
        {"label": "Company", "fieldname": "company", "fieldtype": "Link", "options": "Company", "width": 150},
        {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 150},
        {"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 200},
        {"label": "Warehouse", "fieldname": "warehouse", "fieldtype": "Link", "options": "Warehouse", "width": 150},
        {"label": "Old Qty ", "fieldname": "current_qty", "fieldtype": "Float", "width": 150},
        {"label": "New Qty", "fieldname": "new_qty", "fieldtype": "Float", "width": 150},
        {"label": "Quantity Difference", "fieldname": "quantity_difference", "fieldtype": "Float", "width": 150},
        {"label": "Valuation Difference", "fieldname": "valuation_difference", "fieldtype": "Currency", "width": 150},
    ]

def get_data(filters):
    conditions = {}

    if filters.get("from_date") and filters.get("to_date"):
        conditions["posting_date"] = ["between", [filters["from_date"], filters["to_date"]]]

    if filters.get("warehouse"):
        conditions["warehouse"] = filters["warehouse"]

    if filters.get("item_code"):
        conditions["item_code"] = filters["item_code"]

    if filters.get("company"):
        conditions["company"] = filters["company"]  # Applying company filter

    stock_reconciliations = frappe.get_list(
        "Stock Reconciliation",
        filters=conditions,
        fields=["name", "posting_date", "company"],
        order_by="posting_date DESC"
    )

    data = []

    for sr in stock_reconciliations:
        stock_items = frappe.get_all(
            "Stock Reconciliation Item",
            filters={"parent": sr["name"]},
            fields=["parent", "item_code", "item_name", "warehouse", "current_qty", "qty", "valuation_rate", "current_valuation_rate"]
        )

        for item in stock_items:
            data.append({
                "voucher_no": sr["name"],
                "posting_date": sr["posting_date"],
                "company": sr["company"],  # Adding company field
                "item_code": item.get("item_code"),
                "item_name": item.get("item_name", "N/A"),
                "warehouse": item.get("warehouse", "N/A"),
                "current_qty": item.get("current_qty", 0),
                "new_qty": item.get("qty", 0),
                "quantity_difference": item.get("qty", 0) - item.get("current_qty", 0),
                "valuation_difference": item.get("valuation_rate", 0) - item.get("current_valuation_rate", 0),
            })

    return data
