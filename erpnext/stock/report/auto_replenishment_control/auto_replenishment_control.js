frappe.query_reports["Auto Replenishment Control"] = {
    filters: [
        {
            fieldname: "custom_asal",
            label: __("Warehouse Asal"),
            fieldtype: "Select",
            options: [
                "",
                "GRA",
                "GHW",
                "GGS",
                "GHL",
                "GHM",
                "GHTM",
                "GHTI",
                "GHI",
                "GHDS",
                "GHPD",
                "GHKR",
                "GHTU",
                "GHSR",
                "GHGI",
                "GHAN"
            ]
        },
        {
            fieldname: "custom_tujuan",
            label: __("Warehouse Tujuan"),
            fieldtype: "Select",
            options: [
                "",
                "GRA",
                "GHW",
                "GGS",
                "GHL",
                "GHM",
                "GHTM",
                "GHTI",
                "GHI",
                "GHDS",
                "GHPD",
                "GHKR",
                "GHTU",
                "GHSR",
                "GHGI",
                "GHAN"
            ]
        },
        {
            fieldname: "item_code",
            label: __("Item Code"),
            fieldtype: "Link",
            options: "Item"
        }
    ]
};
