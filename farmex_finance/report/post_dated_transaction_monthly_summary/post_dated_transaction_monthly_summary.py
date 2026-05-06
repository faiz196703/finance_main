import frappe
from frappe import _
from datetime import datetime
from frappe.utils import get_first_day, get_last_day

def execute(filters):
    """
    Generates a month-wise report for all cheque books and journal entries combined.
    This will include the count and amount of received and issued cheques and journal entries.
    """
    data = []
    print(filters)
    
    # Get the start and end dates based on month and year filters
    month = filters.get("month")
    year = filters.get("year", datetime.now().year)  # Default to the current year if not provided
    
    # Convert month name to number
    month_number = datetime.strptime(month, "%B").month  # "January" -> 1

    # Get the first and last day of the selected month
    start_date = get_first_day(f"{year}-{month_number:02d}-01")
    end_date = get_last_day(f"{year}-{month_number:02d}-01")
    
    # Fetch data using the filtered date range and selected bank account
    bank_account = filters.get("bank_account")
    
    received_data = _get_received_cheques({"start_date": start_date, "end_date": end_date, "bank_account": bank_account,"company": filters.get("company")}) + _get_received_journal_entries({"start_date": start_date, "end_date": end_date, "bank_account": bank_account})
    issued_data = _get_issued_cheques({"start_date": start_date, "end_date": end_date, "bank_account": bank_account,"company": filters.get("company"),"company": filters.get("company")}) + _get_issued_journal_entries({"start_date": start_date, "end_date": end_date, "bank_account": bank_account,"company": filters.get("company")})
    
    # Combine received and issued data by month
    combined_data = {}

    def add_to_combined_data(month_name, amount, count, category):
        if month_name not in combined_data:
            combined_data[month_name] = {
                "month": month_name,
                "received_amount": 0,
                "received_count": 0,
                "issued_amount": 0,
                "issued_count": 0
            }
        if category == 'received':
            combined_data[month_name]["received_amount"] += amount
            combined_data[month_name]["received_count"] += count
        elif category == 'issued':
            combined_data[month_name]["issued_amount"] += amount
            combined_data[month_name]["issued_count"] += count

    # Add received and issued data to the combined_data dictionary
    for month in received_data:
        month_name = get_month_name(month['month'], month['year'])
        add_to_combined_data(month_name, month['amount'], month['count'], 'received')

    for month in issued_data:
        month_name = get_month_name(month['month'], month['year'])
        add_to_combined_data(month_name, month['amount'], month['count'], 'issued')

    # Convert the combined_data dictionary to a list
    data = list(combined_data.values())
    
    return columns(filters), data


def columns(filters):
    """
    Defines the columns for the report.
    """
    return [
        _("Month") + "::150",
        _("Received Amount") + "::150",
        _("Received Count") + "::150",
        _("Issued Amount") + "::150",
        _("Issued Count") + "::150",
    ]

def _get_received_journal_entries(filters):
    """
    Retrieves the received amounts from Journal Entries (credit > 0).
    """
    query = """
        SELECT
            MONTH(gl.posting_date) AS month,
            YEAR(gl.posting_date) AS year,
            SUM(gl.credit) AS amount,
            COUNT(gl.name) AS count
        FROM
            `tabGL Entry` gl
        JOIN
            `tabJournal Entry` je ON gl.voucher_no = je.name
        WHERE
            gl.docstatus = 1  -- Only consider submitted entries
            AND gl.voucher_type = 'Journal Entry'
            AND gl.voucher_subtype = 'Bank Entry'
            AND gl.credit > 0
            AND gl.posting_date BETWEEN %s AND %s
            AND gl.is_cancelled = 0
            AND je.mode_of_payment = 'Cheque'  -- Ensure mode of payment is Cheque
            AND gl.account = %s  -- Filter by Bank Account
            AND je.company = %s  -- Filter by Company
        GROUP BY
            MONTH(gl.posting_date), YEAR(gl.posting_date);
    """
    start_date = filters.get("start_date") or "2020-01-01"
    end_date = filters.get("end_date") or "2024-12-31"
    bank_account = filters.get("bank_account")
    company = filters.get("company")  # Get company filter

    return frappe.db.sql(query, (start_date, end_date, bank_account, company), as_dict=True)


