import frappe

def execute(filters=None):
    """Main execution function for the report."""
    columns = get_columns()
    data = get_data(filters)
    return columns, data

def get_columns():
    """Defines report columns."""
    return [
        {"label": "Purchase Invoice", "fieldname": "purchase_invoice", "fieldtype": "Link", "options": "Purchase Invoice", "width": 150},
        {"label": "Invoice Date", "fieldname": "invoice_date", "fieldtype": "Date", "width": 120},
        {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 150},
        {"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 200},
        {"label": "Invoice UOM", "fieldname": "invoice_uom", "fieldtype": "Data", "width": 120},
        {"label": "Default Buying UOM", "fieldname": "default_uom", "fieldtype": "Data", "width": 150},
        {"label": "Match Status", "fieldname": "match_status", "fieldtype": "Data", "width": 120}
    ]

def get_data(filters):
    """Fetches and processes data for the report."""
    if not filters:
        filters = {}

    from_date = filters.get("from_date")
    to_date = filters.get("to_date")

    # Fetch Purchase Invoice Items with Invoice Date (Filtered by Date)
    purchase_invoice_data = fetch_purchase_invoice_data(from_date, to_date)
    if not purchase_invoice_data:
        return []

    # Fetch Item UOMs in bulk
    item_uom_map = fetch_item_uoms({item["item_code"] for item in purchase_invoice_data})

    # Process and compare UOMs
    data = []
    for item in purchase_invoice_data:
        default_uom = item_uom_map.get(item["item_code"], "")
        match_status = "Matched" if item["invoice_uom"] == default_uom else "Not Matched"

        data.append({
            "purchase_invoice": item["purchase_invoice"],
            "invoice_date": item["invoice_date"],
            "item_code": item["item_code"],
            "item_name": item["item_name"],
            "invoice_uom": item["invoice_uom"],
            "default_uom": default_uom,
            "match_status": match_status
        })

    return data

def fetch_purchase_invoice_data(from_date, to_date):
    """Fetches Purchase Invoice Items along with Invoice Date, filtered by date range."""
    conditions = "WHERE pi.docstatus = 1"
    if from_date and to_date:
        conditions += f" AND pi.posting_date BETWEEN '{from_date}' AND '{to_date}'"

    return frappe.db.sql(f"""
        SELECT 
            pii.parent AS purchase_invoice,
            pi.posting_date AS invoice_date,
            pii.item_code,
            pii.item_name,
            pii.uom AS invoice_uom
        FROM 
            `tabPurchase Invoice Item` pii
        JOIN 
            `tabPurchase Invoice` pi ON pii.parent = pi.name
        {conditions}
        ORDER BY 
            pi.posting_date DESC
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