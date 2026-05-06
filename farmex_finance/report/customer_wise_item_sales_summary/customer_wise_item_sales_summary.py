import frappe

def execute(filters=None):
    columns = [
        {"label": "Customer", "fieldname": "customer", "fieldtype": "Link", "options": "Customer", "width": 250},
        {"label": "Sales Person", "fieldname": "sales_person", "fieldtype": "Link", "options": "Sales Person", "width": 180},
        {"label": "Item", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 250},
        {"label": "Qty (Largest UOM)", "fieldname": "converted_qty", "fieldtype": "Float", "width": 150},
        {"label": "UOM", "fieldname": "converted_uom", "fieldtype": "Data", "width": 100},
        {"label": "Total Amount", "fieldname": "total_amount", "fieldtype": "Currency", "width": 150},
        {"label": "Avg Sales Rate", "fieldname": "avg_sales_rate", "fieldtype": "Currency", "width": 150},
    ]

    conditions = " AND si.docstatus = 1"
    if filters.get("from_date"):
        conditions += " AND si.posting_date >= %(from_date)s"
    if filters.get("to_date"):
        conditions += " AND si.posting_date <= %(to_date)s"
    if filters.get("customer"):
        conditions += " AND si.customer = %(customer)s"
    if filters.get("item_code"):
        conditions += " AND sii.item_code = %(item_code)s"

    raw_data = frappe.db.sql(f"""
        SELECT
            si.customer,
            c.custom_sales_person AS sales_person,
            sii.item_code,
            sii.qty,
            sii.uom,
            sii.amount
        FROM
            `tabSales Invoice` si
        INNER JOIN
            `tabSales Invoice Item` sii ON sii.parent = si.name
        LEFT JOIN
            `tabCustomer` c ON c.name = si.customer
        WHERE 1=1
            {conditions}
    """, filters, as_dict=True)

    grouped = {}
    for row in raw_data:
        item_code = row.item_code
        customer = row.customer
        sales_person = row.sales_person

        key = (customer, sales_person, item_code)

        # Get UOM conversion factors
        uom_details = frappe.get_all(
            "UOM Conversion Detail",
            filters={"parent": item_code},
            fields=["uom", "conversion_factor"]
        )

        if not uom_details:
            try:
                item = frappe.get_doc("Item", item_code)
                uom_details = [{"uom": item.stock_uom, "conversion_factor": 1.0}]
            except frappe.DoesNotExistError:
                continue

        largest = max(uom_details, key=lambda x: x["conversion_factor"])
        from_uom_factor = next((u["conversion_factor"] for u in uom_details if u["uom"] == row.uom), 1.0)

        converted_qty = (row.qty * from_uom_factor) / largest["conversion_factor"]

        if key not in grouped:
            grouped[key] = {
                "customer": customer,
                "sales_person": sales_person,
                "item_code": item_code,
                "converted_qty": 0.0,
                "converted_uom": largest["uom"],
                "total_amount": 0.0,
            }

        grouped[key]["converted_qty"] += converted_qty
        grouped[key]["total_amount"] += row.amount

    # Add avg_sales_rate to each record
    for row in grouped.values():
        row["avg_sales_rate"] = row["total_amount"] / row["converted_qty"] if row["converted_qty"] else 0.0

    return columns, list(grouped.values())
