// frappe.query_reports["Price Variance Analysis"] = {
//     filters: [
//         {
//             fieldname: "from_date",
//             label: __("From Date"),
//             fieldtype: "Date",
//             reqd: 1,
//             default: frappe.datetime.add_months(frappe.datetime.get_today(), -1),
//         },
//         {
//             fieldname: "to_date",
//             label: __("To Date"),
//             fieldtype: "Date",
//             reqd: 1,
//             default: frappe.datetime.get_today(),
//         },
//     ],
// };

// frappe.query_reports["Price Variance Analysis"] = {
//     filters: [
//         {
//             fieldname: "from_date",
//             label: __("From Date"),
//             fieldtype: "Date",
//             reqd: 1,
//             default: frappe.datetime.add_months(frappe.datetime.get_today(), -1),
//         },
//         {
//             fieldname: "to_date",
//             label: __("To Date"),
//             fieldtype: "Date",
//             reqd: 1,
//             default: frappe.datetime.get_today(),
//         },
//         {
//             fieldname: "view_mode",
//             label: __("View Mode"),
//             fieldtype: "Select",
//             options: [
//                 { label: "Summary (KPI)", value: "Summary" },
//                 { label: "By Supplier", value: "By Supplier" },
//             ],
//             default: "Summary",
//         },
//     ],
// };

frappe.query_reports["Price Variance Analysis"] = {
    filters: [
        {
            fieldname: "from_date",
            label: __("From Date"),
            fieldtype: "Date",
            reqd: 1,
            default: frappe.datetime.add_months(frappe.datetime.get_today(), -1)
        },
        {
            fieldname: "to_date",
            label: __("To Date"),
            fieldtype: "Date",
            reqd: 1,
            default: frappe.datetime.get_today()
        },
        {
            fieldname: "price_list",
            label: __("Price List"),
            fieldtype: "Link",
            options: "Price List",
            default: "Grosir Gorontalo",
            reqd: 1
        },
        {
            fieldname: "view_mode",
            label: __("View Mode"),
            fieldtype: "Select",
            options: [
                "Summary",
                "By Price List",
                "By Item"
            ],
            default: "Summary",
            reqd: 1,
            on_change: function () {
                frappe.query_report.refresh();
            }
        }
    ],

    onload: function(report) {
        report.page.add_inner_button("ℹ️ Info", function() {
            frappe.msgprint({
                title: __("Price Variance Analysis — Metode & Rumus"),
                indicator: "blue",
                message: `
                    <div style="line-height:1.7; font-size:13px;">

                        <b>Tujuan Report</b><br>
                        Report ini menganalisis <b>dampak perubahan harga jual</b>
                        berdasarkan <b>Item Price History</b> dalam periode tertentu.
                        <br><br>

                        Analisis dilakukan secara <b>berlapis (Layer 1–3)</b>
                        dan bersifat <b>event-based</b> (berdasarkan tanggal perubahan harga).

                        <br><br><hr>

                        <b>🔹 Sumber Data</b>
                        <ul>
                            <li><b>Item Price</b> (Selling)</li>
                            <li><b>Item Price History</b> (valid_from sebagai tanggal perubahan)</li>
                        </ul>

                        Yang dihitung <b>HANYA</b>:
                        <ul>
                            <li>Perubahan harga (old ≠ new)</li>
                            <li>Perubahan yang terjadi dalam range tanggal</li>
                        </ul>

                        <br><hr>

                        <b>🔹 Layer 1 — Summary</b><br>
                        Ringkasan dampak seluruh perubahan harga.
                        <br><br>
                        <b>Rumus:</b><br>
                        <code>
                            Total Price Before = Σ Harga Sebelum<br>
                            Total Price After = Σ Harga Sesudah<br>
                            Absolute Impact = Total After − Total Before<br>
                            Net Price Variance (%) = (Absolute Impact / Total Before) × 100
                        </code>
                        <br>
                        <i>Menjawab:</i><br>
                        <b>"Secara total, harga jual kita naik atau turun?"</b>

                        <br><br><hr>

                        <b>🔹 Layer 2 — By Price List</b><br>
                        Dampak perubahan harga dikelompokkan per Price List.
                        <br><br>
                        <b>Metode:</b>
                        <ul>
                            <li>Data Layer 3 di-aggregate</li>
                            <li>Σ impact per price list</li>
                        </ul>
                        <i>Menjawab:</i><br>
                        <b>"Price list mana yang paling berubah?"</b>

                        <br><br><hr>

                        <b>🔹 Layer 3 — By Item</b><br>
                        Detail perubahan harga per item (event-based).
                        <br><br>
                        <b>Metode:</b>
                        <ul>
                            <li>Satu baris = satu event perubahan harga</li>
                            <li>Harga lama diambil dari histori sebelumnya</li>
                            <li>Tanggal = valid_from (tanggal perubahan)</li>
                        </ul>
                        <b>Rumus:</b><br>
                        <code>
                            Impact = Harga Baru − Harga Lama<br>
                            Variance (%) = (Impact / Harga Lama) × 100
                        </code>
                        <br>
                        <i>Menjawab:</i><br>
                        <b>"Item apa saja yang harganya berubah dan seberapa besar?"</b>

                        <br><br><hr>

                        <b>Catatan Penting</b>
                        <ul>
                            <li>Impact bersifat <b>per unit</b>, bukan dikali qty</li>
                            <li>Report ini fokus ke <b>pricing decision</b>, bukan revenue</li>
                            <li>Item tanpa perubahan harga tidak ditampilkan</li>
                        </ul>

                    </div>
                `
            });
        });
    }
};
