// frappe.query_reports["Standard Buying Rate History"] = {
//     "filters": [
//         {
//             "fieldname": "from_date",
//             "label": "From Date",
//             "fieldtype": "Date",
//             "default": frappe.datetime.get_today(),
//             "reqd": 1
//         },
//         {
//             "fieldname": "to_date",
//             "label": "To Date",
//             "fieldtype": "Date",
//             "default": frappe.datetime.get_today(),
//             "reqd": 1
//         },
//         {
//             "fieldname": "fiscal_year",
//             "label": __("Fiscal Year"),
//             "fieldtype": "Link",
//             "options": "Fiscal Year",
//             "reqd": 0,
//             "depends_on": "eval:doc.history_bulanan==1"
//         },
//         {
//             "fieldname": "history_bulanan",
//             "label": __("History Bulanan"),
//             "fieldtype": "Check",
//             "default": 0
//         },
//         {
//             "fieldname": "harga_jual",
//             "label": __("Munculkan Harga Jual"),
//             "fieldtype": "Check",
//             "default": 0
//         },
//         {
//             "fieldname": "tim_pricing",
//             "label": __("Filter Tim Pricing"),
//             "fieldtype": "Check",
//             "default": 0
//         },
//         // {
//         //     "fieldname": "show_competitor_price",
//         //     "label": __("Tampilkan Harga Kompetitor"),
//         //     "fieldtype": "Check",
//         //     "default": 0
//         // },
//         {
//             "label": __("Harga Beli Naik - Harga Jual Belum Berubah"),
//             "fieldname": "harga_naik_belum_berubah",
//             "fieldtype": "Check",
//             "default": 0
//         },


//     ],

//     onload: function(report) {
        
//         report.get_filter("to_date").df.on_change = () => {
//             const from = report.get_filter_value("from_date");
//             const to = report.get_filter_value("to_date");
//             if (from && to && frappe.datetime.get_date_diff(from, to) < 0) {
//                 frappe.msgprint("From Date harus lebih awal atau sama dengan To Date.");
//             }
//         };

      
//         const allowed_users = ["ronny.nba@gmail.com", "ronny", "Administrator"];
//         if (!allowed_users.includes(frappe.session.user)) {
//             const wrapper = report.get_filter("harga_jual").$wrapper;
//             wrapper.find("input").prop("disabled", true);
//             wrapper.append('<small style="color:red;">Level req : CEO. Hanya user CEO yang bisa centang.</small>');
//         }

//         const allowed_users_tim = ["casandralodenz@gmail.com", "indriyanihiola@gmail.com", "Administrator"];
//         if (!allowed_users_tim.includes(frappe.session.user)) {
//             const wrapper2 = report.get_filter("tim_pricing").$wrapper;
//             wrapper2.find("input").prop("disabled", true);
//             wrapper2.append('<small style="color:red;">Filter hanya untuk Aya & Indi</small>');
//         }
//     },

//     formatter: function(value, row, column, data, default_formatter) {
//         let formatted = default_formatter(value, row, column, data);

//         // Styling Delta Value
//         if (column.fieldname === "Delta Value") {
//             const is_positive = value && value.toString().trim().startsWith("+");
//             const is_negative = value && (value.toString().trim().startsWith("-") || value.toString().trim().startsWith("−"));
//             let style = is_positive ? "color: red; font-weight: 600;" : (is_negative ? "color: green; font-weight: 600;" : "");
//             let icon = is_positive ? "▲ " : (is_negative ? "▼ " : "");
//             formatted = `<div style="${style}">${icon}${frappe.utils.escape_html(value)}</div>`;
//         }

//         // Styling Delta (%)
//         if (column.fieldname === "Delta (%)") {
//             const numeric_value = parseFloat(value);
//             let style = "";
//             if (!isNaN(numeric_value)) {
//                 style = numeric_value > 0 ? "color: red; font-weight: 600;" : (numeric_value < 0 ? "color: green; font-weight: 600;" : "color: black;");
//             }
//             formatted = `<div style="${style}">${frappe.utils.escape_html(value)}</div>`;
//         }

