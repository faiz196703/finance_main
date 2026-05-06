# Copyright (c) 2025, Your Company and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import flt, getdate
from collections import defaultdict

def execute(filters=None):
    if not filters:
        filters = {}
    
    validate_filters(filters)
    columns = get_columns()
    data = get_data(filters)
    
    return columns, data

def validate_filters(filters):
    if not filters.get("company"):
        frappe.throw(_("Please select a Company"))
    
    if filters.get("from_date") and filters.get("to_date"):
        if getdate(filters.get("from_date")) > getdate(filters.get("to_date")):
            frappe.throw(_("From Date cannot be greater than To Date"))

def get_columns():
    return [
        {
            "label": _("Item Name"),
            "fieldname": "item_name",
            "fieldtype": "Link",
            "options": "Item",
            "width": 180
        },
        {
            "label": _("Item Code"),
            "fieldname": "item_code",
            "fieldtype": "Link",
            "options": "Item",
            "width": 120
        },
        {
            "label": _("Item Group"),
            "fieldname": "item_group",
            "fieldtype": "Link",
            "options": "Item Group",
            "width": 120
        },
        {
            "label": _("Brand"),
            "fieldname": "brand",
            "fieldtype": "Link",
            "options": "Brand",
            "width": 100
        },
        {
            "label": _("Avg Purchase Amount"),
            "fieldname": "avg_purchase_amount",
            "fieldtype": "Currency",
            "width": 150
        },
        {
            "label": _("Landed Cost Amount"),
            "fieldname": "landed_cost_amount",
            "fieldtype": "Currency",
            "width": 150
        },
		{
            "label": _("Landed Cost Voucher"),
            "fieldname": "landed_cost_voucher",
            "fieldtype": "Link",
            "options": "Landed Cost Voucher",
            "width": 150
        },
        {
            "label": _("Avg Sales Price"),
            "fieldname": "avg_sales_price",
            "fieldtype": "Currency",
            "width": 150
        }
    ]

