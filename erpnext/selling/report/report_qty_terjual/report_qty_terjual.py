# import frappe

# def execute(filters=None):
#     filters = filters or {}

#     columns = [
#         {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 120},
#         {"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 250},
#         {"label": "Total Quantity Sold", "fieldname": "total_qty", "width": 150},
#         {"label": "Stock UOM", "fieldname": "stock_uom", "fieldtype": "Link", "options": "UOM", "width": 100},
#     ]

#     start_date = filters.get("from_date")
#     end_date = filters.get("to_date")
#     cost_center = filters.get("cost_center")
#     item_code = filters.get("item_code")
#     group_by_store = filters.get("group_by_store")
#     khusus_member = filters.get("khusus_member")

#     conditions = []
#     params = {}

#     conditions.append("si.posting_date BETWEEN %(from_date)s AND %(to_date)s")
#     params.update({
#         "from_date": start_date,
#         "to_date": end_date
#     })

#     if cost_center:
#         conditions.append("si.cost_center = %(cost_center)s")
#         params["cost_center"] = cost_center

#     if khusus_member:
#         conditions.append("sii.item_code = %(member_item)s")
#         params["member_item"] = "10020275"

#     elif item_code:
#         conditions.append("sii.item_code = %(item_code)s")
#         params["item_code"] = item_code

#     if group_by_store and not (item_code or khusus_member):
#         frappe.throw("Silakan pilih Item Code atau aktifkan Khusus Member terlebih dahulu")

#     select_fields = [
#         "it.item_code",
#         "it.item_name",
#         "SUM(sii.stock_qty) AS total_qty",
#         "it.stock_uom"
#     ]

#     group_by = ["it.item_code"]

#     if group_by_store:
#         select_fields.append("si.cost_center")
#         group_by.append("si.cost_center")

#         columns.insert(2, {
#             "label": "Store",
#             "fieldname": "cost_center",
#             "fieldtype": "Link",
#             "options": "Cost Center",
#             "width": 200
#         })

#     query = f"""
#         SELECT
#             {", ".join(select_fields)}
#         FROM
#             `tabSales Invoice Item` sii
#         INNER JOIN
#             `tabSales Invoice` si ON si.name = sii.parent
#         INNER JOIN
#             `tabItem` it ON it.name = sii.item_code
#         WHERE
#             {" AND ".join(conditions)}
#         GROUP BY
#             {", ".join(group_by)}
#         ORDER BY
#             total_qty DESC
#     """

#     data = frappe.db.sql(query, params, as_dict=True)

#     return columns, data

import frappe

def execute(filters=None):
    filters = filters or {}

    from_date = filters.get("from_date")
    to_date = filters.get("to_date")
    cost_center = filters.get("cost_center")
    item_code = filters.get("item_code")
    group_by_store = filters.get("group_by_store")
    khusus_member = filters.get("khusus_member")

    # =========================
    # BASE COLUMNS (TIDAK HILANG)
    # =========================
    columns = [
        {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 120},
        {"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 250},
        {"label": "Total Quantity Sold", "fieldname": "total_qty", "fieldtype": "Float", "width": 150},
        {"label": "Stock UOM", "fieldname": "stock_uom", "fieldtype": "Link", "options": "UOM", "width": 100},
    ]

    conditions = []
    params = {
        "from_date": from_date,
        "to_date": to_date,
    }

    conditions.append("si.posting_date BETWEEN %(from_date)s AND %(to_date)s")

    if cost_center:
        conditions.append("si.cost_center = %(cost_center)s")
        params["cost_center"] = cost_center

    # =========================
    # LOGIKA KHUSUS MEMBER
    # =========================
    if khusus_member:
        conditions.append("sii.item_code = %(member_item)s")
        params["member_item"] = "10020275"
    elif item_code:
        conditions.append("sii.item_code = %(item_code)s")
        params["item_code"] = item_code

    if group_by_store and not (item_code or khusus_member):
        frappe.throw("Silakan pilih Item Code atau aktifkan Khusus Member terlebih dahulu")

    # =========================
    # SELECT FIELDS
    # =========================
    select_fields = [
        "it.item_code",
        "it.item_name",
        "SUM(sii.stock_qty) AS total_qty",
        "it.stock_uom",
    ]

    group_by = ["it.item_code"]

    # =========================
    # TAMBAHAN GROUP BY STORE
    # =========================
    if group_by_store:
        select_fields.append("si.cost_center")
        group_by.append("si.cost_center")

        columns.insert(2, {
            "label": "Store",
            "fieldname": "cost_center",
            "fieldtype": "Link",
            "options": "Cost Center",
            "width": 200
        })

    # =========================
    # TAMBAHAN KHUSUS MEMBER
    # =========================
    if khusus_member:
        select_fields.extend([
            """
            SUM(
                CASE
                    WHEN sii.rate > 0 THEN sii.amount
                    ELSE 0
                END
            ) AS total_amount
            """,
            """
            SUM(
                CASE
                    WHEN sii.rate > 0 THEN sii.stock_qty
                    ELSE 0
                END
            ) AS qty_paid
            """,
            """
            SUM(
                CASE
                    WHEN sii.rate = 0 THEN sii.stock_qty
                    ELSE 0
                END
            ) AS qty_free
            """
        ])

        columns.extend([
            {
                "label": "Total Rupiah (Berbayar)",
                "fieldname": "total_amount",
                "fieldtype": "Currency",
                "width": 180
            },
            {
                "label": "Qty Berbayar",
                "fieldname": "qty_paid",
                "fieldtype": "Float",
                "width": 120
            },
            {
                "label": "Qty Gratis",
                "fieldname": "qty_free",
                "fieldtype": "Float",
                "width": 120
            }
        ])

    # =========================
    # FINAL QUERY
    # =========================
    query = f"""
        SELECT
            {", ".join(select_fields)}
        FROM
            `tabSales Invoice Item` sii
        INNER JOIN
            `tabSales Invoice` si ON si.name = sii.parent
        INNER JOIN
            `tabItem` it ON it.name = sii.item_code
        WHERE
            {" AND ".join(conditions)}
        GROUP BY
            {", ".join(group_by)}
        ORDER BY
            total_qty DESC
    """

    data = frappe.db.sql(query, params, as_dict=True)

    return columns, data
