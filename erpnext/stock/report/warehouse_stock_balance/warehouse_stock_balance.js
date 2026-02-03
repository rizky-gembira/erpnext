frappe.query_reports["Warehouse Stock Balance"] = {
	filters: [
		{
			fieldname: "company",
			label: __("Company"),
			fieldtype: "Link",
			options: "Company",
			reqd: 1,
			default: frappe.defaults.get_user_default("Company"),
		},
		{
			fieldname: "from_date",
			label: __("From Date"),
			fieldtype: "Date",
			default: frappe.datetime.add_days(frappe.datetime.get_today(), -7),
		},
		{
			fieldname: "to_date",
			label: __("To Date"),
			fieldtype: "Date",
			default: frappe.datetime.get_today(),
		},
		{
			fieldname: "group_by_area",
			label: __("Group by Area"),
			fieldtype: "Check",
			default: 0,
		},
		// {
		// 	fieldname: "show_disabled_warehouses",
		// 	label: __("Show Disabled Warehouses"),
		// 	fieldtype: "Check",
		// 	default: 0,
		// },
	],
	initial_depth: 3,
	tree: true,
	parent_field: "parent_warehouse",
	name_field: "warehouse",
};