//         // Styling Info Harga Jual
//         if (column.fieldname === "Info Harga Jual" && value) {
//             if (value.includes("Belum Berubah")) {
//                 formatted = `<span style="color: red; font-weight: 600;">${frappe.utils.escape_html(value)}</span>`;
//             } else if (value.includes("diubah pada")) {
//                 formatted = `<span style="color: green; font-weight: 600;">${frappe.utils.escape_html(value)}</span>`;
//             }
//         }

//         return formatted;
//     }
// };


// frappe.query_reports["Standard Buying Rate History"] = {
//     "filters": [
//         {
//             "fieldname": "from_date",
//             "label": "From Date",
//             "fieldtype": "Date",
//             "default": frappe.datetime.get_today(),
//             "reqd": 1
//         },
//         {
//             "fieldname": "to_date",
//             "label": "To Date",
//             "fieldtype": "Date",
//             "default": frappe.datetime.get_today(),
//             "reqd": 1
//         },
//         {
//             "fieldname": "fiscal_year",
//             "label": __("Fiscal Year"),
//             "fieldtype": "Link",
//             "options": "Fiscal Year",
//             "reqd": 0,
//             "depends_on": "eval:doc.history_bulanan==1"
//         },
//         {
//             "fieldname": "history_bulanan",
//             "label": __("History Bulanan"),
//             "fieldtype": "Check",
//             "default": 0
//         },
//         {
//             "fieldname": "harga_jual",
//             "label": __("Munculkan Harga Jual"),
//             "fieldtype": "Check",
//             "default": 0
//         },
//         {
//             "fieldname": "tim_pricing",
//             "label": __("Filter Tim Pricing"),
//             "fieldtype": "Check",
//             "default": 0
//         },
//         {
//             "label": __("Harga Beli Naik - Harga Jual Belum Berubah"),
//             "fieldname": "harga_naik_belum_berubah",
//             "fieldtype": "Check",
//             "default": 0
//         },
//     ],

//     // ===========================================
//     // CUSTOM FUNCTION: open_url_post (compatible all versions)
//     // ===========================================
//     open_url_post: function(url, params) {
//         const form = document.createElement("form");
//         form.method = "POST";
//         form.action = url;
//         form.style.display = "none";

//         // CSRF token wajib jika login
//         const csrf = document.createElement("input");
//         csrf.type = "hidden";
//         csrf.name = "csrf_token";
//         csrf.value = frappe.csrf_token;
//         form.appendChild(csrf);

//         // Append params
//         for (let key in params) {
//             const input = document.createElement("input");
//             input.type = "hidden";
//             input.name = key;
//             // convert object → JSON
//             input.value = typeof params[key] === "object" ? JSON.stringify(params[key]) : params[key];
//             form.appendChild(input);
//         }

//         document.body.appendChild(form);
//         form.submit();
//         document.body.removeChild(form);
//     },

//     // ===========================================
//     // ONLOAD
//     // ===========================================
//     onload: function(report) {

//         report.get_filter("to_date").df.on_change = () => {
//             const from = report.get_filter_value("from_date");
//             const to = report.get_filter_value("to_date");
//             if (from && to && frappe.datetime.get_date_diff(from, to) < 0) {
//                 frappe.msgprint("From Date harus lebih awal atau sama dengan To Date.");
//             }
//         };

//         const allowed_users = ["ronny.nba@gmail.com", "ronny", "Administrator"];
//         if (!allowed_users.includes(frappe.session.user)) {
//             const wrapper = report.get_filter("harga_jual").$wrapper;
//             wrapper.find("input").prop("disabled", true);
//             wrapper.append('<small style="color:red;">Level req : CEO. Hanya user CEO yang bisa centang.</small>');
//         }

//         const allowed_users_tim = ["casandralodenz@gmail.com", "indriyanihiola@gmail.com", "Administrator"];
//         if (!allowed_users_tim.includes(frappe.session.user)) {
//             const wrapper2 = report.get_filter("tim_pricing").$wrapper;
//             wrapper2.find("input").prop("disabled", true);
//             wrapper2.append('<small style="color:red;">Filter hanya untuk Aya & Indi</small>');
//         }

//         // ===========================================
//         // FIX EXPORT BUTTON (clean excel using table columns)
//         // ===========================================
//         report.page.add_inner_button(__('Export Clean Excel'), function () {
//             // ambil kolom dan data langsung dari report
//             const columns = frappe.query_report.columns;
//             const data = frappe.query_report.data;

