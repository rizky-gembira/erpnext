frappe.query_reports["Report Qty Terjual"] = {
    "filters": [
        {
            "fieldname": "from_date",
            "label": __("From Date"),
            "fieldtype": "Date",
            "reqd": 1
        },
        {
            "fieldname": "to_date",
            "label": __("To Date"),
            "fieldtype": "Date",
            "reqd": 1
        },
        {
            "fieldname": "cost_center",
            "label": __("Nama Toko"),
            "fieldtype": "Link",
            "options": "Cost Center"
        },
        {
            "fieldname": "item_code",
            "label": __("Item Code"),
            "fieldtype": "Link",
            "options": "Item"
        },
        {
            "fieldname": "khusus_member",
            "label": __("Khusus Member"),
            "fieldtype": "Check",
            "on_change": function () {
                let khususMember = frappe.query_report.get_filter_value("khusus_member");

                if (khususMember) {
                    frappe.query_report.set_filter_value("item_code", "10020275");
                }
            }
        },
        {
            "fieldname": "group_by_store",
            "label": __("Group By Store"),
            "fieldtype": "Check",
            "on_change": function () {
                let groupBy = frappe.query_report.get_filter_value("group_by_store");
                let itemCode = frappe.query_report.get_filter_value("item_code");

                if (groupBy && !itemCode) {
                    frappe.msgprint("Silakan pilih filter <b>Item Code</b> sebelum menggunakan 'Group By Store'");
                }
            }
        }
    ]
};
