
// frappe.query_reports["Leaderboard Report"] = {
//     filters: [
//         {
//             fieldname: "from_date",
//             label: __("From Date"),
//             fieldtype: "Date"
//         },
//         {
//             fieldname: "to_date",
//             label: __("To Date"),
//             fieldtype: "Date"
//         },
//         {
//             fieldname: "supplier",
//             label: __("Supplier"),
//             fieldtype: "Link",
//             options: "Supplier"
//         },
//         {
//             fieldname: "show_top_item",
//             label: __("Show Top Item"),
//             fieldtype: "Check",
//             default: 0
//         },
//         {
//             fieldname: "show_high_dependency",
//             label: __("Supplier Dependency Ratio"),
//             fieldtype: "Check",
//             default: 0
//         }
//     ],

//     onload: function(report) {
//         report.page.add_inner_button("ℹ️ Info", function() {
//             frappe.msgprint({
//                 title: __("Leaderboard Report – Penjelasan"),
//                 indicator: "blue",
//                 message: `
//                 <div style="line-height:1.7;">

//                 <b>📊 MODE 1 — Supplier Leaderboard</b><br>
//                 Menampilkan peringkat supplier berdasarkan aktivitas pembelian melalui <b>Purchase Receipt</b>
//                 dalam periode yang dipilih.

//                 <ul>
//                     <li><b>Total SKU</b><br>
//                         Jumlah <i>jenis item unik</i> yang pernah diterima dari supplier tersebut.
//                         Duplicate item tidak dihitung.</li>

//                     <li><b>Total Purchase Receipt</b><br>
//                         Jumlah dokumen Purchase Receipt yang dibuat untuk supplier tersebut.</li>

//                     <li><b>Total Purchase Amount</b><br>
//                         Total nilai pembelian aktual yang sudah diterima (bukan PO, bukan draft).</li>
//                 </ul>

//                 <i>Mode ini digunakan untuk melihat supplier mana yang paling aktif dan signifikan secara nilai.</i>

//                 <hr>

//                 <b>📦 MODE 2 — Item View (Show Top Item)</b><br>
//                 Menampilkan detail item yang dibeli dari supplier berdasarkan Purchase Receipt.

//                 <ul>
//                     <li><b>Total Qty & UOM</b><br>
//                         Kuantitas item sesuai satuan masing-masing.
//                         Data ini <b>tidak digunakan untuk perbandingan lintas item</b>.</li>

//                     <li><b>Total Item Value</b><br>
//                         Total nilai pembelian item tersebut dalam periode report.</li>
//                 </ul>

//                 <i>Mode ini digunakan untuk mengetahui item apa saja yang paling sering atau paling besar nilainya dibeli.</i>

//                 <hr>

//                 <b>🧠 MODE 3 — Supplier Dependency Analysis</b><br>
//                 Menganalisis tingkat ketergantungan perusahaan terhadap supplier tertentu.

//                 <ul>
//                     <li><b>Dependency Ratio</b><br>
//                         Rasio antara jumlah SKU dengan jumlah Purchase Receipt:<br>
//                         <code>Total SKU / Total PR</code></li>

//                     <li><b>Interpretasi</b>
//                         <ul>
//                             <li><b>High</b> → Banyak SKU, transaksi sedikit (risiko ketergantungan)</li>
//                             <li><b>Medium</b> → Ketergantungan moderat</li>
//                             <li><b>Low</b> → Distribusi pembelian relatif sehat</li>
//                         </ul>
//                     </li>
//                 </ul>

//                 <i>Mode ini membantu mengidentifikasi supplier dengan risiko supply disruption.</i>

//                 </div>
//                 `
//             });
//         });
//     }
// };

