import frappe

def execute(filters=None):
    columns = get_columns()
    data = get_data(filters)
    return columns, data

def get_columns():
    return [
        {"label": "Posting Date", "fieldname": "posting_date", "fieldtype": "Date", "width": 150},
        {"label": "Payment Entry No", "fieldname": "payment_entry", "fieldtype": "Link", "options": "Payment Entry", "width": 200},
        {"label": "Payment Mode", "fieldname": "payment_mode", "fieldtype": "Data", "width": 150},
        {"label": "Party Type", "fieldname": "party_type", "fieldtype": "Data", "width": 140},
        {"label": "Party Name", "fieldname": "party_name", "fieldtype": "Data", "width": 400},
        {"label": "Check Date", "fieldname": "cheque_date", "fieldtype": "Date", "width": 150},
        {"label": "Debit", "fieldname": "debit", "fieldtype": "Currency", "width": 150},
        {"label": "Credit", "fieldname": "credit", "fieldtype": "Currency", "width": 150},
        {"label": "Balance", "fieldname": "balance", "fieldtype": "Currency", "width": 150}
    ]

def get_data(filters):
    conditions = [
        ["docstatus", "=", 1]
    ]

    if filters.get("from_posting_date") and filters.get("to_posting_date"):
        conditions.append(["posting_date", "between", [filters.get("from_posting_date"), filters.get("to_posting_date")]])

    if filters.get("from_cheque_date") and filters.get("to_cheque_date"):
        conditions.append(["reference_date", "between", [filters.get("from_cheque_date"), filters.get("to_cheque_date")]])

    if filters.get("company"):
        conditions.append(["company", "=", filters.get("company")])

    if filters.get("party"):
        conditions.append(["party", "=", filters.get("party")])

    if filters.get("mode_of_payment"):
        conditions.append(["mode_of_payment", "=", filters.get("mode_of_payment")])
    else:
        conditions.append(["mode_of_payment", "in", ["Received PDC", "Paid PDC","Cheque"]])

    payment_entries = frappe.get_list(
        "Payment Entry",
        filters=conditions,
        fields=[
            "posting_date",
            "name as payment_entry",
            "mode_of_payment as payment_mode",
            "party_type",
            "party as party_name",
            "reference_date as cheque_date",
            "payment_type",
            "paid_amount"
        ],
        order_by="posting_date ASC"
    )

    # Calculate running balance
    balance = 0
    for row in payment_entries:
        row["debit"] = row["paid_amount"] if row["payment_type"] == "Receive" else 0
        row["credit"] = row["paid_amount"] if row["payment_type"] == "Pay" else 0
        balance += row["debit"] - row["credit"]
        row["balance"] = balance

    return payment_entries
