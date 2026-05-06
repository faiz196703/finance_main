import frappe

def execute(filters=None):
    if not filters:
        return [], []

    from_date = filters.get("from_date")
    to_date = filters.get("to_date")
    voucher_type = filters.get("voucher_type")

    columns = [
        {"label": "Voucher No", "fieldname": "voucher_no", "fieldtype": "Link", "options": voucher_type, "width": 200},
        {"label": "Party", "fieldname": "party", "fieldtype": "Link", "options": "Supplier", "width": 200},
        {"label": "Item", "fieldname": "item", "fieldtype": "Link", "options": "Item", "width": 230},
        {"label": "UOM", "fieldname": "uom", "fieldtype": "Data", "width": 100},
        {"label": "Item Base Price", "fieldname": "item_base_price", "fieldtype": "Currency", "width": 150},
        {"label": "Additional Cost", "fieldname": "additional_cost", "fieldtype": "Currency", "width": 150},
        {"label": "Charge Cost", "fieldname": "charge_cost", "fieldtype": "Currency", "width": 150},
        {"label": "Effective Cost", "fieldname": "effective_cost", "fieldtype": "Currency", "width": 150},
    ]

    if voucher_type == "Purchase Invoice":
        doc_type = "Purchase Invoice"
    elif voucher_type == "Purchase Receipt":
        doc_type = "Purchase Receipt"
    else:
        return columns, []

    vouchers = frappe.get_all(doc_type, filters={
        "docstatus": 1,
        "posting_date": ["between", [from_date, to_date]],
    }, fields=["name", "supplier"])

    data = []

    for voucher in vouchers:
        doc = frappe.get_doc(doc_type, voucher.name)

        # Separate add and deduct tax values
        add_charge_total = 0
        deduct_charge_total = 0
        for tax in doc.get("taxes", []):
            if tax.category in ("Valuation", "Valuation and Total"):
                amount = tax.base_tax_amount or 0
                if tax.add_deduct_tax == "Add":
                    add_charge_total += amount
                elif tax.add_deduct_tax == "Deduct":
                    deduct_charge_total += amount

        # Calculate total base amount for proportional distribution
        total_base_amount = sum([(item.base_amount or 0) for item in doc.items if item.base_amount])

        for item in doc.items:
            qty = item.qty or 1
            base_rate = item.base_rate or 0
            base_amount = item.base_amount or (base_rate * qty)
            landed_cost_amount = item.landed_cost_voucher_amount or 0

            # Landed Cost per unit
            landed_cost_per_unit = landed_cost_amount / qty if qty else 0

            # Proportional charge based on amount
            add_charge = (add_charge_total * base_amount / total_base_amount) if total_base_amount else 0
            deduct_charge = (deduct_charge_total * base_amount / total_base_amount) if total_base_amount else 0
            net_charge = add_charge - deduct_charge

            charge_per_unit = net_charge / qty if qty else 0
            effective_cost = base_rate + landed_cost_per_unit + charge_per_unit

            data.append({
                "voucher_no": doc.name,
                "party": doc.supplier,
                "item": item.item_code,
                "uom": item.uom,
                "item_base_price": base_rate,
                "additional_cost": landed_cost_per_unit,
                "charge_cost": charge_per_unit,
                "effective_cost": effective_cost,
            })

    return columns, data
