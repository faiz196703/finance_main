# Copyright (c) 2025, Pooja Vadher and contributors
# For license information, please see license.txt

import frappe
from erpnext.accounts.report.gross_profit import gross_profit as gross_profit_execute


def get_uom_conversions(item_code):
    """
    Fetch UOM conversion factors for the given item.
    Returns a dictionary of UOMs and their conversion factors.
    """
    uom_conversions = frappe.get_all(
        "UOM Conversion Detail",
        filters={"parent": item_code},
        fields=["uom", "conversion_factor"]
    )
    return {uom["uom"]: round(uom["conversion_factor"], 2) for uom in uom_conversions}  # Round conversion factor


def get_item_uoms(item_code):
    """
    Fetch Default UOM (Stock UOM) and Sales UOM for an item.
    """
    item_data = frappe.db.get_value("Item", item_code, ["stock_uom", "sales_uom"], as_dict=True)
    return item_data or {"stock_uom": "N/A", "sales_uom": "N/A"}


def execute(filters=None):
    columns, data = gross_profit_execute.execute(filters)

    # Add Default UOM and Sales UOM columns
    columns.insert(2, {"label": "Default UOM", "fieldname": "default_uom", "fieldtype": "Data", "width": 120})
    columns.insert(3, {"label": "Sales UOM", "fieldname": "sales_uom", "fieldtype": "Data", "width": 120})

    # Add a UOM filter
    selected_uom = filters.get("uom") if filters else None

    # Process data based on selected UOM
    for row in data[:-1]:
        if filters.get("group_by") == "Item Code":
            item_code = row[0]
        else:
            item_code = row.get("item_code")

        if item_code:
            # Fetch Default UOM and Sales UOM
            uom_data = get_item_uoms(item_code)
            default_uom = uom_data.get("stock_uom", "N/A")
            sales_uom = uom_data.get("sales_uom", "N/A")

            # Insert UOM values in the row
            if isinstance(row, list):  # If row is a list (array format)
                row.insert(2, default_uom)
                row.insert(3, sales_uom)
            else:  # If row is a dictionary (dict format)
                row["default_uom"] = default_uom
                row["sales_uom"] = sales_uom

            # Apply UOM conversion if selected UOM is provided
            if selected_uom:
                uom_conversions = get_uom_conversions(item_code)
                conversion_factor = uom_conversions.get(selected_uom, 1)  # Default to 1 if no conversion found

                qty = row[4] if isinstance(row, list) else row.get("qty", 0) or 0
                valuation_rate = row[6] if isinstance(row, list) else row.get("valuation_rate", 0) or 0
                avg_selling_rate = row[7] if isinstance(row, list) else row.get("avg_selling_rate", 0) or 0  # FIXED Fieldname
                selling_amount = row[9] if isinstance(row, list) else row.get("selling_amount", 0) or 0  # FIXED Index
                buying_amount = row[10] if isinstance(row, list) else row.get("buying_amount", 0) or 0  # FIXED Index
                gross_profit = row[11] if isinstance(row, list) else row.get("gross_profit", 0) or 0  # FIXED Index
                gross_profit_percent = row[12] if isinstance(row, list) else row.get("gross_profit_%", 0) or 0  # FIXED Index

                # Conversion Calculations
                converted_qty = round((qty or 0) / conversion_factor, 2)
                converted_valuation_rate = round((valuation_rate / conversion_factor) if conversion_factor else valuation_rate, 2)

                if isinstance(avg_selling_rate, (int, float)):
                    converted_avg_selling_rate = round(avg_selling_rate / conversion_factor, 2) if conversion_factor else avg_selling_rate
                else:
                    frappe.throw(f"Invalid avg_selling_rate for item {item_code}: {avg_selling_rate}")

                # Assign updated values
                if isinstance(row, list):
                    row[4] = converted_qty
                    row[6] = converted_valuation_rate
                    row[7] = converted_avg_selling_rate  # FIXED Index
                    row[9] = round(selling_amount, 2)  # FIXED Index
                    row[10] = round(buying_amount, 2)  # FIXED Index
                    row[11] = round(gross_profit, 2)  # FIXED Index
                    row[12] = round(gross_profit_percent, 2)  # FIXED Index
                else:
                    row["qty"] = converted_qty
                    row["valuation_rate"] = converted_valuation_rate
                    row["avg_selling_rate"] = converted_avg_selling_rate  # FIXED Fieldname
                    row["selling_amount"] = round(selling_amount, 2)
                    row["buying_amount"] = round(buying_amount, 2)
                    row["gross_profit"] = round(gross_profit, 2)
                    row["gross_profit_%"] = round(gross_profit_percent, 2)
    row = data[-1]
    if isinstance(row, list):  # If row is a list (array format)
        row.insert(2, None)
        row.insert(3, None)
    else:  # If row is a dictionary (dict format)
        row["default_uom"] = None
        row["sales_uom"] = None
    return columns, data
