import frappe
from frappe import _

def execute(filters=None):
    """
    Generates a sales report based on Sales Person, Tax Invoice data, and Department.
    """
    filters = frappe._dict(filters or {})
    data = get_sales_data(filters)

    return get_columns(), data

def get_columns():
    """Defines columns for the report, including Quantity"""
    return [
        {"label": _("Invoice Number"), "fieldname": "invoice_number", "fieldtype": "Link", "options": "Sales Invoice", "width": 250},
        {"label": _("Invoice Posting Date"), "fieldname": "posting_date", "fieldtype": "Date", "width": 250},
        {"label": _("Party Name"), "fieldname": "party_name", "fieldtype": "Data", "width": 400},
        {"label": _("Quantity"), "fieldname": "qty", "fieldtype": "Float", "width": 200},  # New Column
        {"label": _("Amount"), "fieldname": "amount", "fieldtype": "Currency", "width": 250},
        {"label": _("Sales Person Name"), "fieldname": "sales_person", "fieldtype": "Link", "options": "Sales Person", "width": 250},
        {"label": _("Department"), "fieldname": "department", "fieldtype": "Data", "width": 210},
    ]

def get_sales_data(filters):
    """Fetches Sales Invoice data along with Quantity, considering default Sales UOM"""
    conditions = {"docstatus": 1}
    
    if filters.get("from_date") and filters.get("to_date"):
        conditions["posting_date"] = ["between", [filters["from_date"], filters["to_date"]]]

    if filters.get("company"):
        conditions["company"] = filters["company"]

    if filters.get("sales_person"):
        conditions["custom_sales_person"] = filters["sales_person"]

    # Fetch Sales Invoices
    sales_invoices = frappe.get_list(
        "Sales Invoice",
        filters=conditions,
        fields=[
            "name as invoice_number",
            "posting_date",
            "customer as party_name",
            "total as amount",
            "custom_sales_person as sales_person"
        ],
        order_by="posting_date DESC"
    )

    # Fetch departments for Sales Persons in bulk
    sales_person_names = list(set(inv["sales_person"] for inv in sales_invoices if inv["sales_person"]))
    
    sales_person_departments = {}
    if sales_person_names:
        sales_person_departments = dict(frappe.get_all(
            "Sales Person",
            filters={"name": ["in", sales_person_names]},
            fields=["name", "department"],
            as_list=True
        ))

    # Assign department to invoices and fetch Quantity from Sales Invoice Items
    for invoice in sales_invoices:
        invoice["department"] = sales_person_departments.get(invoice.get("sales_person"), "")
        
        # Fetch total quantity from Sales Invoice Items (grouping by Invoice Number)
        qty = frappe.db.sql("""
            SELECT SUM(qty) FROM `tabSales Invoice Item` 
            WHERE parent = %s
        """, (invoice["invoice_number"],))[0][0] or 0

        invoice["qty"] = qty  # Assign fetched quantity

    # Apply department filter manually
    if filters.get("department"):
        sales_invoices = [inv for inv in sales_invoices if inv["department"] == filters["department"]]

    return sales_invoices
