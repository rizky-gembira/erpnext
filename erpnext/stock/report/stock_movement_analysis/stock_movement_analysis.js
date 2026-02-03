// Copyright (c) 2025, Your Company and contributors
// For license information, please see license.txt

frappe.query_reports["Stock Movement Analysis"] = {
    filters: [
        {
            fieldname: "warehouse",
            label: "Warehouse",
            fieldtype: "Link",
            options: "Warehouse",
            reqd: 0
        },
        {
            fieldname: "item_group",
            label: "Item Group",
            fieldtype: "Link",
            options: "Item Group",
            reqd: 0
        },
        {
            fieldname: "from_date",
            label: "From Date",
            fieldtype: "Date",
            reqd: 0,
            default: frappe.datetime.add_months(frappe.datetime.get_today(), -6)
        },
        {
            fieldname: "to_date",
            label: "To Date",
            fieldtype: "Date",
            reqd: 0,
            default: frappe.datetime.get_today()
        },
        {
            fieldname: "group_by_item_group",
            label: "Group by Item Group",
            fieldtype: "Check",
            default: 0
        },
        {
            fieldname: "show_dc_only",
            label: "Show DC Only",
            fieldtype: "Check",
            default: 0
        },
        {
            fieldname: "deadstock_only",
            label: "Show Dead Stock Only (Toko)",
            fieldtype: "Check",
            default: 0
        }
    ],

    formatter: function (value, row, column, data, default_formatter) {
        value = default_formatter(value, row, column, data);

        if (column.fieldname === "movement_status" && data && data.movement_status) {
            let color_map = {
                "Fast Moving": "#28a745",         // green
                "Slow Moving": "#ffc107",         // yellow
                "Non Moving / Dead Stock": "#dc3545", // red
                "New Item": "#17a2b8"             // blue
            };

            const color = color_map[data.movement_status] || "#000";
            return `<span style="color:${color}; font-weight:bold">${data.movement_status}</span>`;
        }

        return value;
    }
};
