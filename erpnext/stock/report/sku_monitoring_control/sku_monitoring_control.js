// frappe.query_reports["SKU Monitoring Control"] = {
// 	filters: [
// 		{
// 			fieldname: "item_code",
// 			label: __("Item Code"),
// 			fieldtype: "Link",
// 			options: "Item",
// 			reqd: 0
// 		},
// 		{
// 			fieldname: "wilayah",
// 			label: __("Wilayah"),
// 			fieldtype: "Select",
// 			options: ["", "Grosir Gorontalo", "Retail Gorontalo", "Manado"],
// 			reqd: 0
// 		},
// 		{
// 			fieldname: "kuadran",
// 			label: __("Kuadran"),
// 			fieldtype: "Select",
// 			options: ["", "A", "B", "C", "C-", "D", "N"],
// 			reqd: 0
// 		}
// 	],

// 	formatter(value, row, column, data, default_formatter) {
// 		value = default_formatter(value, row, column, data);

// 		if (["custom_grosir_gorontalo", "custom_langganan_gorontalo", "custom_manado"].includes(column.fieldname) && value) {
// 			let color = "";
// 			switch (value) {
// 				case "A": color = "darkgreen"; break;
// 				case "B": color = "limegreen"; break;
// 				case "C": color = "gold"; break;
// 				case "D": color = "lightcoral"; break;
// 				case "N": color = "dodgerblue"; break;
// 			}
// 			value = `<span style="background:${color}; color:white; font-weight:600; padding:3px 8px; border-radius:6px;">${value}</span>`;
// 		}

// 		return value;
// 	}
// };


frappe.query_reports["SKU Monitoring Control"] = {
	filters: [
		{
			fieldname: "item_code",
			label: __("Item Code"),
			fieldtype: "Link",
			options: "Item",
			reqd: 0
		},
		{
			fieldname: "wilayah",
			label: __("Wilayah"),
			fieldtype: "Select",
			options: ["", "Gorontalo", "Manado"],
			reqd: 0
		},
		{
			fieldname: "kuadran",
			label: __("Kuadran"),
			fieldtype: "Select",
			options: (function() {
				const list = [""];

				const groups = {
					A: ["A","AA","AB","AC","AC-","AD"],
					B: ["B","BA","BB","BC","BD"],
					C: ["C","CA","C-A","CB","CC","C-C","CC-","C-C-","CD","C-D","CN"],
					D: ["D","DA","DB","DC","DC-","DD"],
					N: ["N","NC-","NN"]
				};

				Object.values(groups).forEach(arr => list.push(...arr));
				return list.join("\n");
			})(),
			reqd: 0
		},

		{
			fieldname: "show_summary",
			label: __("Tampilkan Kuadran per Warehouse"),
			fieldtype: "Check",
			default: 0
		}

	],

// 	formatter(value, row, column, data, default_formatter) {
// 		value = default_formatter(value, row, column, data);

// 		if (["custom_grosir_gorontalo", "custom_langganan_gorontalo", "kuadran_gorontalo", "custom_manado"].includes(column.fieldname) && value) {
// 			let color = "";
// 			switch (value) {
// 				case "A": color = "darkgreen"; break;
// 				case "B": color = "limegreen"; break;
// 				case "C": color = "gold"; break;
// 				case "D": color = "lightcoral"; break;
// 				case "DD": color = "lightcoral"; break;
// 				case "N": color = "dodgerblue"; break;
// 			}
// 			value = `<span style="background:${color}; color:white; font-weight:600; padding:3px 8px; border-radius:6px;">${value}</span>`;
// 		}

// 		return value;
// 	}
// };
	formatter(value, row, column, data, default_formatter) {
		value = default_formatter(value, row, column, data);

		const targetFields = [
			"custom_grosir_gorontalo",
			"custom_langganan_gorontalo",
			"kuadran_gorontalo",
			"custom_manado"
		];

		if (targetFields.includes(column.fieldname) && value) {
			let upper = String(value).toUpperCase();
			let color = "";

			// Special for N variations
			if (upper.startsWith("N")) {
				color = "dodgerblue";

			// Rule-based (ALL possible combos covered)
			} else if (upper.startsWith("A")) {
				color = "darkgreen";
			} else if (upper.startsWith("B")) {
				color = "limegreen";
			} else if (upper.startsWith("C")) {
				color = "gold";
			} else if (upper.startsWith("D")) {
				color = "lightcoral";
			}

			value = `<span style="
				background:${color};
				color:white;
				font-weight:600;
				padding:3px 8px;
				border-radius:6px;
			">${value}</span>`;
		}

		return value;
	}
	};