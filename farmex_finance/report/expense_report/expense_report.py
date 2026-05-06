import frappe

def execute(filters=None):
    if not filters:
        return [], []

    from_date = filters.get("from_date")
    to_date = filters.get("to_date")
    voucher_type = filters.get("voucher_type")

    columns = [
        {"label": "Date", "fieldname": "posting_date", "fieldtype": "Date", "width": 120},
        {"label": "Voucher Type", "fieldname": "voucher_type", "fieldtype": "Data", "width": 120},
        {"label": "Voucher No", "fieldname": "voucher_no", "fieldtype": "Dynamic Link", "options": "voucher_type", "width": 200},
        {"label": "Party", "fieldname": "party", "fieldtype": "Data", "width": 270},
        {"label": "Account", "fieldname": "account", "fieldtype": "Data", "width": 200},
        {"label": "Amount", "fieldname": "amount", "fieldtype": "Currency", "width": 120},
        {"label": "Department", "fieldname": "department", "fieldtype": "Link", "options": "Department", "width": 150},
        {"label": "Remarks", "fieldname": "remarks", "fieldtype": "Data", "width": 170},
    ]

    data = []

    def fetch_sales_invoices():
        conditions = "si.docstatus = 1 AND si.custom_is_expense_invoice = 1"
        if from_date and to_date:
            conditions += f" AND si.posting_date BETWEEN {frappe.db.escape(from_date)} AND {frappe.db.escape(to_date)}"

        return frappe.db.sql(f"""
            SELECT
                'Sales Invoice' AS voucher_type,
                si.name AS voucher_no,
                si.posting_date,
                si.customer AS party,
                sii.income_account AS account,
                ABS(si.base_net_total) AS amount,
                si.department,
                si.remarks
            FROM `tabSales Invoice` si
            JOIN `tabSales Invoice Item` sii ON sii.parent = si.name
            WHERE {conditions}
        """, as_dict=True)

    def fetch_purchase_invoices():
        conditions = "pi.docstatus = 1 AND pi.custom_is_expense_invoice = 1"
        if from_date and to_date:
            conditions += f" AND pi.posting_date BETWEEN {frappe.db.escape(from_date)} AND {frappe.db.escape(to_date)}"

        return frappe.db.sql(f"""
            SELECT
                'Purchase Invoice' AS voucher_type,
                pi.name AS voucher_no,
                pi.posting_date,
                pi.supplier AS party,
                pii.expense_account AS account,
                pi.base_net_total AS amount,
                pi.department,
                pi.remarks
            FROM `tabPurchase Invoice` pi
            JOIN `tabPurchase Invoice Item` pii ON pii.parent = pi.name
            WHERE {conditions}
        """, as_dict=True)

    def fetch_journal_entries():
        conditions = "je.docstatus = 1 AND je.custom_is_expense_invoice = 1"
        if from_date and to_date:
            conditions += f" AND je.posting_date BETWEEN {frappe.db.escape(from_date)} AND {frappe.db.escape(to_date)}"

        return frappe.db.sql(f"""
            SELECT
                'Journal Entry' AS voucher_type,
                je.name AS voucher_no,
                je.posting_date,
                '' AS party,
                (
                    SELECT jea.account
                    FROM `tabJournal Entry Account` jea
                    WHERE jea.parent = je.name AND jea.debit > 0 AND jea.account NOT LIKE 'VAT%' 
                    ORDER BY jea.debit DESC LIMIT 1
                ) AS account,
                (
                    SELECT SUM(jea.debit)
                    FROM `tabJournal Entry Account` jea
                    WHERE jea.parent = je.name AND jea.debit > 0 AND jea.account NOT LIKE 'VAT%'
                ) AS amount,
                je.user_remark AS remarks
            FROM `tabJournal Entry` je
            WHERE {conditions}
        """, as_dict=True)

    if not voucher_type or voucher_type == "Tax Invoice":
        data.extend(fetch_sales_invoices())

    if not voucher_type or voucher_type == "Purchase Invoice":
        data.extend(fetch_purchase_invoices())

    if not voucher_type or voucher_type == "Journal Entry":
        data.extend(fetch_journal_entries())

    data.sort(key=lambda x: x["posting_date"])

    return columns, data
