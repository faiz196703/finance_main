import frappe
from frappe import _

def execute(filters=None):
    """
    Generates a report for outstanding amounts by Sales Person and Party, with Department filtering.
    """
    filters = frappe._dict(filters or {})
    data = get_outstanding_data(filters)

    return get_columns(filters), data

def get_columns(filters):
    """Defines columns for the report, modifying based on grouping selection"""
    columns = [
        {"label": _("Invoice Number"), "fieldname": "invoice_number", "fieldtype": "Link", "options": "Sales Invoice", "width": 250},
        {"label": _("Invoice Posting Date"), "fieldname": "posting_date", "fieldtype": "Date", "width": 250},
        {"label": _("Party Name"), "fieldname": "party_name", "fieldtype": "Data", "width": 400},
        {"label": _("Outstanding Amount"), "fieldname": "outstanding_amount", "fieldtype": "Currency", "width": 250},
        {"label": _("Sales Person Name"), "fieldname": "sales_person", "fieldtype": "Link", "options": "Sales Person", "width": 250},
        {"label": _("Department"), "fieldname": "department", "fieldtype": "Data", "width": 210},
    ]

    if filters.get("group_by_party"):
        columns = [
            {"label": _("Party Name"), "fieldname": "party_name", "fieldtype": "Data", "width": 400},
            {"label": _("Total Outstanding Amount"), "fieldname": "outstanding_amount", "fieldtype": "Currency", "width": 250},
        ]

    return columns

def get_outstanding_data(filters):
    """Fetches outstanding invoice data efficiently with Sales Person and Department filters"""
    
    conditions = {"docstatus": 1, "outstanding_amount": (">", 0)}

    if filters.get("from_date") and filters.get("to_date"):
        conditions["posting_date"] = ("between", [filters["from_date"], filters["to_date"]])

    if filters.get("company"):
        conditions["company"] = filters["company"]

    department_sales_persons = []

    if filters.get("sales_person") and filters.get("department"):
        sales_person_department = frappe.db.get_value("Sales Person", filters["sales_person"], "department")
        if sales_person_department != filters["department"]:
            return []  # No results if mismatch

        conditions["custom_sales_person"] = filters["sales_person"]  

    elif filters.get("sales_person"):
        conditions["custom_sales_person"] = filters["sales_person"]  

    elif filters.get("department"):
        department_sales_persons = frappe.get_all(
            "Sales Person",
            filters={"department": filters["department"]},
            pluck="name"
        )
        if not department_sales_persons:
            return []  # No sales persons in this department

        conditions["custom_sales_person"] = ["in", department_sales_persons]

    outstanding_invoices = frappe.db.get_list(
        "Sales Invoice",
        filters=conditions,
        fields=[
            "name as invoice_number",
            "posting_date",
            "customer as party_name",
            "outstanding_amount",
            "custom_sales_person as sales_person"
        ],
        order_by="posting_date DESC"
    )

    sales_person_names = list(set(invoice["sales_person"] for invoice in outstanding_invoices if invoice["sales_person"]))
    
    sales_person_departments = (
        dict(frappe.get_all(
            "Sales Person",
            filters={"name": ("in", sales_person_names)},
            fields=["name", "department"],
            as_list=True
        )) if sales_person_names else {}
    )

    for invoice in outstanding_invoices:
        invoice["department"] = sales_person_departments.get(invoice.get("sales_person"), "")

    # **Group by Party if filter is enabled**
    if filters.get("group_by_party"):
        grouped_data = {}
        for invoice in outstanding_invoices:
            party = invoice["party_name"]
            if party not in grouped_data:
                grouped_data[party] = {
                    "party_name": party,
                    "outstanding_amount": 0
                }
            grouped_data[party]["outstanding_amount"] += invoice["outstanding_amount"]

        return list(grouped_data.values())

    return outstanding_invoices
