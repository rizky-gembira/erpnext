frappe.query_reports["Procurement Tracking Report"] = {
    "filters": [
        {
            "fieldname": "from_date",
            "label": __("From Date"),
            "fieldtype": "Date",
            "default": frappe.datetime.add_months(frappe.datetime.get_today(), -1),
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
            "fieldname": "supplier",
            "label": __("Supplier"),
            "fieldtype": "Link",
            "options": "Supplier"
        },
        {
            "fieldname": "item_code",
            "label": __("Item Code"),
            "fieldtype": "Link",
            "options": "Item"
        },
        {
            "fieldname": "mismatch_filter",
            "label": __("Mismatch Filter"),
            "fieldtype": "Select",
            "options": "\nDemand vs DPO\nDPO vs PO\nPO vs PR\nAll",
            "default": ""
        },
        {
            "fieldname": "show_leadtime_view",
            "label": __("Compact Leadtime View"),
            "fieldtype": "Check"
        },
        {
            "fieldname": "po_vs_pr_only",
            "label": __("PO Vs PR Only"),
            "fieldtype": "Check"
        }

    ],
    onload: function (report) {
        // hapus legend lama biar tidak dobel
        $("#procurement-legend").remove();

        // cari elemen filter (biasanya di sidebar kiri)
        let $filters_area = $(report.page.sidebar);

        // inject legend collapsible
        $filters_area.append(`
            <details id="procurement-legend" style="margin-top:10px;padding:8px;border:1px solid #ddd;border-radius:5px;background:#fafafa">
                <summary style="cursor:pointer;font-weight:600">Legend (Keterangan Warna)</summary>
                <div style="margin-top:8px;line-height:1.6">
                    <b>Progress Percentage:</b><br>
                    <span style="color:#d9534f;font-weight:600">Merah</span>: Progress &lt; 50%<br>
                    <span style="color:#f0ad4e;font-weight:600">Oranye</span>: Progress 50% - 89%<br>
                    <span style="color:#5cb85c;font-weight:600">Hijau</span>: Progress ≥ 90%<br><br>

                    <b>Mismatch Highlight:</b><br>
                    <span style="border-bottom:3px solid #d9534f;">Demand vs DPO mismatch</span><br>
                    <span style="border-bottom:3px solid #f0ad4e;">DPO vs PO mismatch</span><br>
                    <span style="border-bottom:3px solid #5bc0de;">PO vs PR mismatch</span><br>
                    <span style="border-bottom:3px solid #8a2be2;">Multiple mismatch (All)</span>
                </div>
            </details>
        `);
    },
    "formatter": function (value, row, column, data, default_formatter) {
        value = default_formatter(value, row, column, data);

        if (!data) return value;

        // Colorize progress % (ordered_pct, received_pct)
        if (column.fieldname === "ordered_pct" || column.fieldname === "received_pct") {
            var pct = parseFloat(data[column.fieldname]) || 0;
            var color = pct < 50 ? "#d9534f" : (pct < 90 ? "#f0ad4e" : "#5cb85c");
            value = `<span style="color:${color};font-weight:600">${value}</span>`;
            return value;
        }

        // border highlight by mismatch filter (client-side visual)
        var mf = frappe.query_report.get_filter_value("mismatch_filter") || "";
        var demand = data.demand_qty || 0;
        var draft = data.draft_qty || 0;
        var ordered = data.ordered_qty || 0;
        var received = data.received_qty || 0;

        // Only apply highlight when user selected a mismatch filter (helps focus)
        if (mf === "Demand vs DPO" && demand !== draft) {
            // highlight demand and draft columns (but here we just wrap the displayed value)
            value = `<span style="border-bottom:3px solid #d9534f;padding-bottom:2px">${value}</span>`;
        }
        if (mf === "DPO vs PO" && draft !== ordered) {
            value = `<span style="border-bottom:3px solid #f0ad4e;padding-bottom:2px">${value}</span>`;
        }
        if (mf === "PO vs PR" && ordered !== received) {
            value = `<span style="border-bottom:3px solid #5bc0de;padding-bottom:2px">${value}</span>`;
        }
        if (mf === "All" && ((demand !== draft) || (draft !== ordered) || (ordered !== received))) {
            value = `<span style="border-bottom:3px solid #8a2be2;padding-bottom:2px">${value}</span>`;
        }

        return value;
    }
};
