// frappe.query_reports["Stock Turnover vs Sales Velocity"] = {
//   "filters": [
//     {
//       "fieldname": "area",
//       "label": "Area",
//       "fieldtype": "Select",
//       "options": [
//         "Gorontalo",
//         "Manado",
//         "Makassar"
//       ],
//       "default": "Gorontalo",
//       "reqd": 1
//     },
//     {
//       "fieldname": "from_date",
//       "label": "From Date",
//       "fieldtype": "Date",
//       "default": frappe.datetime.add_months(frappe.datetime.get_today(), -1),
//       "reqd": 1
//     },
//     {
//       "fieldname": "to_date",
//       "label": "To Date",
//       "fieldtype": "Date",
//       "default": frappe.datetime.get_today(),
//       "reqd": 1
//     },
//     {
//       "fieldname": "item_code",
//       "label": "Item Code",
//       "fieldtype": "Link",
//       "options": "Item"
//     }
//   ]
// };
frappe.query_reports["Stock Turnover vs Sales Velocity"] = {
  "filters": [
    {
      "fieldname": "area",
      "label": "Area",
      "fieldtype": "Select",
      "options": ["Gorontalo", "Manado", "Makassar"],
      "default": "Gorontalo",
      "reqd": 1
    },
    {
      "fieldname": "from_date",
      "label": "From Date",
      "fieldtype": "Date",
      "default": frappe.datetime.add_months(frappe.datetime.get_today(), -1),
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
      "fieldname": "item_code",
      "label": "Item Code",
      "fieldtype": "Link",
      "options": "Item"
    }
  ],

  onload: function(report) {
    // Tambahkan tombol info
    report.page.add_inner_button("ℹ️ Info", function() {
      frappe.msgprint({
        title: __("Penjelasan Metrik"),
        indicator: "blue",
        message: `
          <div style="line-height:1.6;">
            <b>DC Stock</b><br>
            Jumlah stok barang yang tersedia di warehouse distribusi (Distribution Center). 
            Data ini diambil dari <code>tabBin.actual_qty</code> untuk warehouse yang diawali dengan "%DC%".

            <br><br>
            <b>Store Sales Qty</b><br>
            Jumlah barang yang terjual di masing-masing toko selama periode yang dipilih, 
            berdasarkan data <code>Sales Invoice</code>.

            <br><br>
            <b>Avg Inventory</b><br>
            Rata-rata persediaan barang selama periode berjalan, dihitung dengan rumus:<br>
            <code>(DC Stock + Total Sold) / 2</code>

            <br><br>
            <b>Turnover Ratio</b><br>
            Mengukur seberapa cepat stok terjual selama periode tersebut:<br>
            <code>Total Sold / Avg Inventory</code>

            <br><br>
            <b>Days to Sell</b><br>
            Mengukur estimasi waktu (dalam hari) untuk menjual seluruh stok, dihitung berdasarkan durasi periode report:<br>
            <code>(Total Hari Dalam Periode) / Turnover Ratio</code>

            <br><br>
            <b>Interpretasi:</b><br>
            - <i>Turnover Ratio</i> tinggi → barang cepat terjual / perputaran cepat.<br>
            - <i>Days to Sell</i> tinggi → barang lambat terjual / stok terlalu besar.<br>
          </div>
        `
      });
    });
  }
};
