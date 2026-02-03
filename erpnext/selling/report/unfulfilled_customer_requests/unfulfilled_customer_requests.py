import frappe

def execute(filters=None):
    if filters.get("group_by_customer"):
        columns, data = group_by_customer(filters)
        # summary = get_report_summary(filters)
        return columns, data, None, None, None

    elif filters.get("top_unfulfilled_items"):
        columns, data = top_unfulfilled_items(filters)
        # summary = get_report_summary(filters)
        return columns, data, None, None, None

    else:
        columns = get_columns()
        data = get_data(filters)
        summary = get_report_summary(filters)
        return columns, data, None, None, summary

def get_columns():
    return [
        {"label": "Tanggal", "fieldname": "date", "fieldtype": "Date", "width": 100},
        {"label": "Customer", "fieldname": "customer", "fieldtype": "Link", "options": "Customer", "width": 100},
        {"label": "Customer Name", "fieldname": "customer_name", "fieldtype": "Data", "width": 180},
        {"label": "Item", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 120},
        {"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 150},
        {"label": "Kategori", "fieldname": "item_group", "fieldtype": "Link", "options": "Item Group", "width": 120},
        {"label": "Qty Diminta", "fieldname": "qty", "fieldtype": "Float", "width": 100},
        {"label": "Qty Terpenuhi", "fieldname": "invoiced_qty", "fieldtype": "Float", "width": 100},
        {"label": "UOM", "fieldname": "uom", "fieldtype": "Data", "width": 70},
        {"label": "Rate", "fieldname": "rate", "fieldtype": "Currency", "width": 100},
        {"label": "Total Amount", "fieldname": "total_amount", "fieldtype": "Currency", "width": 120},
        {"label": "Lost Sales", "fieldname": "lost_sales", "fieldtype": "Currency", "width": 120},
        {"label": "Status", "fieldname": "status", "fieldtype": "Data", "width": 180},
        {"label": "Stok Saat Itu", "fieldname": "available_qty", "fieldtype": "Float", "width": 100},
        {"label": "Sales Order", "fieldname": "sales_order", "fieldtype": "Link", "options": "Sales Order", "width": 150},
        {"label": "Customer Request Item", "fieldname": "customer_request_item", "fieldtype": "Link", "options": "Customer Request Item", "width": 180},
    ]

# def get_data(filters):
#     conditions = ""
#     if filters.get("from_date"):
#         conditions += f" AND cri.date >= '{filters.get('from_date')}'"
#     if filters.get("to_date"):
#         conditions += f" AND cri.date <= '{filters.get('to_date')}'"
#     if filters.get("customer"):
#         conditions += f" AND cri.customer = '{filters.get('customer')}'"

#     query = f"""
#         SELECT 
#             cri.date,
#             cri.customer,
#             cri.customer_name,
#             d.item_code,
#             d.item_name,
#             d.item_group,
#             d.qty,
#             d.uom,

#             COALESCE(soi.rate, ip.price_list_rate) AS rate,
#             d.qty * COALESCE(soi.rate, ip.price_list_rate) AS total_amount,

#             CASE
#                 WHEN so.name IS NULL THEN d.qty * COALESCE(ip.price_list_rate, 0)
#                 WHEN soi.qty < d.qty THEN (d.qty - soi.qty) * COALESCE(soi.rate, ip.price_list_rate)
#                 WHEN bin.actual_qty < d.qty THEN (d.qty - bin.actual_qty) * COALESCE(soi.rate, ip.price_list_rate)
#                 ELSE 0
#             END AS lost_sales,

#             bin.actual_qty AS available_qty,
#             soi.warehouse,
#             so.name AS sales_order,
#             cri.name AS customer_request_item,

#             CASE
#                 WHEN so.name IS NULL THEN '❌ Tidak Ada Sales Order'
#                 WHEN soi.qty < d.qty THEN '⚠️ Qty Tidak Cukup di SO'
#                 WHEN bin.actual_qty < d.qty THEN '⚠️ Stok Gudang Tidak Cukup'
#                 ELSE '✅ Dipenuhi'
#             END AS status

#         FROM 
#             `tabCustomer Request Item Detail` d
#         INNER JOIN `tabCustomer Request Item` cri ON d.parent = cri.name
#         LEFT JOIN `tabSales Order` so ON so.custom_demand_doc = cri.name AND so.docstatus = 1
#         LEFT JOIN `tabSales Order Item` soi ON soi.parent = so.name AND soi.item_code = d.item_code
#         LEFT JOIN `tabBin` bin ON bin.item_code = d.item_code AND bin.warehouse = soi.warehouse
#         LEFT JOIN `tabItem Price` ip ON ip.item_code = d.item_code AND ip.price_list = 'Grosir Gorontalo'

#         WHERE cri.docstatus = 1 {conditions}
#         ORDER BY cri.date DESC
#     """

#     return frappe.db.sql(query, as_dict=True)
def get_data(filters):
    conditions = ""
    if filters.get("from_date"):
        conditions += f" AND cri.date >= '{filters.get('from_date')}'"
    if filters.get("to_date"):
        conditions += f" AND cri.date <= '{filters.get('to_date')}'"
    if filters.get("customer"):
        conditions += f" AND cri.customer = '{filters.get('customer')}'"

    query = f"""
        SELECT 
            cri.date,
            cri.customer,
            cri.customer_name,
            d.item_code,
            d.item_name,
            d.item_group,
            d.qty,
            d.uom,

            COALESCE(soi.rate, ip.price_list_rate) AS rate,
            d.qty * COALESCE(soi.rate, ip.price_list_rate) AS total_amount,

            CASE
                WHEN so.name IS NULL THEN d.qty * COALESCE(ip.price_list_rate, 0)
                WHEN soi.qty < d.qty THEN (d.qty - soi.qty) * COALESCE(soi.rate, ip.price_list_rate)
                WHEN bin.actual_qty < d.qty THEN (d.qty - bin.actual_qty) * COALESCE(soi.rate, ip.price_list_rate)
                ELSE 0
            END AS lost_sales,

            bin.actual_qty AS available_qty,
            soi.warehouse,
            so.name AS sales_order,
            cri.name AS customer_request_item,

            CASE
                WHEN so.name IS NULL THEN '❌ Tidak Ada Sales Order'
                WHEN soi.qty < d.qty THEN '⚠️ Qty Tidak Cukup di SO'
                WHEN bin.actual_qty < d.qty THEN '⚠️ Stok Gudang Tidak Cukup'
                ELSE '✅ Dipenuhi'
            END AS status

        FROM 
            `tabCustomer Request Item Detail` d
        INNER JOIN `tabCustomer Request Item` cri ON d.parent = cri.name
        LEFT JOIN `tabSales Order` so ON so.custom_demand_doc = cri.name AND so.docstatus = 1
        LEFT JOIN `tabSales Order Item` soi ON soi.parent = so.name AND soi.item_code = d.item_code
        LEFT JOIN `tabBin` bin ON bin.item_code = d.item_code AND bin.warehouse = soi.warehouse
        LEFT JOIN `tabItem Price` ip ON ip.item_code = d.item_code AND ip.price_list = 'Grosir Gorontalo'

        WHERE cri.docstatus = 1 {conditions}
        ORDER BY cri.date DESC
    """

    return frappe.db.sql(query, as_dict=True)




def detail_view(filters):
    return get_columns(), get_data(filters)

def group_by_customer(filters):
    data = detail_view(filters)[1]

    summary = {}
    for row in data:
        cust = row["customer"]
        cust_name = row["customer_name"]
        lost_sales = row.get("lost_sales") or 0

        if cust not in summary:
            summary[cust] = {
                "customer": cust,
                "customer_name": cust_name,
                "total": 0,
                "fulfilled": 0,
                "lost_sales": 0
            }

        summary[cust]["total"] += 1
        summary[cust]["lost_sales"] += lost_sales
        if row["status"] == "✅ Dipenuhi":
            summary[cust]["fulfilled"] += 1

    columns = [
        {"label": "Customer", "fieldname": "customer", "fieldtype": "Link", "options": "Customer", "width": 100},
        {"label": "Customer Name", "fieldname": "customer_name", "fieldtype": "Data", "width": 180},
        {"label": "Total Request", "fieldname": "total", "fieldtype": "Int"},
        {"label": "Fulfilled", "fieldname": "fulfilled", "fieldtype": "Int"},
        {"label": "Fulfillment Rate", "fieldname": "rate", "fieldtype": "Percent"},
        {"label": "Fulfillment Bar", "fieldname": "fulfilled_bar", "fieldtype": "HTML", "width": 220},
        {"label": "Potensi Lost Sales", "fieldname": "lost_sales", "fieldtype": "Currency", "width": 150},
    ]

    result = []
    for val in summary.values():
        rate = (val["fulfilled"] / val["total"] * 100) if val["total"] else 0
        progress_bar = get_progress_bar(rate)
        result.append({
            "customer": val["customer"],
            "customer_name": val["customer_name"],
            "total": val["total"],
            "fulfilled": val["fulfilled"],
            "rate": round(rate, 1),
            "fulfilled_bar": progress_bar,
            "lost_sales": round(val["lost_sales"], 2)
        })

    # Urutkan by potensi lost sales tertinggi
    result.sort(key=lambda x: x["lost_sales"], reverse=True)

    return columns, result



def top_unfulfilled_items(filters):
    data = detail_view(filters)[1]

    count = {}
    customers = {}

    for row in data:
        if row["status"] != "✅ Dipenuhi":
            key = (row["item_code"], row["item_name"])
            count.setdefault(key, 0)
            customers.setdefault(key, set())

            count[key] += 1
            customers[key].add(row["customer_name"] or row["customer"])

    # Ambil top 20 berdasarkan jumlah kegagalan
    sorted_items = sorted(count.items(), key=lambda x: x[1], reverse=True)[:20]

    columns = [
        {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 100},
        {"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 250},
        {"label": "Total Gagal Penuhi", "fieldname": "fail_count", "fieldtype": "Int"},
        {"label": "Customer Terkait", "fieldname": "customers", "fieldtype": "Data", "width": 300},
    ]

    result = []
    for (item_code, item_name), fail_count in sorted_items:
        customer_list = ", ".join(sorted(customers[(item_code, item_name)]))
        result.append({
            "item_code": item_code,
            "item_name": item_name,
            "fail_count": fail_count,
            "customers": customer_list
        })

    return columns, result

def get_report_summary(filters):
    data = detail_view(filters)[1]
    total = len(data)
    fulfilled = sum(1 for r in data if r["status"] == "✅ Dipenuhi")
    not_fulfilled = total - fulfilled

    return [
        {"label": "Total Permintaan", "value": total, "indicator": "blue"},
        {"label": "Dipenuhi", "value": fulfilled, "indicator": "green"},
        {"label": "Tidak Dipenuhi", "value": not_fulfilled, "indicator": "red"},
        {"label": "Fulfillment Rate", "value": f"{(fulfilled / total * 100):.1f}%", "indicator": "orange"},
    ]


# def get_progress_bar(percentage):
#     if percentage >= 100:
#         color = "bg-success"
#     elif percentage >= 75:
#         color = "bg-warning"
#     else:
#         color = "bg-danger"

#     return f"""
#         <div class="progress" style="height: 16px;">
#             <div class="progress-bar {color}" role="progressbar"
#                 style="width: {percentage}%; font-size: 12px;" aria-valuenow="{percentage}" aria-valuemin="0" aria-valuemax="100">
#                 {percentage}%
#             </div>
#         </div>
#     """
def get_progress_bar(percentage):
    if percentage >= 100:
        color = "bg-success"
    elif percentage >= 75:
        color = "bg-warning"
    else:
        color = "bg-danger"

    display_value = f"{percentage:.2f}"  # hanya 2 angka di belakang koma

    return f"""
        <div class="progress" style="height: 16px;">
            <div class="progress-bar {color}" role="progressbar"
                style="width: {percentage}%; font-size: 12px;" aria-valuenow="{display_value}" aria-valuemin="0" aria-valuemax="100">
                {display_value}%
            </div>
        </div>
    """
