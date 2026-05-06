import frappe

def execute(filters=None):
    if not filters:
        return [], []

    voucher_type = filters.get("voucher_type")
    from_date = filters.get("from_date")
    to_date = filters.get("to_date")

    is_sales = "Sales" in voucher_type
    party_type = "Customer" if is_sales else "Supplier"
    doc_type = "Sales Invoice" if is_sales else "Purchase Invoice"
    is_return = 1 if "Credit Note" in voucher_type or "Return" in voucher_type else 0

    columns = [
        {"label": "Voucher No", "fieldname": "voucher_no", "fieldtype": "Link", "options": doc_type, "width": 200},
        {"label": "Posting Date", "fieldname": "posting_date", "fieldtype": "Date", "width": 120},
        {"label": "Party", "fieldname": "party", "fieldtype": "Link", "options": party_type, "width": 300},
        {"label": "Tax ID", "fieldname": "tax_id", "fieldtype": "Data", "width": 200},
        {"label": "Net Amount", "fieldname": "net_amount", "fieldtype": "Currency", "width": 120},
        {"label": "Applicable VAT", "fieldname": "vat_amount", "fieldtype": "Currency", "width": 120},
        {"label": "Grand Total", "fieldname": "grand_total", "fieldtype": "Currency", "width": 120},
    ]

    filters_dict = {
        "docstatus": 1,
        "is_return": is_return,
        "posting_date": ["between", [from_date, to_date]]
    }

    if voucher_type == "Purchase Invoice":
        filters_dict["reverse_charge"] = 0
    elif voucher_type == "Purchase Invoice Import":
        filters_dict["reverse_charge"] = 1

    party_field = "customer" if is_sales else "supplier"

    invoices = frappe.get_all(
        doc_type,
        filters=filters_dict,
        fields=["name", "posting_date", party_field, "base_net_total", "base_total_taxes_and_charges", "base_grand_total"]
    )

    data = []
    for inv in invoices:
        party = inv.get(party_field)
        tax_id = frappe.db.get_value(party_type, party, "tax_id") if party else ""

        data.append({
            "voucher_no": inv.name,
            "posting_date": inv.posting_date,
            "party": party,
            "tax_id": tax_id,
            "net_amount": inv.base_net_total,
            "vat_amount": inv.base_total_taxes_and_charges,
            "grand_total": inv.base_grand_total,
        })

    # Sort by posting_date ascending
    data.sort(key=lambda x: x["posting_date"])

    return columns, data
