import frappe

def execute(filters=None):
    filters = filters or {}
    company = filters.get("company")
    customer_filter = filters.get("customer")
    sales_person_filter = filters.get("sales_person")
    payment_status_filter = filters.get("payment_status")

    columns = [
        {"label": "Customer", "fieldname": "customer", "fieldtype": "Data", "width": 370},
        {"label": "Invoice No", "fieldname": "invoice_no", "fieldtype": "Link", "options": "Sales Invoice", "width": 170},
        {"label": "Sales Person", "fieldname": "sales_person", "fieldtype": "Data", "width": 200},
        {"label": "Invoice Amount", "fieldname": "invoice_amount", "fieldtype": "Currency", "width": 140},
        {"label": "Outstanding Amount", "fieldname": "outstanding_amount", "fieldtype": "Currency", "width": 140},
        {"label": "Payment Collection Amount", "fieldname": "payment_collection_amount", "fieldtype": "Currency", "width": 140},
        {"label": "Due Date", "fieldname": "due_date", "fieldtype": "Date", "width": 140},
        {"label": "Paid Date", "fieldname": "paid_date", "fieldtype": "Date", "width": 140},
        {"label": "Status", "fieldname": "status", "fieldtype": "Data", "width": 150},
    ]

    invoice_filters = {"docstatus": 1}
    if company:
        invoice_filters["company"] = company
    if customer_filter:
        invoice_filters["customer"] = customer_filter
    if sales_person_filter:
        invoice_filters["custom_sales_person"] = sales_person_filter

    invoices = frappe.get_list("Sales Invoice", filters=invoice_filters, fields=["name", "customer", "due_date", "custom_sales_person", "grand_total"])

    data = []
    for invoice in invoices:
        payment_entries = frappe.get_all(
            "Payment Entry Reference",
            filters={"reference_name": invoice.name, "reference_doctype": "Sales Invoice"},
            fields=["parent", "allocated_amount"],
        )

        paid_date = None
        total_payment_collected = 0
        if payment_entries:
            payment_entry_names = [pe["parent"] for pe in payment_entries]
            payment_details = frappe.get_all(
                "Payment Entry", 
                filters={"name": ["in", payment_entry_names]}, 
                fields=["posting_date"],
                order_by="posting_date ASC"
            )
            if payment_details:
                paid_date = payment_details[0]["posting_date"]
            total_payment_collected = sum(pe["allocated_amount"] for pe in payment_entries)

        outstanding_amount = invoice.grand_total - total_payment_collected

        # Determine payment status
        if total_payment_collected == 0:
            status = "Unpaid"
        elif total_payment_collected > 0 and total_payment_collected < invoice.grand_total:
            status = "Partially Paid"
        else:
            status = "Paid Before Due Date" if paid_date and paid_date <= invoice.due_date else "Paid After Due Date"

        if payment_status_filter and status != payment_status_filter:
            continue

        data.append({
            "customer": invoice.customer,
            "invoice_no": invoice.name,
            "sales_person": invoice.get("custom_sales_person"),
            "invoice_amount": invoice.grand_total,
            "outstanding_amount": outstanding_amount,
            "payment_collection_amount": total_payment_collected,
            "due_date": invoice.due_date,
            "paid_date": paid_date,
            "status": status,
        })

    return columns, data