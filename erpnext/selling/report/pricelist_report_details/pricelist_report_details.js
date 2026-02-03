frappe.query_reports["Pricelist Report Details"] = {
	"filters": [
		{
			fieldname: "item_code",
			label: __("Item Code"),
			fieldtype: "Data",
			width: "150px"
		},
		{
			fieldname: "item_name",
			label: __("Item Name"),
			fieldtype: "Data",
			width: "200px"
		},
		{
			fieldname: "wilayah",
			label: __("Wilayah"),
			fieldtype: "Select",
			options: [
				"",
				"Gorontalo",
				"Tilamuta",
				"Marisa",
				"Manado",
				"Bitung",
				"Makassar"
			],
			default: "Gorontalo",
			description: __("Tampilkan harga berdasarkan wilayah (contoh: Grosir Gorontalo, Umum Gorontalo, dll.)")
		}
	]
};
