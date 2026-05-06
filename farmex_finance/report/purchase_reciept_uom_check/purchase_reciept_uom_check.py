import frappe

def execute(filters=None):
    """Main execution function for report."""
    columns = get_columns()
    data = get_data(filters)
    return columns, data

def get_columns():
    """Defines report columns."""
    return [
        {"label": "Purchase Receipt", "fieldname": "purchase_receipt", "fieldtype": "Link", "options": "Purchase Receipt", "width": 150},
        {"label": "Receipt Date", "fieldname": "receipt_date", "fieldtype": "Date", "width": 120},
        {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 150},
        {"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 200},
        {"label": "Receipt UOM", "fieldname": "purchase_uom", "fieldtype": "Data", "width": 120},
        {"label": "Default Buying UOM", "fieldname": "default_uom", "fieldtype": "Data", "width": 150},
        {"label": "Match Status", "fieldname": "match_status", "fieldtype": "Data", "width": 120}
    ]

def get_data(filters):
    """Fetches and processes data for the report."""
    
    if not filters:
        filters = {}

    from_date = filters.get("from_date")
    to_date = filters.get("to_date")

    # Fetch Purchase Receipt Items with Receipt Date (Filtered by Date)
    purchase_receipt_data = fetch_purchase_receipt_data(from_date, to_date)
    if not purchase_receipt_data:
        return []

    # Fetch Item UOMs in bulk
    item_uom_map = fetch_item_uoms({item["item_code"] for item in purchase_receipt_data})

    # Process and compare UOMs
    data = []
    for item in purchase_receipt_data:
        default_uom = item_uom_map.get(item["item_code"], "")
        match_status = "Matched" if item["purchase_uom"] == default_uom else "Not Matched"

        data.append({
            "purchase_receipt": item["purchase_receipt"],
            "receipt_date": item["receipt_date"],
            "item_code": item["item_code"],
            "item_name": item["item_name"],
            "purchase_uom": item["purchase_uom"],
            "default_uom": default_uom,
            "match_status": match_status
        })

    return data

def fetch_purchase_receipt_data(from_date, to_date):
    """Fetches Purchase Receipt Items along with Receipt Date, filtered by date range."""
    
    conditions = "WHERE pr.docstatus = 1"
    if from_date and to_date:
        conditions += f" AND pr.posting_date BETWEEN '{from_date}' AND '{to_date}'"

    return frappe.db.sql(f"""
        SELECT 
            pri.parent AS purchase_receipt,
            pr.posting_date AS receipt_date,
            pri.item_code,
            pri.item_name,
            pri.uom AS purchase_uom
        FROM 
            `tabPurchase Receipt Item` pri
        JOIN 
            `tabPurchase Receipt` pr ON pri.parent = pr.name
        {conditions}
        ORDER BY 
            pr.posting_date DESC
    """, as_dict=True)

def fetch_item_uoms(item_codes):
    """Fetches default UOMs for items in bulk."""
    if not item_codes:
        return {}

    item_uoms = frappe.get_all(
        "Item",
        filters={"name": ["in", list(item_codes)]},
        fields=["name", "purchase_uom"]
    )
    
    return {item["name"]: item.get("purchase_uom", "") for item in item_uoms}
