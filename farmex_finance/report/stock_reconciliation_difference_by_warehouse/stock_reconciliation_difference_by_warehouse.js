frappe.query_reports["Stock Reconciliation Difference by Warehouse"] = {
    "filters": [
        {
            // 1️⃣ Warehouse first
            "fieldname": "warehouse",
            "label": "Warehouse",
            "fieldtype": "Link",
            "options": "Warehouse",
            "reqd": 1,
            // clear the reconciliation selection whenever warehouse changes
            "on_change": function() {
                frappe.query_report.set_filter_value('stock_reconciliation', null);
            }
        },
        {
            // 2️⃣ Then Stock Reconciliation, filtered by warehouse
            "fieldname": "stock_reconciliation",
            "label": "Stock Reconciliation",
            "fieldtype": "Link",
            "options": "Stock Reconciliation",
            "reqd": 1,
            "get_query": function() {
                const wh = frappe.query_report.get_filter_value('warehouse');
                return {
                    filters: {
                        // assuming your Stock Reconciliation doctype uses `set_warehouse`
                        "set_warehouse": wh
                    }
                };
            }
        }
    ]
};
