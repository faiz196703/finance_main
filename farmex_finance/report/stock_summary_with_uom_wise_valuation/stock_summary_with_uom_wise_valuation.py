import frappe
import math
import json

def execute(filters=None):
    filters = filters or {}

    # Get filters
    warehouse_filter = filters.get("warehouse")
    item_codes = filters.get("item_codes") or []
    if isinstance(item_codes, str):
        item_codes = json.loads(item_codes)
    selected_uoms = filters.get("uoms") or []
    if isinstance(selected_uoms, str):
        selected_uoms = json.loads(selected_uoms)

    # Define report columns
    columns = [
        {"label": "Item", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 600},
        {"label": "Qty (Formatted)", "fieldname": "formatted_qty", "fieldtype": "Data", "width": 200},
        {"label": "Valuation Rate / Highest UOM", "fieldname": "valuation_rate_uom", "fieldtype": "Currency", "width": 200},
        {"label": "Highest UOM", "fieldname": "highest_uom", "fieldtype": "Data", "width": 200},
    ]

    item_filters = {"disabled": 0}
    if item_codes:
        item_filters["name"] = ["in", item_codes]

    items = frappe.get_all("Item", fields=["name", "item_name", "stock_uom"], filters=item_filters)

    data = []

    for item in items:
        # Aggregate quantity and valuation data across all bins
        bin_filters = {"item_code": item.name}
        if warehouse_filter:
            bin_filters["warehouse"] = warehouse_filter

        bins = frappe.get_all("Bin", filters=bin_filters, fields=["actual_qty", "valuation_rate"])
        if not bins:
            continue

        total_qty = sum([b.actual_qty or 0 for b in bins])
        avg_valuation_rate = (
            sum([(b.actual_qty or 0) * (b.valuation_rate or 0) for b in bins]) / total_qty
            if total_qty else 0
        )

        # Get all UOM conversions ordered by highest conversion
        conversions = frappe.get_all(
            "UOM Conversion Detail",
            filters={"parent": item.name},
            fields=["uom", "conversion_factor"],
            order_by="conversion_factor desc"
        )

        if not conversions:
            conversions = [{"uom": item.stock_uom, "conversion_factor": 1.0}]

        # Highest UOM
        highest_uom = conversions[0]["uom"]
        highest_cf = conversions[0]["conversion_factor"]

        # ✅ Filter: only include items where highest_uom is in selected_uoms
        if selected_uoms and highest_uom not in selected_uoms:
            continue

        # Breakdown quantity
        remaining = total_qty
        breakdown = []
        for conv in conversions:
            uom = conv["uom"]
            cf = conv["conversion_factor"]
            if cf <= 0:
                continue
            units = math.floor(remaining / cf)
            remaining -= units * cf
            if units:
                breakdown.append(f"{units} {uom}")

        if remaining > 0:
            breakdown.append(f"{remaining:.2f} {item.stock_uom}")

        formatted_qty = ", ".join(breakdown)
        valuation_rate_uom = avg_valuation_rate * highest_cf

        data.append({
            "item_code": item.name,
            "formatted_qty": formatted_qty,
            "valuation_rate_uom": valuation_rate_uom,
            "highest_uom": highest_uom
        })

    return columns, data
