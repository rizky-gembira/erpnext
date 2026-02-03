frappe.query_reports["Total SKU Analytics"] = {
    "filters": [
        {
            "fieldname": "from_date",
            "label": __("From Date"),
            "fieldtype": "Date",
            "default": frappe.datetime.get_today(),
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
            "fieldname": "hide_delta",
            "label": __("Hide Delta (Δ)"),
            "fieldtype": "Check",
            "default": 0
        },
        // Uncomment jika mau filter site aktif lagi
        // {
        //     "fieldname": "site",
        //     "label": __("Site"),
        //     "fieldtype": "Link",
        //     "options": "Total SKU Snapshot",
        //     "get_query": function() {
        //         return {
        //             "query": "erpnext.stock.report.total_sku_analytics.total_sku_analytics.get_sites"
        //         };
        //     }
        // }
    ],

    "formatter": function(value, row, column, data, default_formatter) {
        value = default_formatter(value, row, column, data);

        // highlight merah untuk nilai SKU < Ideal SKU
        if (column.fieldname.startsWith("sku_")) {
            const delta_field = column.fieldname.replace("sku_", "delta_");
            if (data[delta_field] < 0) {
                value = `<span style="color:red;">${value}</span>`;
            }
        }

        // highlight hijau untuk delta positif
        if (column.fieldname.startsWith("delta_") && data[column.fieldname] > 0) {
            value = `<span style="color:green;">${value}</span>`;
        }

        return value;
    }
};