def get_data(filters):
    # Build item filters
    item_filters = {"disabled": 0}
    
    if filters.get("item_code"):
        item_filters["item_code"] = filters.get("item_code")
    
    if filters.get("item_group"):
        item_filters["item_group"] = filters.get("item_group")
    
    if filters.get("brand"):
        item_filters["brand"] = filters.get("brand")
    
    # Fetch all items
    items = {item.name: item for item in frappe.get_all(
        "Item", 
        fields=["name", "item_name", "item_code", "item_group", "brand"], 
        filters=item_filters
    )}
    
    if not items:
        return []
    
    # Setup hashmaps for calculations
    purchase_data = defaultdict(list)
    landed_cost_data = defaultdict(list)  # Changed to list to store voucher references
    sales_data = defaultdict(list)
    
    # Get list of purchase receipts for the company and date range
    pr_parent_filters = {"docstatus": 1, "company": filters.get("company")}
    
    if filters.get("from_date"):
        pr_parent_filters["posting_date"] = [">=", filters.get("from_date")]
    if filters.get("to_date"):
        if pr_parent_filters.get("posting_date"):
            pr_parent_filters["posting_date"] = ["between", [filters.get("from_date"), filters.get("to_date")]]
        else:
            pr_parent_filters["posting_date"] = ["<=", filters.get("to_date")]
            
    if filters.get("warehouse"):
        warehouse_filter = filters.get("warehouse")
        # First get purchase receipt items that were received in this warehouse
        pr_parent_list = [d.parent for d in frappe.get_all(
            "Purchase Receipt Item",
            filters={"warehouse": warehouse_filter, "docstatus": 1},
            fields=["distinct parent"]
        )]
        if pr_parent_list:
            pr_parent_filters["name"] = ["in", pr_parent_list]
        else:
            # No purchase receipts for this warehouse - return empty
            return []
    
    # Get valid purchase receipts
    purchase_receipts = [pr.name for pr in frappe.get_all(
        "Purchase Receipt",
        filters=pr_parent_filters,
        fields=["name"]
    )]
    
    if not purchase_receipts:
        return []
    
    # Bulk fetch purchase receipt data for valid parent receipts
    purchase_items = frappe.get_all(
        "Purchase Receipt Item",
        filters={
            "parent": ["in", purchase_receipts],
            "item_code": ["in", list(items.keys())],
            "docstatus": 1
        },
        fields=["item_code", "rate", "parent"]
    )
    
    # Populate purchase hashmap
    for item in purchase_items:
        purchase_data[item.item_code].append(flt(item.rate))
    
    # Get submitted Landed Cost Vouchers
    lcv_filters = {"docstatus": 1, "company": filters.get("company")}
    
    if filters.get("from_date"):
        lcv_filters["posting_date"] = [">=", filters.get("from_date")]
    if filters.get("to_date"):
        if lcv_filters.get("posting_date"):
            lcv_filters["posting_date"] = ["between", [filters.get("from_date"), filters.get("to_date")]]
        else:
            lcv_filters["posting_date"] = ["<=", filters.get("to_date")]
    
    submitted_lcvs = {lcv.name: lcv for lcv in frappe.get_all(
        "Landed Cost Voucher",
        filters=lcv_filters,
        fields=["name", "posting_date"]
    )}
    
    # Bulk fetch landed cost items for valid vouchers
    if submitted_lcvs:
        landed_cost_items = frappe.get_all(
            "Landed Cost Item",
            filters={
                "parent": ["in", list(submitted_lcvs.keys())],
                "receipt_document_type": "Purchase Receipt",
                "item_code": ["in", list(items.keys())]
            },
            fields=["item_code", "amount", "parent"]
        )
        
        # Populate landed cost hashmap with amounts and voucher references
        for item in landed_cost_items:
            landed_cost_data[item.item_code].append({
                "amount": flt(item.amount),
                "voucher": item.parent
            })
    
    # Get list of sales invoices for the company and date range
    si_parent_filters = {"docstatus": 1, "company": filters.get("company")}
    
    if filters.get("from_date"):
        si_parent_filters["posting_date"] = [">=", filters.get("from_date")]
    if filters.get("to_date"):
        if si_parent_filters.get("posting_date"):
            si_parent_filters["posting_date"] = ["between", [filters.get("from_date"), filters.get("to_date")]]
        else:
            si_parent_filters["posting_date"] = ["<=", filters.get("to_date")]
            
    if filters.get("warehouse"):
        si_parent_list = [d.parent for d in frappe.get_all(
            "Sales Invoice Item",
            filters={"warehouse": filters.get("warehouse"), "docstatus": 1},
            fields=["distinct parent"]
        )]
        if si_parent_list:
            si_parent_filters["name"] = ["in", si_parent_list]
        else:
            # If we're filtering by warehouse and there are no sales invoices, still show purchase data
            si_parent_list = []
    
    # Get valid sales invoices
    sales_invoices = [si.name for si in frappe.get_all(
        "Sales Invoice",
        filters=si_parent_filters,
        fields=["name"]
    )]
    
    # Bulk fetch sales invoice data for valid parent invoices
    if sales_invoices:
        sales_items = frappe.get_all(
            "Sales Invoice Item",
            filters={
                "parent": ["in", sales_invoices],
                "item_code": ["in", list(items.keys())],
                "docstatus": 1
            },
            fields=["item_code", "rate"]
        )
        
        # Populate sales hashmap
        for item in sales_items:
            sales_data[item.item_code].append(flt(item.rate))
    
    # Prepare report data
    result = []
    for item_code, item in items.items():
        # Check if the item has any purchase data
        purchase_rates = purchase_data.get(item_code, [])
        
        # Skip items with no purchase data unless include_zero_purchases is enabled
        if not purchase_rates and not filters.get("include_zero_purchases"):
            continue
            
        avg_purchase = sum(purchase_rates) / len(purchase_rates) if purchase_rates else 0
        
        # Get landed cost data
        landed_cost_entries = landed_cost_data.get(item_code, [])
        
        # Calculate average sales price
        sales_rates = sales_data.get(item_code, [])
        avg_sales = sum(sales_rates) / len(sales_rates) if sales_rates else 0
        
        # If no landed cost entries, add a single row for the item
        if not landed_cost_entries:
            result.append({
                "item_name": item.item_name,
                "item_code": item.item_code,
                "item_group": item.item_group,
                "brand": item.brand,
                "avg_purchase_amount": avg_purchase,
                "landed_cost_voucher": None,
                "landed_cost_amount": 0,
                "avg_sales_price": avg_sales
            })
        else:
            # Add a row for each landed cost voucher
            for i, lc_entry in enumerate(landed_cost_entries):
                # Only include item details in the first entry to avoid duplication
                result.append({
                    "item_name": item.item_name if i == 0 else "",
                    "item_code": item.item_code if i == 0 else "",
                    "item_group": item.item_group if i == 0 else "",
                    "brand": item.brand if i == 0 else "",
                    "avg_purchase_amount": avg_purchase if i == 0 else 0,
                    "landed_cost_voucher": lc_entry["voucher"],
                    "landed_cost_amount": lc_entry["amount"],
                    "avg_sales_price": avg_sales if i == 0 else 0
                })
    
    return result