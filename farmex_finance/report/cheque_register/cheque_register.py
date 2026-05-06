import frappe
from frappe import _

def execute(filters=None):
    """
    Generates a report for cheque books with details on available, used, reconciled, unreconciled, and cancelled cheques.
    Supports grouping by Cheque Book Name or Bank Account.
    """
    cheque_books = fetch_cheque_books(filters)
    report_data = [prepare_cheque_book_data(cheque_book) for cheque_book in cheque_books]

    if filters.get("group_by") == "bank_account":
        report_data = group_by_bank_account(report_data)
        return get_columns_bank(), report_data
    else:  # Default to grouping by Cheque Book Name
        report_data = group_by_cheque_book_name(report_data)
        return get_columns_cheque(), report_data


def get_columns_bank():
    """
    Defines the columns for the report.
    """
    return [
        {
            "label": _("Bank Account"),
            "fieldname": "bank_account",
            "fieldtype": "Link",
            "options": "Account",
            "width": 150
        },
        _("Available Cheques") + "::150",
        _("Used Cheques") + "::150",
        _("Total Cheques") + "::150",
        _("Reconciled Cheques") + "::150",
        _("Unreconciled Cheques") + "::150",
        _("Cancelled Cheques") + "::150",
    ]
def get_columns_cheque():
    """
    Defines the columns for the report.
    """
    return [
        
        {
            "label": _("Cheque Book Name"),
            "fieldname": "name",
            "fieldtype": "Link",
            "options": "Cheque Book Manager",  # Link to Cheque Book doctype
            "width": 150
        },
        {
            "label": _("Bank Account"),
            "fieldname": "bank_account",
            "fieldtype": "Link",
            "options": "Account",
            "width": 150
        },
        _("Available Cheques") + "::150",
        _("Used Cheques") + "::150",
        _("Total Cheques") + "::150",
        _("Reconciled Cheques") + "::150",
        _("Unreconciled Cheques") + "::150",
        _("Cancelled Cheques") + "::150",
    ]

def fetch_cheque_books(filters):
    """
    Fetches cheque books from the Cheque Book Manager with applied filters.
    """
    conditions = []
    values = {}

    if filters.get("bank_account"):
        conditions.append("bank_account = %(bank_account)s")
        values["bank_account"] = filters.get("bank_account")

    if filters.get('min_available_cheques'):
        conditions.append("available_cheques >= %(min_available_cheques)s")
        values["min_available_cheques"] = filters.get('min_available_cheques')

    if conditions:
        query = f"""
            SELECT
                name,
                name_of_cheque_book,
                bank_account,
                available_cheques,
                from_number,
                to_number
            FROM
                `tabCheque Book Manager`
            WHERE
                docstatus = 1 AND {" AND ".join(conditions)}
        """
    else:
        query = """
            SELECT
                name,
                name_of_cheque_book,
                bank_account,
                available_cheques,
                from_number,
                to_number
            FROM
                `tabCheque Book Manager`
            WHERE
                docstatus = 1
        """

    return frappe.db.sql(query, values, as_dict=True)

def prepare_cheque_book_data(cheque_book):
    """
    Prepares the report data for a single cheque book.
    """
    name = cheque_book.get("name")
    cheque_book_name = cheque_book.get("name_of_cheque_book")
    bank_account = cheque_book.get("bank_account")
    available_cheques = cheque_book.get("available_cheques", 0)
    from_number = cheque_book.get("from_number", 0)
    to_number = cheque_book.get("to_number", 0)

    # Calculate total and used cheques
    total_cheques = calculate_total_cheques(from_number, to_number)
    used_cheques = total_cheques - available_cheques

    # Fetch cheque status counts
    reconciled, unreconciled, cancelled = fetch_status_counts(name)

    return {
        "name": name,
        "cheque_book_name": cheque_book_name,
        "bank_account": bank_account,
        "available_cheques": available_cheques,
        "used_cheques": used_cheques,
        "total_cheques": total_cheques,
        "reconciled_cheques": reconciled,
        "unreconciled_cheques": unreconciled,
        "cancelled_cheques": cancelled,
    }

