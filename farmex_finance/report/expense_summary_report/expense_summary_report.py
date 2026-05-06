import frappe
from frappe.utils import getdate
from collections import defaultdict
import calendar

def execute(filters=None):
    if not filters:
        return [], []

    from_date = getdate(filters.get("from_date"))
    to_date = getdate(filters.get("to_date"))
    selected_account = filters.get("account")

    exclude_accounts = ["Cost of Goods Sold - GPTL"]

    # Build list of months between from_date and to_date
    months = []
    current = from_date.replace(day=1)
    while current <= to_date:
        months.append(current.strftime("%Y-%m"))
        month = current.month + 1 if current.month < 12 else 1
        year = current.year if current.month < 12 else current.year + 1
        current = current.replace(year=year, month=month, day=1)

    # Prepare columns
    columns = [{"label": "Account", "fieldname": "account", "fieldtype": "Data", "width": 250}]
    for m in months:
        columns.append({
            "label": calendar.month_abbr[int(m[-2:])] + " " + m[:4],
            "fieldname": m,
            "fieldtype": "Currency",
            "width": 120
        })

    # Build filters for Account
    account_filters = {
        "root_type": "Expense",
        "is_group": 0,
        "name": ["not in", exclude_accounts]
    }

    if selected_account:
        account_filters["name"] = selected_account

    expense_accounts = frappe.get_all("Account", filters=account_filters, fields=["name"])
    account_names = [acc.name for acc in expense_accounts]

    if not account_names:
        return columns, []

    # Get GL Entries
    gl_entries = frappe.db.sql("""
        SELECT account, posting_date, debit
        FROM `tabGL Entry`
        WHERE docstatus = 1
        AND posting_date BETWEEN %s AND %s
        AND debit > 0
        AND account IN %s
    """, (from_date, to_date, tuple(account_names)), as_dict=True)

    # Aggregate by account and month
    summary = defaultdict(lambda: defaultdict(float))
    for entry in gl_entries:
        month_key = entry.posting_date.strftime("%Y-%m")
        summary[entry.account][month_key] += entry.debit

    # Build data rows
    data = []
    for acc in account_names:
        row = {"account": acc}
        for m in months:
            row[m] = round(summary[acc][m], 2) if summary[acc][m] else 0
        data.append(row)

    return columns, data
