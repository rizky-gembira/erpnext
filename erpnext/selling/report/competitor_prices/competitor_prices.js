// Copyright (c) 2025, Frappe Technologies Pvt. Ltd. and contributors
// For license information, please see license.txt
/* eslint-disable */
// frappe.query_reports["Competitor Prices"] = {
//   "filters": [
//     {
//       fieldname: "from_date",
//       label: __("From Date"),
//       fieldtype: "Date",
//       default: frappe.datetime.add_days(frappe.datetime.get_today(), -30),
//       reqd: 1
//     },
//     {
//       fieldname: "to_date",
//       label: __("To Date"),
//       fieldtype: "Date",
//       default: frappe.datetime.get_today(),
//       reqd: 1
//     },
//     {
//       fieldname: "area",
//       label: __("Area"),
//       fieldtype: "Select",
//       options: "\nGorontalo\nManado\nMakassar\nBitung",
//       reqd: 1
//     },
// 	{
//     "fieldname": "price_list_acuan",
//     "label": "Harga Acuan",
//     "fieldtype": "Link",
//     "options": "Price List",
//     "default": "Umum Gorontalo",
//     "reqd": 1
// 	}
//   ]
// }

// ------------------ Ikky  V1 ----------------------

// frappe.query_reports["Competitor Prices"] = {
//   "filters": [
//     {
//       fieldname: "area",
//       label: __("Area"),
//       fieldtype: "Select",
//       options: "\nGORONTALO\nMANADO\nBITUNG\nMAKASSAR",
//       reqd: 1
//     }
//   ]
// }


// ------------------ Ikky  V2 ----------------------

// frappe.query_reports["Competitor Prices"] = {
//   filters: [
//     {
//       fieldname: "area",
//       label: __("Area"),
//       fieldtype: "Select",
//       options: "\nGORONTALO\nMANADO\nBITUNG\nMAKASSAR",
//       reqd: 1
//     },
//     {
//       fieldname: "comparation_mode",
//       label: __("Komparasi Harga"),
//       fieldtype: "Check",
//       default: 0
//     },
//     {
//       fieldname: "comparation_with",
//       label: __("Harga Komparasi"),
//       fieldtype: "Select",
//       options: "\nUmum\nLangganan\nGrosir",
//       depends_on: "eval:doc.comparation_mode==1"
//     },
//     {
//       fieldname: "competitor",
//       label: __("Kompetitor"),
//       fieldtype: "MultiSelectList",
//       options: "Competitor",
//       depends_on: "eval:doc.comparation_mode==1",
//       get_data: function(txt) {
//         return frappe.db.get_link_options("Competitor", txt);
//       }
//     }
//   ]
// }

// ------------------ Ikky  Latest ----------------------

frappe.query_reports["Competitor Prices"] = {
  filters: [
    {
      fieldname: "area",
      label: __("Area"),
      fieldtype: "Select",
      options: "\nGORONTALO\nMANADO\nBITUNG\nMAKASSAR",
      reqd: 1
    },
    {
      fieldname: "comparation_mode",
      label: __("Komparasi Harga"),
      fieldtype: "Check",
      default: 0
    },
    {
      fieldname: "comparation_with",
      label: __("Harga Komparasi"),
      fieldtype: "Select",
      options: "\nUmum\nLangganan\nGrosir",
      depends_on: "eval:doc.comparation_mode==1"
    },
    {
      fieldname: "competitor",
      label: __("Kompetitor"),
      fieldtype: "MultiSelectList",
      options: "Competitor",
      depends_on: "eval:doc.comparation_mode==1",
      get_data: function(txt) {
        return frappe.db.get_link_options("Competitor", txt);
      }
    }
  ]
}
