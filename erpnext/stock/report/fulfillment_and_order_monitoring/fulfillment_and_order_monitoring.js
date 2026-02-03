// Copyright (c) 2025, Frappe Technologies Pvt. Ltd. and contributors
// For license information, please see license.txt
/* eslint-disable */

frappe.query_reports["Fulfillment And Order Monitoring"] = {
	"filters": [
		{
			"fieldname": "from_date",
			"label": "Dari Tanggal",
			"fieldtype": "Date",
			"default": "",
			"reqd": 0
		},
		{
			"fieldname": "to_date",
			"label": "Sampai Tanggal",
			"fieldtype": "Date",
			"default": "",
			"reqd": 0
		}

	]
};
