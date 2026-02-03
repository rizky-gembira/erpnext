// frappe.query_reports["Purchase Summary Analytic"] = {
//     filters: [
//         {
//             fieldname: "from_date",
//             label: __("From Date"),
//             fieldtype: "Date",
//             default: frappe.datetime.add_months(frappe.datetime.get_today(), -3),
//         },
//         {
//             fieldname: "to_date",
//             label: __("To Date"),
//             fieldtype: "Date",
//             default: frappe.datetime.get_today(),
//         },
//         {
//             fieldname: "month",
//             label: __("Month"),
//             fieldtype: "Select",
//             options: [
//                 "",
//                 "January",
//                 "February",
//                 "March",
//                 "April",
//                 "May",
//                 "June",
//                 "July",
//                 "August",
//                 "September",
//                 "October",
//                 "November",
//                 "December",
//             ],
//         },
//         {
//             fieldname: "year",
//             label: __("Year"),
//             fieldtype: "Int",
//             default: new Date().getFullYear(),
//         },
//         {
//             fieldname: "owner",
//             label: __("Owner / User"),
//             fieldtype: "Link",
//             options: "User",
//         },
//         {
//             fieldname: "supplier",
//             label: __("Supplier"),
//             fieldtype: "Link",
//             options: "Supplier",
//         },
//         {
//             fieldname: "group_by",
//             label: __("Group By"),
//             fieldtype: "Select",
//             options: ["Owner", "Supplier", "Month"],
//             default: "Owner",
//         },
//         {
//             fieldname: "advanced_metrics",
//             label: __("Advanced Metrics"),
//             fieldtype: "Check",
//             default: 0,
//         },
//     ],
// };

// frappe.query_reports["Purchase Summary Analytic"] = {
//     "filters": [
//         {
//             "fieldname": "from_date",
//             "label": "From Date",
//             "fieldtype": "Date",
//             "default": frappe.datetime.add_months(frappe.datetime.get_today(), -1),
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
//             "fieldname": "month",
//             "label": "Month (Required By)",
//             "fieldtype": "Select",
//             "options": ["", "1","2","3","4","5","6","7","8","9","10","11","12"]
//         },
//         {
//             "fieldname": "owner",
//             "label": "Owner",
//             "fieldtype": "Link",
//             "options": "User"
//         },
//         {
//             "fieldname": "supplier",
//             "label": "Supplier",
//             "fieldtype": "Link",
//             "options": "Supplier"
//         },
//         {
//             "fieldname": "show_advanced_metrics",
//             "label": "Show Advanced Metrics",
//             "fieldtype": "Check"
//         }
//     ]
// }


// frappe.query_reports["Purchase Summary Analytic"] = {
//     "filters": [
//         {
//             "fieldname": "from_date",
//             "label": "From Date",
//             "fieldtype": "Date",
//             "default": frappe.datetime.add_months(frappe.datetime.get_today(), -1),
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
//             "fieldname": "month",
//             "label": "Month (Required By)",
//             "fieldtype": "Select",
//             "options": [
//                 "",
//                 "1 - January",
//                 "2 - February",
//                 "3 - March",
//                 "4 - April",
//                 "5 - May",
//                 "6 - June",
//                 "7 - July",
//                 "8 - August",
//                 "9 - September",
//                 "10 - October",
//                 "11 - November",
//                 "12 - December"
//             ]
//         },
//         {
//             "fieldname": "owner",
//             "label": "Owner",
//             "fieldtype": "Link",
//             "options": "User"
//         },
//         {
//             "fieldname": "supplier",
//             "label": "Supplier",
//             "fieldtype": "Link",
//             "options": "Supplier"
//         },
//         {
//             "fieldname": "show_advanced_metrics",
//             "label": "Show Advanced Metrics",
//             "fieldtype": "Check"
//         }
//     ]
// }

frappe.query_reports["Purchase Summary Analytic"] = {
    "filters": [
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
            "fieldname": "month",
            "label": "Month (Required By)",
            "fieldtype": "Select",
            "options": [
                "",
                "1 - January",
                "2 - February",
                "3 - March",
                "4 - April",
                "5 - May",
                "6 - June",
                "7 - July",
                "8 - August",
                "9 - September",
                "10 - October",
                "11 - November",
                "12 - December"
            ]
        },
        {
            "fieldname": "owner",
            "label": "Owner",
            "fieldtype": "Link",
            "options": "User"
        },
        {
            "fieldname": "supplier",
            "label": "Supplier",
            "fieldtype": "Link",
            "options": "Supplier"
        },
        {
            "fieldname": "show_advanced_metrics",
            "label": "Show Advanced Metrics",
            "fieldtype": "Check"
        }
    ],
};
