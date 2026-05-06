import frappe
from frappe.utils import getdate, formatdate

def execute(filters=None):
    columns = get_columns()
    data = []

    if not filters.get("customer") or not filters.get("from_date") or not filters.get("to_date"):
        return columns, data

    invoices = frappe.get_all("Sales Invoice",
        filters={
            "customer": filters.customer,
            "docstatus": 1,
            "posting_date": ["between", [getdate(filters.from_date), getdate(filters.to_date)]]
        },
        fields=[
            "name", "posting_date", "due_date", "grand_total", "paid_amount",
            "outstanding_amount", "status", "is_return"
        ]
    )

    for inv in invoices:
        if inv.is_return:
            remark = "Credit Note"
        elif inv.outstanding_amount < 0:
            remark = "Overpaid / CN Applied"
        elif inv.outstanding_amount == 0:
            remark = "Paid"
        else:
            remark = "Unpaid / Partial"

        data.append([
            inv.name,
            inv.posting_date,
            inv.due_date,
            inv.grand_total,
            inv.grand_total - inv.outstanding_amount,
            inv.outstanding_amount,
            remark
        ])

    return columns, data

def get_columns():
    return [
        {"label": "Invoice", "fieldname": "invoice", "fieldtype": "Link", "options": "Sales Invoice", "width": 150},
        {"label": "Posting Date", "fieldname": "posting_date", "fieldtype": "Date", "width": 100},
        {"label": "Due Date", "fieldname": "due_date", "fieldtype": "Date", "width": 100},
        {"label": "Grand Total", "fieldname": "grand_total", "fieldtype": "Currency", "width": 120},
        {"label": "Paid Amount", "fieldname": "paid_amount", "fieldtype": "Currency", "width": 120},
        {"label": "Outstanding", "fieldname": "outstanding_amount", "fieldtype": "Currency", "width": 120},
        {"label": "Status", "fieldname": "status", "fieldtype": "Data", "width": 140},
    ]
