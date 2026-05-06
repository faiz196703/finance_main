import frappe

def execute(filters=None):
    columns = [
        {"label": "Invoice", "fieldname": "parent", "fieldtype": "Link", "options": "Sales Invoice", "width": 140},
        {"label": "Posting Date", "fieldname": "posting_date", "fieldtype": "Date", "width": 100},
        {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 130},
        {"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 200},
        {"label": "Qty", "fieldname": "qty", "fieldtype": "Float", "width": 80},
        {"label": "Stock UOM Rate", "fieldname": "stock_uom_rate", "fieldtype": "Currency", "width": 120},
        {"label": "Valuation Rate", "fieldname": "valuation_rate", "fieldtype": "Currency", "width": 120},
        {"label": "Total Loss", "fieldname": "total_loss", "fieldtype": "Currency", "width": 120},
        {"label": "Warehouse", "fieldname": "warehouse", "fieldtype": "Link", "options": "Warehouse", "width": 140},
    ]

    data = frappe.db.sql("""
        SELECT
            sii.parent,
            si.posting_date,
            sii.item_code,
            sii.item_name,
            sii.qty,
            sii.stock_uom_rate,
            bin.valuation_rate,
            (bin.valuation_rate - sii.stock_uom_rate) * sii.qty AS total_loss,
            sii.warehouse
        FROM
            `tabSales Invoice Item` sii
        INNER JOIN
            `tabSales Invoice` si ON sii.parent = si.name
        LEFT JOIN
            `tabBin` bin ON bin.item_code = sii.item_code AND bin.warehouse = sii.warehouse
        WHERE
            si.docstatus = 1
            AND sii.stock_uom_rate > 0
            AND bin.valuation_rate IS NOT NULL
            AND sii.stock_uom_rate < bin.valuation_rate
    """, as_dict=True)

    return columns, data