//             if (!report.get_filter_value("tim_pricing")) {
//                 frappe.msgprint(__('Untuk export ini, centang "Filter Tim Pricing" terlebih dahulu.'));
//                 return;
//             }

//             if (!columns || !columns.length) {
//                 frappe.msgprint("Kolom report tidak ditemukan.");
//                 return;
//             }
//             if (!data || !data.length) {
//                 frappe.msgprint("Tidak ada data untuk diekspor.");
//                 return;
//             }

//             try {
//                 const header = columns.map(col => col.label || col.fieldname);

//                 const rows = data.map(r => {
//                     return columns.map(col => {
//                         let v = r[col.fieldname];
//                         if (typeof v === "string") v = v.replace(/<[^>]*>/g, "").trim();
//                         return v;
//                     });
//                 });

//                 const wb = XLSX.utils.book_new();
//                 const ws = XLSX.utils.aoa_to_sheet([header, ...rows]);
//                 XLSX.utils.book_append_sheet(wb, ws, "Clean Data");

//                 XLSX.writeFile(wb, "Standard_Buying_Rate_History_Clean.xlsx");

//             } catch (e) {
//                 console.error("Export Excel Error:", e);
//                 frappe.msgprint("Gagal membuat Excel: " + e.message);
//             }
//         });

//     },

//     // ===========================================
//     // FORMATTER (biarkan seperti sebelumnya)
//     // ===========================================
//     formatter: function(value, row, column, data, default_formatter) {
//         let formatted = default_formatter(value, row, column, data);

//         if (column.fieldname === "Delta Value") {
//             const is_positive = value && value.toString().trim().startsWith("+");
//             const is_negative = value && (value.toString().trim().startsWith("-") || value.toString().trim().startsWith("−"));
//             let style = is_positive ? "color: red; font-weight: 600;" :
//                         is_negative ? "color: green; font-weight: 600;" : "";
//             let icon = is_positive ? "▲ " : (is_negative ? "▼ " : "");
//             formatted = `<div style="${style}">${icon}${frappe.utils.escape_html(value)}</div>`;
//         }

//         if (column.fieldname === "Delta (%)") {
//             const numeric_value = parseFloat(value);
//             let style = "";
//             if (!isNaN(numeric_value)) {
//                 style = numeric_value > 0 ? "color: red; font-weight: 600;" :
//                         numeric_value < 0 ? "color: green; font-weight: 600;" :
//                         "color: black;";
//             }
//             formatted = `<div style="${style}">${frappe.utils.escape_html(value)}</div>`;
//         }

//         if (column.fieldname === "Info Harga Jual" && value) {
//             if (value.includes("Belum Berubah")) {
//                 formatted = `<span style="color: red; font-weight: 600;">${frappe.utils.escape_html(value)}</span>`;
//             } else if (value.includes("diubah pada")) {
//                 formatted = `<span style="color: green; font-weight: 600;">${frappe.utils.escape_html(value)}</span>`;
//             }
//         }

//         return formatted;
//     }
// };


