// Copyright (c) 2025, Pooja Vadher and contributors
// For license information, please see license.txt

frappe.query_reports["Stock Summary with UOM-wise Valuation"] = {
	"filters": [
        {
            fieldname: "item_codes",
            label: "Items",
            fieldtype: "MultiSelectList",
            get_data: function(txt) {
                return frappe.db.get_link_options("Item", txt);
            }
        },
        {
            fieldname: "uoms",
            label: "UOMs",
            fieldtype: "MultiSelectList",
            get_data: function(txt) {
                return frappe.db.get_link_options("UOM", txt);
            }
        },
        {
            fieldname: "warehouse",
            label: "Warehouse",
            fieldtype: "Link",
            options: "Warehouse"
        }
    ]
};
