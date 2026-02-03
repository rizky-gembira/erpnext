frappe.query_reports["Unfulfilled Customer Requests"] = {
  filters: [
    {
      fieldname: "from_date",
      label: "From Date",
      fieldtype: "Date",
      default: frappe.datetime.month_start()
    },
    {
      fieldname: "to_date",
      label: "To Date",
      fieldtype: "Date",
      default: frappe.datetime.get_today()
    },
    {
      fieldname: "customer",
      label: "Customer",
      fieldtype: "Link",
      options: "Customer"
    },
    {
      fieldname: "group_by_customer",
      label: "Group by Customer",
      fieldtype: "Check"
    },
    {
      fieldname: "top_unfulfilled_items",
      label: "Top 20 Gagal Penuhi",
      fieldtype: "Check"
    }
  ]
};
