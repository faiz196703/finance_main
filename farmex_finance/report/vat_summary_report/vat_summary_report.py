import frappe

def execute(filters=None):
    if not filters:
        filters = {}

    from_date = filters.get("from_date")
    to_date = filters.get("to_date")

    def get_summary(label, doctype, is_return=0, reverse_charge=None):
        conditions = {
            "docstatus": 1,
            "is_return": is_return,
            "posting_date": ["between", [from_date, to_date]],
        }
        if reverse_charge is not None:
            conditions["reverse_charge"] = reverse_charge

        invoices = frappe.get_all(
            doctype,
            filters=conditions,
            fields=["base_net_total", "base_total_taxes_and_charges"]
        )

        net_total = sum(inv.base_net_total for inv in invoices)
        vat_total = sum(inv.base_total_taxes_and_charges for inv in invoices)

        return {
            "label": label,
            "invoice_count": len(invoices),
            "taxable_amount": net_total,
            "vat_amount": vat_total,
        }

    rows = []

    # Sales Section (Domestic Sales & Returns)
    sales_total = get_summary("Domestic Sales @5%", "Sales Invoice", is_return=0)
    sales_return_total = get_summary("Sales Returns (Credit Notes)", "Sales Invoice", is_return=1)
    
    rows.append(sales_total)
    rows.append(sales_return_total)
    
    # Total for Sales Section (Bold Entire Row)
    rows.append({
        "label": "<b>Total Sales</b>",  # Bold the total label
        "invoice_count": sales_total["invoice_count"] + sales_return_total["invoice_count"],
        "taxable_amount": sales_total["taxable_amount"] + sales_return_total["taxable_amount"],
        "vat_amount": sales_total["vat_amount"] + sales_return_total["vat_amount"]
    })

    # Purchase Section (Local Purchases & Returns)
    purchase_total = get_summary("Local Purchases @5%", "Purchase Invoice", is_return=0, reverse_charge="N")
    purchase_return_total = get_summary("Purchase Returns", "Purchase Invoice", is_return=1)
    
    rows.append(purchase_total)
    rows.append(purchase_return_total)
    
    # Total for Purchase Section (Bold Entire Row)
    rows.append({
        "label": "<b>Total Purchases</b>",  # Bold the total label
        "invoice_count": purchase_total["invoice_count"] + purchase_return_total["invoice_count"],
        "taxable_amount": purchase_total["taxable_amount"] + purchase_return_total["taxable_amount"],
        "vat_amount": purchase_total["vat_amount"] + purchase_return_total["vat_amount"]
    })

    # Purchase Imports (Reverse Charge)
    purchase_import_total = get_summary("Imports (Reverse Charge)", "Purchase Invoice", is_return=0, reverse_charge="Y")
    rows.append(purchase_import_total)

    # Final Totals (Correct Calculation for Output and Input VAT)
    total_output_vat = sales_total["vat_amount"] + sales_return_total["vat_amount"]  # Sales Output VAT (Sales - Returns)
    total_input_vat = purchase_total["vat_amount"] + purchase_return_total["vat_amount"] # Purchases + Returns

    net_payable = total_output_vat - total_input_vat

    rows.append({})
    rows.append({
        "label": "<b>Total Output VAT</b>",  # Bold the total label
        "vat_amount": total_output_vat
    })
    rows.append({
        "label": "<b>Total Input VAT</b>",  # Bold the total label
        "vat_amount": total_input_vat
    })
    rows.append({
        "label": "<b>Net VAT Payable</b>",  # Bold the total label
        "vat_amount": net_payable
    })

    columns = [
        {"label": "Section", "fieldname": "label", "fieldtype": "Data", "width": 250},
        {"label": "Invoice Count", "fieldname": "invoice_count", "fieldtype": "Int", "width": 120},
        {"label": "Taxable Amount", "fieldname": "taxable_amount", "fieldtype": "Currency", "width": 150},
        {"label": "VAT Amount", "fieldname": "vat_amount", "fieldtype": "Currency", "width": 150},
    ]

    return columns, rows