frappe.query_reports["Leaderboard Report"] = {
    filters: [
        {
            fieldname: "from_date",
            label: __("From Date"),
            fieldtype: "Date"
        },
        {
            fieldname: "to_date",
            label: __("To Date"),
            fieldtype: "Date"
        },
        {
            fieldname: "supplier",
            label: __("Supplier"),
            fieldtype: "Link",
            options: "Supplier"
        },
        {
            fieldname: "risk_level",
            label: __("Risk Level"),
            fieldtype: "Select",
            options: ["", "Low", "Medium", "High"],
            depends_on: "eval: doc.show_high_dependency == 1"
        },
        {
            fieldname: "show_top_item",
            label: __("Show Top Item"),
            fieldtype: "Check",
            default: 0
        },
        {
            fieldname: "show_high_dependency",
            label: __("Supplier Dependency Ratio"),
            fieldtype: "Check",
            default: 0
        },
        {
            fieldname: "show_supplier_share",
            label: __("Supplier Share Contribution"),
            fieldtype: "Check",
            default: 0
        },
        {
            fieldname: "show_pareto_mode",
            label: __("Show Pareto Analysis"),
            fieldtype: "Check",
            default: 0
        }

    ],

formatter: function (value, row, column, data, default_formatter) {
    value = default_formatter(value, row, column, data);

    if (!data) {
        return value;
    }

    // ===============================
    // MODE 3 : Dependency Risk
    // ===============================
    if (column.fieldname === "risk_level") {
        if (data.risk_level === "High") {
            return `<span style="color:#d9534f;font-weight:bold;">${value}</span>`;
        }
        if (data.risk_level === "Medium") {
            return `<span style="color:#f0ad4e;font-weight:bold;">${value}</span>`;
        }
        if (data.risk_level === "Low") {
            return `<span style="color:#5cb85c;font-weight:bold;">${value}</span>`;
        }
    }

    // ===============================
    // MODE 4 : Share Contribution Risk
    // ===============================
    if (column.fieldname === "share_risk") {
        if (data.share_risk === "High Concentration") {
            return `<span style="color:#d9534f;font-weight:bold;">${value}</span>`;
        }
        if (data.share_risk === "Medium") {
            return `<span style="color:#f0ad4e;font-weight:bold;">${value}</span>`;
        }
        if (data.share_risk === "Healthy") {
            return `<span style="color:#5cb85c;font-weight:bold;">${value}</span>`;
        }
    }

    if (column.fieldname === "pareto_group" && data) {
        if (data.pareto_group === "YES") {
            return `<span style="color:#d9534f;font-weight:bold;">PARETO</span>`;
        }
        if (data.pareto_group === "NO") {
            return `<span style="color:#5cb85c;">NON-PARETO</span>`;
        }
    }

    return value;
},

onload: function(report) {
    report.page.add_inner_button("ℹ️ Info", function() {
        frappe.msgprint({
            title: __("Leaderboard Report – Penjelasan"),
            indicator: "blue",
            message: `
            <div style="line-height:1.7; font-size:13px;">

            <b>📊 MODE 1 — Supplier Leaderboard</b><br>
            Menampilkan peringkat supplier berdasarkan aktivitas pembelian melalui
            <b>Purchase Receipt</b> dalam periode yang dipilih.

            <ul>
                <li><b>Total SKU</b><br>
                    Jumlah <i>jenis item unik</i> yang pernah diterima dari supplier tersebut.
                    Item yang sama tidak dihitung dua kali.</li>

                <li><b>Total Purchase Receipt</b><br>
                    Jumlah dokumen Purchase Receipt yang dibuat untuk supplier tersebut.</li>

                <li><b>Total Purchase Amount</b><br>
                    Total nilai pembelian aktual yang sudah diterima
                    (<b>bukan PO</b>, <b>bukan draft</b>).</li>
            </ul>

            <i>Digunakan untuk melihat supplier mana yang paling aktif dan signifikan secara nilai.</i>

            <hr>

            <b>📦 MODE 2 — Item View (Show Top Item)</b><br>
            Menampilkan detail item yang dibeli dari supplier berdasarkan Purchase Receipt.

            <ul>
                <li><b>Total Qty & UOM</b><br>
                    Kuantitas item sesuai satuan masing-masing.
                    Data ini <b>tidak digunakan untuk perbandingan lintas item</b>.</li>

                <li><b>Total Item Value</b><br>
                    Total nilai pembelian item tersebut dalam periode report.</li>
            </ul>

            <i>Digunakan untuk mengetahui item apa saja yang paling sering atau paling besar nilainya dibeli.</i>

            <hr>

            <b>🧠 MODE 3 — Supplier Dependency Analysis</b><br>
            Menganalisis tingkat ketergantungan operasional perusahaan terhadap supplier tertentu.

            <ul>
                <li><b>Dependency Ratio</b><br>
                    Rasio antara jumlah SKU dengan jumlah Purchase Receipt:<br>
                    <code>Total SKU / Total PR</code></li>

                <li><b>Interpretasi</b>
                    <ul>
                        <li><b>High</b> → Banyak SKU, transaksi sedikit (risiko ketergantungan)</li>
                        <li><b>Medium</b> → Ketergantungan moderat</li>
                        <li><b>Low</b> → Distribusi pembelian relatif sehat</li>
                    </ul>
                </li>
            </ul>

            <b>📌 Contoh Nyata (Tanpa Istilah Teknis)</b>
            <div style="margin-left:12px;">
                <b>Supplier A</b><br>
                Total SKU: 20 | Total PR: 4 → Ratio = <b>5 (High)</b><br>
                ➜ Dalam 1 PR ada banyak jenis item.<br>
                ➜ Jika supplier bermasalah, <b>banyak item terdampak sekaligus</b>.
                <br><br>
                <b>Supplier B</b><br>
                Total SKU: 20 | Total PR: 15 → Ratio = <b>1.33 (Low)</b><br>
                ➜ Item tersebar di banyak transaksi.<br>
                ➜ Risiko gangguan lebih kecil dan lokal.
            </div>

            <i>Mode ini membantu mengidentifikasi risiko supply disruption.</i>

            <hr>

            <b>💰 MODE 4 — Supplier Share Contribution</b><br>
            Menunjukkan seberapa besar porsi nilai pembelian perusahaan
            yang bergantung pada masing-masing supplier.

            <ul>
                <li><b>Purchase Share (%)</b><br>
                    Kontribusi nilai pembelian supplier terhadap total pembelian perusahaan.</li>

                <li><b>Interpretasi</b>
                    <ul>
                        <li><b>High Concentration (≥ 40%)</b> → Risiko konsentrasi tinggi</li>
                        <li><b>Medium (20–39%)</b> → Masih aman, perlu monitoring</li>
                        <li><b>Healthy (&lt; 20%)</b> → Distribusi pembelian sehat</li>
                    </ul>
                </li>
            </ul>

            <i>Digunakan untuk melihat risiko konsentrasi cashflow ke supplier tertentu.</i>

            <hr>

            <b>📐 MODE 5 — Supplier Pareto Analysis (80/20)</b><br>
            Mengidentifikasi supplier yang masuk kategori
            <b>“sedikit supplier yang menyumbang sebagian besar nilai pembelian”</b>.

            <ul>
                <li><b>Konsep Pareto (80/20)</b><br>
                    Sekitar <b>20% supplier</b> biasanya menyumbang hingga <b>80% total nilai pembelian</b>.</li>

                <li><b>Cumulative Share (%)</b><br>
                    Akumulasi persentase nilai pembelian dari supplier terbesar ke terkecil.</li>

                <li><b>Pareto Group</b>
                    <ul>
                        <li><b>PARETO</b> → Supplier masuk kelompok penyumbang utama (≤ 80%)</li>
                        <li><b>NON-PARETO</b> → Supplier pendukung / long tail</li>
                    </ul>
                </li>
            </ul>

            <b>📌 Interpretasi Manajerial:</b>
            <ul>
                <li>Supplier <b>PARETO</b> → Kritis secara finansial, perlu perhatian khusus</li>
                <li>Supplier <b>NON-PARETO</b> → Volume kecil, fleksibel untuk alternatif</li>
            </ul>

            <i>Mode ini membantu fokus pengendalian risiko dan negosiasi pada supplier yang paling berdampak.</i>

            </div>
            `
        });
    });
}

};