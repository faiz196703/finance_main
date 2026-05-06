import frappe
import math
from collections import defaultdict

def execute(filters=None):
    columns = get_columns()
    data = get_data(filters)
    return columns, data

def get_columns():
    return [
        {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Data", "width": 400},
        {"label": "Average Sales", "fieldname": "avg_sales", "fieldtype": "Data", "width": 160},
        {"label": "Reserved Qty", "fieldname": "reserved_qty", "fieldtype": "Data", "width": 160},
        {"label": "Actual Qty", "fieldname": "actual_qty", "fieldtype": "Data", "width": 160},
        {"label": "Avg Buying Price", "fieldname": "avg_buying_price", "fieldtype": "Currency", "width": 150},
        {"label": "Avg Selling Price", "fieldname": "avg_selling_price", "fieldtype": "Currency", "width": 150},
    ]

def get_data(filters):
    from_date = filters.get("from_date") if filters else None
    to_date = filters.get("to_date") if filters else None
    item_code_filter = filters.get("item_code") if filters else None
    company_filter = filters.get("company") if filters else None

    item_filters = {}
    if item_code_filter:
        item_filters["name"] = item_code_filter

    items = frappe.get_all("Item", fields=["name", "stock_uom"], filters=item_filters)

    avg_sales_map, reserved_qty_map, stock_data, avg_buying_price_map, avg_selling_price_map = calculate_stock_data(
        items, from_date, to_date, item_code_filter, company_filter
    )

    consolidated_data = defaultdict(lambda: {
        "avg_sales": 0.0, "reserved_qty": 0.0, "actual_qty": 0.0,
        "avg_buying_price": 0.0, "avg_selling_price": 0.0
    })
    
    for stock in stock_data or []:
        item_code = stock["item_code"]
        consolidated_data[item_code]["avg_sales"] = avg_sales_map.get(item_code, 0.0)
        consolidated_data[item_code]["reserved_qty"] += stock.get("reserved_qty", 0.0)
        consolidated_data[item_code]["actual_qty"] += stock.get("actual_qty", 0.0)
        consolidated_data[item_code]["avg_buying_price"] = avg_buying_price_map.get(item_code, 0.0)
        consolidated_data[item_code]["avg_selling_price"] = avg_selling_price_map.get(item_code, 0.0)

    data = []
    for item_code, values in consolidated_data.items():
        data.append({
            "item_code": item_code,
            "avg_sales": format_uom(item_code, values["avg_sales"]) or "0.00",
            "reserved_qty": format_uom(item_code, values["reserved_qty"]) or "0.00",
            "actual_qty": format_uom(item_code, values["actual_qty"]) or "0.00",
            "avg_buying_price": f"{values['avg_buying_price']:.2f}",
            "avg_selling_price": f"{values['avg_selling_price']:.2f}",
        })
    
    return data

def calculate_stock_data(items, from_date, to_date, item_code_filter, company_filter):
    avg_sales_map = {}
    reserved_qty_map = {}
    avg_buying_price_map = {}
    avg_selling_price_map = {}
    stock_data = []

    invoice_filters = {"docstatus": 1}
    if from_date and to_date:
        invoice_filters["posting_date"] = ["between", [from_date, to_date]]
    if company_filter:
        invoice_filters["company"] = company_filter

    invoice_parents = frappe.get_all("Sales Invoice", filters=invoice_filters, pluck="name")

    invoice_item_filters = {"parent": ["in", invoice_parents]}
    if item_code_filter:
        invoice_item_filters["item_code"] = item_code_filter

    invoice_items = frappe.get_all(
        "Sales Invoice Item", filters=invoice_item_filters, 
        fields=["item_code", "qty", "rate", "conversion_factor", "parent"]
    )

    invoice_types = {inv["name"]: inv["is_return"] for inv in frappe.get_all(
        "Sales Invoice", filters=invoice_filters, fields=["name", "is_return"]
    )}

    total_sales_map = {}
    invoice_count_map = {}
    total_selling_price_map = {}
    total_sales_qty_map = {}

    for row in invoice_items:
        item = row["item_code"]
        invoice_id = row["parent"]
        conversion_factor = row["conversion_factor"] or 1
        qty = row["qty"]
        rate = row["rate"] or 0  # Selling Price

        converted_qty = qty * conversion_factor
        if invoice_types.get(invoice_id, 0):  # Handle returns
            converted_qty = -abs(converted_qty)

        total_sales_map[item] = total_sales_map.get(item, 0) + converted_qty
        invoice_count_map[item] = invoice_count_map.get(item, 0) + 1
        total_sales_qty_map[item] = total_sales_qty_map.get(item, 0) + qty
        total_selling_price_map[item] = total_selling_price_map.get(item, 0) + (qty * rate)

    # **Calculate Average Sales Per Invoice**
    for item in total_sales_map:
        invoice_count = invoice_count_map.get(item, 1)  # Avoid division by zero
        avg_sales_map[item] = total_sales_map[item] / invoice_count

    # **Calculate Weighted Average Selling Price**
    for item in total_selling_price_map:
        avg_selling_price_map[item] = (
            total_selling_price_map[item] / total_sales_qty_map[item] 
            if total_sales_qty_map[item] else 0
        )

    # **Fetch Average Buying Price (Weighted Average)**
    purchase_item_filters = {"docstatus": 1}
    if item_code_filter:
        purchase_item_filters["item_code"] = item_code_filter

    purchase_items = frappe.get_all(
        "Purchase Invoice Item", filters=purchase_item_filters, 
        fields=["item_code", "rate", "qty"]
    )

    total_buying_price_map = {}
    total_buying_qty_map = {}

    for row in purchase_items:
        item = row["item_code"]
        rate = row["rate"] or 0
        qty = row["qty"] or 0

        total_buying_price_map[item] = total_buying_price_map.get(item, 0) + (qty * rate)
        total_buying_qty_map[item] = total_buying_qty_map.get(item, 0) + qty

    # **Calculate Weighted Average Buying Price**
    for item in total_buying_price_map:
        avg_buying_price_map[item] = (
            total_buying_price_map[item] / total_buying_qty_map[item] 
            if total_buying_qty_map[item] else 0
        )

    # **Fetch Reserved Qty**
    so_filters = {"docstatus": 1, "status": ["in", ["To Deliver and Bill", "To Deliver"]]}
    if company_filter:
        so_filters["company"] = company_filter

    so_list = frappe.get_all("Sales Order", filters=so_filters, pluck="name")

    so_items = []
    if so_list:
        so_item_filters = {"parent": ["in", so_list]}
        if item_code_filter:
            so_item_filters["item_code"] = item_code_filter
        
        so_items = frappe.get_all("Sales Order Item", filters=so_item_filters, fields=["item_code", "qty"])

    for row in so_items:
        item_code = row["item_code"]
        reserved_qty_map[item_code] = reserved_qty_map.get(item_code, 0) + row["qty"]

    # **Fetch Actual Stock**
    bin_filters = {}
    if item_code_filter:
        bin_filters["item_code"] = item_code_filter

    bin_data = frappe.get_all("Bin", filters=bin_filters, fields=["item_code", "actual_qty"])

    for bin in bin_data:
        item_code = bin["item_code"]
        stock_data.append({
            "item_code": item_code,
            "reserved_qty": reserved_qty_map.get(item_code, 0),
            "actual_qty": bin.get("actual_qty", 0)
        })

    return avg_sales_map, reserved_qty_map, stock_data, avg_buying_price_map, avg_selling_price_map

def format_uom(item_code, quantity):
    conversion_data = frappe.get_all(
        "UOM Conversion Detail",
        filters={"parent": item_code},
        fields=["uom", "conversion_factor"],
        order_by="conversion_factor DESC"
    )

    if not conversion_data:
        return f"{math.ceil(quantity):.0f}"  # Round up if no UOM exists

    total_qty_parts = []
    remaining_qty = quantity

    for i, entry in enumerate(conversion_data[:-1]):  # Exclude last UOM
        if entry.conversion_factor and entry.conversion_factor > 0:
            units = math.floor(remaining_qty / entry.conversion_factor)
            remaining_qty -= units * entry.conversion_factor
            if units > 0:
                total_qty_parts.append(f"{units} {entry.uom}")

    last_uom = conversion_data[-1]  # Smallest unit
    last_unit_value = remaining_qty / last_uom["conversion_factor"]

    if last_unit_value > 0:
        rounded_last_value = math.ceil(last_unit_value)
        total_qty_parts.append(f"{rounded_last_value} {last_uom['uom']}")

    return ", ".join(total_qty_parts) if total_qty_parts else "0"
