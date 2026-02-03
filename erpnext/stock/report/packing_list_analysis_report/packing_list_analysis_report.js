frappe.query_reports["Packing List Analysis Report"] = {
    "filters": [
        {
            "fieldname": "nomor_packing_list",
            "label": __("Nomor Packing List"),
            "fieldtype": "Link",
            "options": "Packing List"
        },
        {
            "fieldname": "supplier",
            "label": __("Supplier"),
            "fieldtype": "Link",
            "options": "Supplier"
        },
        {
            "fieldname": "expedisi",
            "label": __("Ekspedisi"),
            "fieldtype": "Link",
            "options": "Ekspedisi"
        },
        {
            "fieldname": "kapal",
            "label": __("Kapal"),
            "fieldtype": "Link",
            "options": "Kapal"
        },
        {
            "fieldname": "from_date",
            "label": __("Dari Tanggal"),
            "fieldtype": "Date"
        },
        {
            "fieldname": "to_date",
            "label": __("Sampai Tanggal"),
            "fieldtype": "Date"
        }
    ],

    formatter: function(value, row, column, data, default_formatter) {
		value = default_formatter(value, row, column, data);

		if (column.fieldname === "status_harga_jual" && data) {
			let status = (data.status_harga_jual || "").toLowerCase();
			let styles = "padding: 2px 5px; border-radius: 4px; font-weight: bold;";

			if (status.includes("belum ubah")) {
				value = `<span style="background-color: #ffcccc; ${styles}">${value}</span>`;
			} else if (status.includes("sudah ubah")) {
				value = `<span style="background-color: #ccffcc; ${styles}">${value}</span>`;
			} else if (status.includes("tidak ada perubahan")) {
				value = `<span style="background-color: #e0e0e0; ${styles}">${value}</span>`;
			}
		}

		return value;
	}

};
