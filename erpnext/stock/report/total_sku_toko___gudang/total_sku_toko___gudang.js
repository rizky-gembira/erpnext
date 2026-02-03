// // Copyright (c) 2025, Frappe Technologies Pvt. Ltd. and contributors
// // For license information, please see license.txt
// /* eslint-disable */

// frappe.query_reports["Total SKU Toko - Gudang"] = {
// 	"filters": [
// 		{
// 			"fieldname": "to_date",
// 			"label": "To Date",
// 			"fieldtype": "Date",
// 			"default": frappe.datetime.get_today(),
// 			"reqd": 1,
// 			"description": "Ambil snapshot sampai tanggal ini (inclusive)"
// 		},
// 		{
// 			"fieldname": "area",
// 			"label": "Area",
// 			"fieldtype": "Select",
// 			"options": "\nNorth Sulawesi\nSouth Sulawesi\nGorontalo",
// 			"description": "Filter area (opsional)."
// 		},
// 		{
// 			"fieldname": "site",
// 			"label": "Site",
// 			"fieldtype": "Data",
// 			"description": "Filter per site (opsional). Gunakan kode seperti DC_Mdo, GGS, dll."
// 		}
// 	]
// };

frappe.query_reports["Total SKU Toko - Gudang"] = {
    "filters": [
        {
            "fieldname": "from_date",
            "label": __("From Date"),
            "fieldtype": "Date",
            "default": frappe.datetime.add_days(frappe.datetime.get_today(), -7),
            "reqd": 1
        },
        {
            "fieldname": "to_date",
            "label": __("To Date"),
            "fieldtype": "Date",
            "default": frappe.datetime.get_today(),
            "reqd": 1
        },
        {
            "fieldname": "trend_days",
            "label": __("Trend (days)"),
            "fieldtype": "Int",
            "default": 7
        },
        {
            "fieldname": "site",
            "label": __("Site"),
            "fieldtype": "Link",
            "options": "Total SKU Snapshot",
            "get_query": function() {
                return {
                    "query": "erpnext.stock.report.total_sku_toko___gudang.total_sku_toko___gudang.get_sites"
                };
            }
        }
    ]
};
