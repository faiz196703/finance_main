import frappe

def execute(filters=None):
    if not filters:
        return [], []

    conditions = "so.docstatus = 1 AND soi.qty > soi.delivered_qty"
    conditions += f" AND so.status != 'Closed'"
    if filters.get("branch"):
        conditions += f" AND so.branch = {frappe.db.escape(filters['branch'])}"
    if filters.get("from_date"):
        conditions += f" AND so.transaction_date >= {frappe.db.escape(filters['from_date'])}"
    if filters.get("to_date"):
        conditions += f" AND so.transaction_date <= {frappe.db.escape(filters['to_date'])}"
    if filters.get("sales_order"):
        conditions += f" AND so.name = {frappe.db.escape(filters['sales_order'])}"
    if filters.get("item_code"):
        conditions += f" AND soi.item_code = {frappe.db.escape(filters['item_code'])}"

    data = frappe.db.sql(f"""
        SELECT
            so.name AS sales_order,
            so.transaction_date,
            so.customer,
            so.branch,
            soi.item_code,
            soi.qty,
            soi.delivered_qty,
            (soi.qty - soi.delivered_qty) AS pending_qty,
            soi.warehouse
        FROM
            `tabSales Order` so
        JOIN
            `tabSales Order Item` soi ON soi.parent = so.name
        WHERE
            {conditions}
    """, as_dict=True)

    columns = [
        {"label": "Sales Order", "fieldname": "sales_order", "fieldtype": "Link", "options": "Sales Order", "width": 150},
        {"label": "Date", "fieldname": "transaction_date", "fieldtype": "Date", "width": 120},
        {"label": "Branch", "fieldname": "branch", "fieldtype": "Link", "options": "Branch", "width": 60},
        {"label": "Customer", "fieldname": "customer", "fieldtype": "Link", "options": "Customer", "width": 180},
        {"label": "Item", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 180},
        {"label": "Ordered Qty", "fieldname": "qty", "fieldtype": "Float", "width": 110},
        {"label": "Delivered Qty", "fieldname": "delivered_qty", "fieldtype": "Float", "width": 110},
        {"label": "Pending Qty", "fieldname": "pending_qty", "fieldtype": "Float", "width": 110},
        {"label": "Warehouse", "fieldname": "warehouse", "fieldtype": "Link", "options": "Warehouse", "width": 150},
    ]

    return columns, data