frappe.query_reports["Standard Buying Rate History"] = {
    "filters": [
        {
            "fieldname": "from_date",
            "label": "From Date",
            "fieldtype": "Date",
            "default": frappe.datetime.get_today(),
            "reqd": 1
        },
        {
            "fieldname": "to_date",
            "label": "To Date",
            "fieldtype": "Date",
            "default": frappe.datetime.get_today(),
            "reqd": 1
        },
        {
            "fieldname": "fiscal_year",
            "label": __("Fiscal Year"),
            "fieldtype": "Link",
            "options": "Fiscal Year",
            "reqd": 0,
            "depends_on": "eval:doc.history_bulanan==1"
        },
        {
            "fieldname": "history_bulanan",
            "label": __("History Bulanan"),
            "fieldtype": "Check",
            "default": 0
        },
        {
            "fieldname": "harga_jual",
            "label": __("Munculkan Harga Jual"),
            "fieldtype": "Check",
            "default": 0
        },
        {
            "fieldname": "tim_pricing",
            "label": __("Filter Tim Pricing"),
            "fieldtype": "Check",
            "default": 0
        },
        {
            "label": __("Harga Beli Naik - Harga Jual Belum Berubah"),
            "fieldname": "harga_naik_belum_berubah",
            "fieldtype": "Check",
            "default": 0
        },
    ],

    // ===========================================
    // CUSTOM FUNCTION: open_url_post
    // ===========================================
    open_url_post: function(url, params) {
        const form = document.createElement("form");
        form.method = "POST";
        form.action = url;
        form.style.display = "none";

        const csrf = document.createElement("input");
        csrf.type = "hidden";
        csrf.name = "csrf_token";
        csrf.value = frappe.csrf_token;
        form.appendChild(csrf);

        for (let key in params) {
            const input = document.createElement("input");
            input.type = "hidden";
            input.name = key;
            input.value = typeof params[key] === "object" ? JSON.stringify(params[key]) : params[key];
            form.appendChild(input);
        }

        document.body.appendChild(form);
        form.submit();
        document.body.removeChild(form);
    },

    // ===========================================
    // ONLOAD
    // ===========================================
    onload: function(report) {

        report.get_filter("to_date").df.on_change = () => {
            const from = report.get_filter_value("from_date");
            const to = report.get_filter_value("to_date");
            if (from && to && frappe.datetime.get_date_diff(from, to) < 0) {
                frappe.msgprint("From Date harus lebih awal atau sama dengan To Date.");
            }
        };

        const allowed_users = ["ronny.nba@gmail.com", "ronny", "Administrator"];
        if (!allowed_users.includes(frappe.session.user)) {
            const wrapper = report.get_filter("harga_jual").$wrapper;
            wrapper.find("input").prop("disabled", true);
            wrapper.append('<small style="color:red;">Level req : CEO. Hanya user CEO yang bisa centang.</small>');
        }

        const allowed_users_tim = ["ronny.nba@gmail.com", "ronny", "casandralodenz@gmail.com", "indriyanihiola@gmail.com", "Administrator"];
        if (!allowed_users_tim.includes(frappe.session.user)) {
            const wrapper2 = report.get_filter("tim_pricing").$wrapper;
            wrapper2.find("input").prop("disabled", true);
            wrapper2.append('<small style="color:red;">Filter hanya untuk Aya & Indi</small>');
        }

        // ===========================================
        // FIX EXPORT BUTTON → Server-side clean export
        // ===========================================
        report.page.add_inner_button(__('Export Clean Excel'), function () {

            if (!report.get_filter_value("tim_pricing")) {
                frappe.msgprint(__('Untuk export ini, centang "Filter Tim Pricing" terlebih dahulu.'));
                return;
            }

            const filter_list = report.get_values();

            frappe.query_reports["Standard Buying Rate History"].open_url_post(
                "/api/method/erpnext.stock.report.standard_buying_rate_history.standard_buying_rate_history.export_clean_excel",
                { filters: filter_list }
            );
        });
    },

    // ===========================================
    // FORMATTER
    // ===========================================
    formatter: function(value, row, column, data, default_formatter) {
        let formatted = default_formatter(value, row, column, data);

        if (column.fieldname === "Delta Value") {
            const is_positive = value && value.toString().trim().startsWith("+");
            const is_negative = value && (value.toString().trim().startsWith("-") || value.toString().trim().startsWith("−"));
            let style = is_positive ? "color: red; font-weight: 600;" :
                        is_negative ? "color: green; font-weight: 600;" : "";
            let icon = is_positive ? "▲ " : (is_negative ? "▼ " : "");
            formatted = `<div style="${style}">${icon}${frappe.utils.escape_html(value)}</div>`;
        }

        if (column.fieldname === "Delta (%)") {
            const numeric_value = parseFloat(value);
            let style = "";
            if (!isNaN(numeric_value)) {
                style = numeric_value > 0 ? "color: red; font-weight: 600;" :
                        numeric_value < 0 ? "color: green; font-weight: 600;" :
                        "color: black;";
            }
            formatted = `<div style="${style}">${frappe.utils.escape_html(value)}</div>`;
        }

        if (column.fieldname === "Info Harga Jual" && value) {
            if (value.includes("Belum Berubah")) {
                formatted = `<span style="color: red; font-weight: 600;">${frappe.utils.escape_html(value)}</span>`;
            } else if (value.includes("diubah pada")) {
                formatted = `<span style="color: green; font-weight: 600;">${frappe.utils.escape_html(value)}</span>`;
            }
        }

        return formatted;
    }
};
