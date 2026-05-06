import frappe


def validate_cheque_number(doc, method):
    """
    Validates and locks the cheque number during submission to ensure only one document can use it.
    """
    # Fetch the cheque number dynamically
    current_cheque_no = _get_current_cheque_number(doc)
    if not current_cheque_no:
        return  # Exit if no cheque/reference number is provided

    # Ensure the document has a linked cheque book
    if doc.cheque_book:
        cheque_book_data = _get_cheque_book_data(doc.cheque_book)
        if not cheque_book_data:
            frappe.throw(f"Cheque Book '{doc.cheque_book}' not found.")

        # Check if the cheque number is already used
        conflicting_entry = _check_cheque_usage(current_cheque_no, doc)
        if conflicting_entry:
            frappe.throw(
                title="Cheque Already Used",
                msg=(
                    f"The cheque number {current_cheque_no} is already used in: "
                    f"{conflicting_entry}. Reselect Cheque Book to Submit the document."
                )
            )


def _get_current_cheque_number(doc):
    """
    Retrieves the current cheque number from the document.
    """
    return getattr(doc, "reference_no", None) or getattr(doc, "cheque_no", None)


def _get_cheque_book_data(cheque_book_name):
    """
    Fetches the Cheque Book Manager data for the given cheque book.
    """
    return frappe.db.get_value(
        "Cheque Book Manager", 
        cheque_book_name, 
        ["last_cheque_no", "available_cheques", "from_number", "to_number"], 
        as_dict=True
    )


def _check_cheque_usage(cheque_no, doc):
    """
    Checks if the given cheque number is already used by another submitted document.
    """
    # Define the doctypes and their respective cheque number fields to check
    entry_doctypes = [
        ("Journal Entry", "cheque_no"),
        ("Payment Entry", "reference_no")
    ]
    
    # If the document is being submitted, we need to check for conflicts in submitted documents
    if doc.docstatus == 1:  # Check only when submitting (docstatus = 1)
        # Loop through the doctypes and check if the cheque number is already in use
        for entry_doctype, field in entry_doctypes:
            # Check for any submitted document using the same cheque number
            existing_entry = frappe.db.get_value(
                entry_doctype, 
                {field: cheque_no, "docstatus": 1},  # Only check submitted documents
                ["name"]
            )
            
            # If a conflicting entry is found and it's not the current document
            if existing_entry and existing_entry != doc.name:
                return f"{entry_doctype}: {existing_entry}"

    # If the document is being saved (docstatus = 0), we allow saving multiple entries with the same cheque number
    elif doc.docstatus == 0:  # Allow saving (docstatus = 0)
        return None

    return None


def _lock_cheque_number(doc,method):
    """
    Locks the cheque number in the Cheque Book Manager after submission.
    """
    if(doc.cheque_book):
        frappe.db.set_value(
            "Cheque Book Manager",
            doc.cheque_book,
            {
                "last_cheque_no": _get_current_cheque_number(doc),
                "available_cheques": frappe.db.get_value(
                    "Cheque Book Manager", doc.cheque_book, "available_cheques"
                ) - 1
            }
        )

from frappe.utils import getdate, formatdate

@frappe.whitelist()
def get_outstanding_print_html(customer, from_date, to_date):
    invoices = frappe.get_all("Sales Invoice",
        filters={
            "customer": customer,
            "docstatus": 1,
            "posting_date": ["between", [getdate(from_date), getdate(to_date)]],
            "outstanding_amount": [">", 0]
        },
        fields=["name", "posting_date", "due_date", "grand_total", "paid_amount", "outstanding_amount", "status"]
    )

    html = frappe.render_template("templates/outstanding_print_template.html", {
        "customer": customer,
        "from_date": formatdate(from_date),
        "to_date": formatdate(to_date),
        "invoices": invoices,
        "company": frappe.defaults.get_global_default("company"),
        "frappe": frappe
    })

    return html
