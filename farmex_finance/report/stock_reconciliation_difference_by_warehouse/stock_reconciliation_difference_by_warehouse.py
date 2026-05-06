import frappe

def execute(filters=None):
    if not filters:
        filters = {}

    stock_reconciliation = filters.get("stock_reconciliation")
    if not stock_reconciliation:
        frappe.throw("Please select a Stock Reconciliation voucher.")

    # Fetch voucher metadata
    voucher = frappe.get_doc("Stock Reconciliation", stock_reconciliation)
    posting_date = voucher.posting_date
    posting_time = voucher.posting_time

    columns = [
        {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 490},
        {"label": "Warehouse", "fieldname": "warehouse", "fieldtype": "Link", "options": "Warehouse", "width": 150},
        {"label": "Posting Date", "fieldname": "posting_date", "fieldtype": "Date", "width": 120},
        {"label": "Actual Balance Qty", "fieldname": "qty_before", "fieldtype": "Float", "width": 110},
        {"label": "Actual Physical Qty", "fieldname": "qty_after", "fieldtype": "Float", "width": 110},
        {"label": "Difference", "fieldname": "difference", "fieldtype": "Float", "width": 110},
        {"label": "Valuation Difference", "fieldname": "valuation_difference", "fieldtype": "Currency", "width": 110},
    ]

    data = []

    for item in voucher.items:
        # Skip if not matching the selected warehouse
        if item.warehouse != filters.get("warehouse"):
            continue

        # Check permission for warehouse
        if not frappe.has_permission("Warehouse", "read", item.warehouse):
            continue

        # Fetch quantity before this voucher
        qty_before = frappe.db.sql("""
            SELECT qty_after_transaction
            FROM `tabStock Ledger Entry`
            WHERE item_code = %s
              AND warehouse = %s
              AND posting_date <= %s
              AND (posting_date < %s OR posting_time < %s)
            ORDER BY posting_date DESC, posting_time DESC, creation DESC
            LIMIT 1
        """, (item.item_code, item.warehouse, posting_date, posting_date, posting_time))

        qty_before = qty_before[0][0] if qty_before else 0
        qty_after = item.qty or 0
        difference = qty_after - qty_before

        # Get valuation rate before
        val_before = frappe.db.sql("""
            SELECT valuation_rate
            FROM `tabStock Ledger Entry`
            WHERE item_code = %s
              AND warehouse = %s
              AND posting_date <= %s
              AND (posting_date < %s OR posting_time < %s)
            ORDER BY posting_date DESC, posting_time DESC, creation DESC
            LIMIT 1
        """, (item.item_code, item.warehouse, posting_date, posting_date, posting_time))
        
        val_rate_before = float(val_before[0][0]) if val_before else 0.0

        # Valuation after
        val_rate_after = float(item.valuation_rate or frappe.db.get_value("Item", item.item_code, "valuation_rate") or 0.0)

        # Safe float casting for quantity too
        qty_before = float(qty_before or 0.0)
        qty_after = float(item.qty or 0.0)

        valuation_before = qty_before * val_rate_before
        valuation_after = qty_after * val_rate_after
        valuation_difference = valuation_after - valuation_before

        data.append({
            "item_code": item.item_code,
            "warehouse": item.warehouse,
            "posting_date": posting_date,
            "qty_before": qty_before,
            "qty_after": qty_after,
            "difference": difference,
            "valuation_difference": valuation_difference
        })

    return columns, data
