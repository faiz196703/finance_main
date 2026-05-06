import frappe

def execute(filters=None):
    columns = [
        {"label": "Item", "fieldname": "item", "fieldtype": "Link", "options": "Item", "width": 600},
        {"label": "Purchase Avg Price", "fieldname": "purchase_avg_price", "fieldtype": "Currency", "width": 200},
        {"label": "Landed Cost Avg Price", "fieldname": "landed_cost_avg_price", "fieldtype": "Currency", "width": 200},
        {"label": "Total Cost", "fieldname": "total_cost", "fieldtype": "Currency", "width": 200}  # New Column
    ]
    data = get_data(filters)
    return columns, data

def get_data(filters):
    purchase_receipts = frappe.get_all(
        "Purchase Receipt",
        filters={
            "posting_date": ["between", [filters.get("from_date"), filters.get("to_date")]],  # Correct field
            "company": filters.get("company"),
            "docstatus": 1
        },
        pluck="name"
    )

    purchase_items = frappe.get_all(
        "Purchase Receipt Item",
        filters={"parent": ["in", purchase_receipts]},
        fields=["item_code", "amount", "qty"]
    )

    purchase_avg = {}
    for item in purchase_items:
        item_code = item["item_code"]
        amount = item["amount"] or 0
        qty = item["qty"] or 0

        if item_code not in purchase_avg:
            purchase_avg[item_code] = {"total_amount": 0, "total_qty": 0}

        purchase_avg[item_code]["total_amount"] += amount
        purchase_avg[item_code]["total_qty"] += qty

    landed_cost_vouchers = frappe.get_all(
        "Landed Cost Voucher",
        filters={
            "posting_date": ["between", [filters.get("from_date"), filters.get("to_date")]],  # Correct field
            "company": filters.get("company"),
            "docstatus": 1
        },
        pluck="name"
    )
    lcv_items = frappe.get_all(
        "Landed Cost Item",
        filters={"parent": ["in", landed_cost_vouchers]},
        fields=["item_code", "applicable_charges"]
    )

    landed_cost_avg = {}
    for item in lcv_items:
        item_code = item["item_code"]
        amount = item["applicable_charges"] or 0

        if item_code not in landed_cost_avg:
            landed_cost_avg[item_code] = {"total_landed_cost": 0}

        landed_cost_avg[item_code]["total_landed_cost"] += amount

    items = set(purchase_avg.keys()) | set(landed_cost_avg.keys())
    data = []
    total_purchase = 0
    total_landed = 0

    for item in items:
        purchase_data = purchase_avg.get(item, {"total_amount": 0, "total_qty": 0})
        landed_cost_data = landed_cost_avg.get(item, {"total_landed_cost": 0})
        total_qty = purchase_data["total_qty"] or 1  
        
        purchase_avg_price = purchase_data["total_amount"] / total_qty if total_qty else 0
        landed_cost_avg_price = landed_cost_data["total_landed_cost"] / total_qty if total_qty else 0
        total_cost = purchase_avg_price + landed_cost_avg_price
        
        total_purchase += purchase_avg_price
        total_landed += landed_cost_avg_price
        
        data.append({
            "item": item,
            "purchase_avg_price": purchase_avg_price,
            "landed_cost_avg_price": landed_cost_avg_price,
            "total_cost": total_cost
        })
    
    # Add Summary Row
    data.append({
        "item": "Total",
        "purchase_avg_price": total_purchase,
        "landed_cost_avg_price": total_landed,
        "total_cost": total_purchase + total_landed
    })
    
    return data