def group_by_cheque_book_name(data):
    """
    Groups the data by Cheque Book Name.
    """
    grouped_data = {}
    for entry in data:
        key = entry["cheque_book_name"]
        if key not in grouped_data:
            grouped_data[key] = entry
        else:
            grouped_data[key] = aggregate_entries(grouped_data[key], entry)
    return list(grouped_data.values())

def group_by_bank_account(data):
    """
    Groups the data by Bank Account.
    """
    grouped_data = {}
    for entry in data:
        key = entry["bank_account"]
        if key not in grouped_data:
            grouped_data[key] = entry
        else:
            grouped_data[key] = aggregate_entries(grouped_data[key], entry)
    return list(grouped_data.values())

def aggregate_entries(entry1, entry2):
    """
    Aggregates two report entries by summing their relevant numeric fields.
    """
    entry1["available_cheques"] += entry2["available_cheques"]
    entry1["used_cheques"] += entry2["used_cheques"]
    entry1["total_cheques"] += entry2["total_cheques"]
    entry1["reconciled_cheques"] += entry2["reconciled_cheques"]
    entry1["unreconciled_cheques"] += entry2["unreconciled_cheques"]
    entry1["cancelled_cheques"] += entry2["cancelled_cheques"]
    return entry1

def calculate_total_cheques(from_number, to_number):
    """
    Calculates the total number of cheques in the range.
    Handles invalid or missing values gracefully.
    """
    try:
        return max(0, int(to_number) - int(from_number) + 1)
    except (ValueError, TypeError):
        return 0

def fetch_status_counts(cheque_book_id):
    """
    Fetches the count of reconciled, unreconciled, and cancelled entries (either cheques or journal entries)
    for a specific cheque book, from both Payment and Journal Entries.
    """
    # Fetch counts for both Payment Entry and Journal Entry
    payment_counts = fetch_document_counts("Payment Entry", cheque_book_id)
    journal_counts = fetch_document_counts("Journal Entry", cheque_book_id)

    # Handle None values by defaulting them to 0
    reconciled = (payment_counts[0] or 0) + (journal_counts[0] or 0)
    unreconciled = (payment_counts[1] or 0) + (journal_counts[1] or 0)
    cancelled = (payment_counts[2] or 0) + (journal_counts[2] or 0)

    return reconciled, unreconciled, cancelled

def fetch_document_counts(doc_type, cheque_book_name):
    """
    Fetches the count of reconciled, unreconciled, and cancelled entries for a specific cheque book and document type.
    """
    # Select table and reference columns based on document type
    if doc_type == "Payment Entry":
        table = "tabPayment Entry"
        cheque_column = "cheque_book"
        reference_column = "reference_no"
        clearance_column = "clearance_date"
    elif doc_type == "Journal Entry":
        table = "tabJournal Entry"
        cheque_column = "cheque_book"
        reference_column = "cheque_no"
        clearance_column = "clearance_date"
    else:
        raise ValueError(f"Unsupported document type: {doc_type}")

    # Query to fetch the counts of reconciled, unreconciled, and cancelled entries
    query = f"""
        SELECT
            SUM(CASE WHEN {clearance_column} IS NOT NULL AND je.docstatus = 1 THEN 1 ELSE 0 END) AS reconciled,
            SUM(CASE WHEN {clearance_column} IS NULL AND je.docstatus = 1 THEN 1 ELSE 0 END) AS unreconciled,
            SUM(CASE WHEN je.docstatus = 2 THEN 1 ELSE 0 END) AS cancelled
        FROM
            `{table}` je
        WHERE
            {reference_column} IS NOT NULL
            AND {cheque_column} = %s
    """
    result = frappe.db.sql(query, cheque_book_name, as_dict=True)

    # Return counts, defaulting to 0 if no result or invalid data is found
    if result and result[0]:
        reconciled = result[0].get("reconciled", 0)
        unreconciled = result[0].get("unreconciled", 0)
        cancelled = result[0].get("cancelled", 0)
    else:
        reconciled = unreconciled = cancelled = 0

    return reconciled, unreconciled, cancelled