def _get_issued_journal_entries(filters):
    """
    Retrieves the issued amounts from Journal Entries (debit > 0).
    """
    query = """
        SELECT
            MONTH(gl.posting_date) AS month,
            YEAR(gl.posting_date) AS year,
            SUM(gl.debit) AS amount,
            COUNT(gl.name) AS count
        FROM
            `tabGL Entry` gl
        WHERE
            gl.docstatus = 1  -- Only consider submitted entries
            AND gl.voucher_type = 'Journal Entry'
            AND gl.debit > 0
            AND gl.account = %s  -- Filter by Bank Account
            AND gl.posting_date BETWEEN %s AND %s
            AND gl.is_cancelled = 0
            AND gl.company = %s  -- Filter by Company
        GROUP BY
            MONTH(gl.posting_date), YEAR(gl.posting_date)
    """
    start_date = filters.get("start_date") or "2020-01-01"
    end_date = filters.get("end_date") or "2024-12-31"
    bank_account = filters.get("bank_account")
    company = filters.get("company")  # Get company filter
    
    return frappe.db.sql(query, (bank_account, start_date, end_date, company), as_dict=True)


def get_month_name(month_number, year):
    """
    Converts month number to month name in the format "Month Year" (e.g., "December 2024").
    """
    month_name = datetime(year, month_number, 1).strftime("%B")  # Get the full month name
    return f"{month_name}"


def _get_received_cheques(filters):
    """
    Retrieves the received cheques (Payment Entries) for all cheque books combined.
    """
    query = """
        SELECT
            MONTH(pe.posting_date) AS month,
            YEAR(pe.posting_date) AS year,
            SUM(pe.paid_amount) AS amount,
            COUNT(pe.name) AS count
        FROM
            `tabPayment Entry` pe
        WHERE
            pe.docstatus = 1  -- Only consider submitted entries
            AND pe.payment_type = 'Receive'
            AND pe.reference_no IS NOT NULL
            AND pe.posting_date BETWEEN %(start_date)s AND %(end_date)s
            AND pe.company = %(company)s
            AND pe.paid_to = %(bank_account)s  -- Filter by Bank Account
        GROUP BY
            MONTH(pe.posting_date), YEAR(pe.posting_date)
    """
    return frappe.db.sql(
        query,
        {	
            "start_date": filters.get("start_date"),
            "end_date": filters.get("end_date"),
            "company": filters.get("company"),
            "bank_account": filters.get("bank_account"),
        },
        as_dict=True,
    )


def _get_issued_cheques(filters):
    """
    Retrieves the issued cheques (Payment Entries) for all cheque books combined.
    """
    query = """
        SELECT
            MONTH(pe.posting_date) AS month,
            YEAR(pe.posting_date) AS year,
            SUM(pe.paid_amount) AS amount,
            COUNT(pe.name) AS count
        FROM
            `tabPayment Entry` pe
        WHERE
            pe.docstatus = 1  -- Only consider submitted entries
            AND pe.payment_type = 'Pay'
            AND pe.reference_no IS NOT NULL
            AND pe.posting_date BETWEEN %(start_date)s AND %(end_date)s
            AND pe.mode_of_payment = 'cheque'
            AND pe.company = %(company)s
            AND pe.paid_from = %(bank_account)s  -- Filter by Bank Account
        GROUP BY
            MONTH(pe.posting_date), YEAR(pe.posting_date)
    """
    return frappe.db.sql(
        query,
        {
            "start_date": filters.get("start_date"),
            "end_date": filters.get("end_date"),
            "company": filters.get("company"),
            "bank_account": filters.get("bank_account"),
        },
        as_dict=True,
    )
