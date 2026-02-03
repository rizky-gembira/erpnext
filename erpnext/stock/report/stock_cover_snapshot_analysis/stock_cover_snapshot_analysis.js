frappe.query_reports["Stock Cover Snapshot Analysis"] = {
    filters: [
        {
            fieldname: "date",
            label: __("Snapshot Date"),
            fieldtype: "Date",
            default: frappe.datetime.get_today(),
            reqd: 1
        },
        {
            fieldname: "warehouse",
            label: __("Warehouse"),
            fieldtype: "Link",
            options: "Warehouse"
        },
        {
            fieldname: "item_code",
            label: __("Item"),
            fieldtype: "Link",
            options: "Item"
        },
        {
            fieldname: "only_need_reorder",
            label: __("Only Need Reorder"),
            fieldtype: "Check",
            default: 0
        },
        {
            fieldname: "sold_but_empty",
            label: __("Sold but Stock Empty"),
            fieldtype: "Check",
            default: 0
        }
    ]
};
