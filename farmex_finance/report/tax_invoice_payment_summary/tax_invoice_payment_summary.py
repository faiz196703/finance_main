import frappe

def execute(filters=None):
    columns = [
        {"label": "Sales Invoice", "fieldname": "sales_invoice", "fieldtype": "Link", "options": "Sales Invoice", "width": 140},
        {"label": "Customer", "fieldname": "customer", "fieldtype": "Link", "options": "Customer", "width": 300},
        {"label": "Sales Person", "fieldname": "sales_person", "fieldtype": "Link", "options": "Sales Person", "width": 120},
        {"label": "Invoice Date", "fieldname": "invoice_date", "fieldtype": "Date", "width": 120},
        {"label": "Invoice Total", "fieldname": "invoice_total", "fieldtype": "Currency", "width": 120},
        {"label": "Payment Entry", "fieldname": "payment_entry", "fieldtype": "Link", "options": "Payment Entry", "width": 140},
        {"label": "Payment Date", "fieldname": "payment_date", "fieldtype": "Date", "width": 120},
        {"label": "Paid Amount", "fieldname": "paid_amount", "fieldtype": "Currency", "width": 100},
    ]

    conditions = ""
    if filters.get("invoice_from_date"):
        conditions += " AND si.posting_date >= %(invoice_from_date)s"
    if filters.get("invoice_to_date"):
        conditions += " AND si.posting_date <= %(invoice_to_date)s"
    if filters.get("payment_from_date"):
        conditions += " AND pe.posting_date >= %(payment_from_date)s"
    if filters.get("payment_to_date"):
        conditions += " AND pe.posting_date <= %(payment_to_date)s"
    if filters.get("customer"):
        conditions += " AND si.customer = %(customer)s"
    if filters.get("sales_invoice"):
        conditions += " AND si.name = %(sales_invoice)s"
    if filters.get("sales_person"):
        conditions += " AND si.custom_sales_person = %(sales_person)s"

    data = frappe.db.sql(f"""
        SELECT
            si.name AS sales_invoice,
            si.customer,
            si.custom_sales_person AS sales_person,
            si.posting_date AS invoice_date,
            si.grand_total AS invoice_total,
            pe.name AS payment_entry,
            pe.posting_date AS payment_date,
            ped.allocated_amount AS paid_amount
        FROM
            `tabSales Invoice` si
        INNER JOIN
            `tabPayment Entry Reference` ped ON ped.reference_name = si.name
        INNER JOIN
            `tabPayment Entry` pe ON ped.parent = pe.name
        WHERE
            si.docstatus = 1 AND pe.docstatus = 1
            AND ped.reference_doctype = 'Sales Invoice'
            {conditions}
    """, filters, as_dict=True)

    return columns, data
