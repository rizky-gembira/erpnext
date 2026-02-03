# import frappe
# from frappe.utils import flt

# def execute(filters=None):
#     columns = get_columns()
#     data = get_data(filters)
#     return columns, data

# def get_columns():
#     return [
#         {"label": "Warehouse", "fieldname": "tujuan", "fieldtype": "Data", "width": 200},
#         {"label": "Auto (Qty)", "fieldname": "auto_qty", "fieldtype": "Int", "width": 120},
#         {"label": "Auto (Value)", "fieldname": "auto_value", "fieldtype": "Currency", "width": 150},
#         {"label": "Manual (Qty)", "fieldname": "manual_qty", "fieldtype": "Int", "width": 120},
#         {"label": "Manual (Value)", "fieldname": "manual_value", "fieldtype": "Currency", "width": 150},
#         {"label": "Pending Value", "fieldname": "pending_value", "fieldtype": "Currency", "width": 150},
#         {"label": "Partial Value", "fieldname": "partial_value", "fieldtype": "Currency", "width": 150},
#         {"label": "Completed Value", "fieldname": "completed_value", "fieldtype": "Currency", "width": 150},
#     ]

# def get_data(filters=None):
#     where_clause = ""
#     sql_params = {"price_list": "Standard Buying"}

#     if filters and filters.get("from_date") and filters.get("to_date"):
#         where_clause += " AND mr.transaction_date BETWEEN %(from_date)s AND %(to_date)s "
#         sql_params["from_date"] = filters.get("from_date")
#         sql_params["to_date"] = filters.get("to_date")

#     result = frappe.db.sql(f"""
#         SELECT 
#             mr.custom_tujuan AS tujuan,

#             SUM(CASE WHEN mr.name LIKE 'AUTO-REP-%%' THEN 1 ELSE 0 END) AS auto_qty,
#             SUM(CASE WHEN mr.name LIKE 'AUTO-REP-%%' THEN IFNULL(mri.qty * ip.price_list_rate, 0) ELSE 0 END) AS auto_value,

#             SUM(CASE WHEN mr.name LIKE 'REQINV-%%%%%' THEN 1 ELSE 0 END) AS manual_qty,
#             SUM(CASE WHEN mr.name LIKE 'REQINV-%%%%%' THEN IFNULL(mri.qty * ip.price_list_rate, 0) ELSE 0 END) AS manual_value,

#             SUM(CASE 
#                 WHEN mr.name LIKE 'AUTO-REP-%%' AND mr.status = 'Pending' 
#                 THEN IFNULL(mri.qty * ip.price_list_rate, 0)
#                 ELSE 0 END) +
#             SUM(CASE 
#                 WHEN mr.name LIKE 'REQINV-%%%%%' AND mr.status = 'Pending' 
#                 THEN IFNULL(mri.qty * ip.price_list_rate, 0)
#                 ELSE 0 END) AS pending_value,

#             SUM(CASE 
#                 WHEN mr.name LIKE 'AUTO-REP-%%' AND mr.status = 'Stopped' 
#                 THEN IFNULL(mri.qty * ip.price_list_rate, 0)
#                 ELSE 0 END) +
#             SUM(CASE 
#                 WHEN mr.name LIKE 'REQINV-%%%%%' AND mr.status = 'Stopped' 
#                 THEN IFNULL(mri.qty * ip.price_list_rate, 0)
#                 ELSE 0 END) AS partial_value,

#             SUM(CASE 
#                 WHEN mr.name LIKE 'AUTO-REP-%%' AND mr.transfer_status = 'Completed' 
#                 THEN IFNULL(mri.qty * ip.price_list_rate, 0)
#                 ELSE 0 END) +
#             SUM(CASE 
#                 WHEN mr.name LIKE 'REQINV-%%%%%' AND mr.transfer_status = 'Completed' 
#                 THEN IFNULL(mri.qty * ip.price_list_rate, 0)
#                 ELSE 0 END) AS completed_value

#         FROM `tabMaterial Request` mr
#         LEFT JOIN `tabMaterial Request Item` mri ON mr.name = mri.parent
#         LEFT JOIN (
#             SELECT item_code, price_list_rate
#             FROM `tabItem Price`
#             WHERE price_list = %(price_list)s AND buying = 1
#         ) ip ON mri.item_code = ip.item_code

#         WHERE mr.docstatus = 1
#         AND mr.custom_asal IS NOT NULL
#         AND mr.custom_asal LIKE 'DC%%'
#         AND mr.material_request_type = 'Material Transfer'
#         {where_clause}
#         GROUP BY mr.custom_tujuan
#         ORDER BY mr.custom_tujuan
#     """, sql_params, as_dict=True)

#     return result

# import frappe
# from frappe.utils import flt

# def execute(filters=None):
#     columns = get_columns()
#     data = get_data(filters)
#     return columns, data

# def get_columns():
#     return [
#         {"label": "Warehouse", "fieldname": "tujuan", "fieldtype": "Data", "width": 200},
#         {"label": "Auto (Qty)", "fieldname": "auto_qty", "fieldtype": "Int", "width": 120},
#         {"label": "Auto (Value)", "fieldname": "auto_value", "fieldtype": "Currency", "width": 150},
#         {"label": "Manual (Qty)", "fieldname": "manual_qty", "fieldtype": "Int", "width": 120},
#         {"label": "Manual (Value)", "fieldname": "manual_value", "fieldtype": "Currency", "width": 150},

#         {"label": "Pending Value", "fieldname": "pending_value", "fieldtype": "Currency", "width": 150},
#         {"label": "Partial Value", "fieldname": "partial_value", "fieldtype": "Currency", "width": 150},
#         {"label": "Completed Value", "fieldname": "completed_value", "fieldtype": "Currency", "width": 150},

#         {"label": "Auto Pending", "fieldname": "auto_pending_value", "fieldtype": "Currency", "width": 150},
#         {"label": "Auto Partial", "fieldname": "auto_partial_value", "fieldtype": "Currency", "width": 150},
#         {"label": "Auto Completed", "fieldname": "auto_completed_value", "fieldtype": "Currency", "width": 150},

#         {"label": "Manual Pending", "fieldname": "manual_pending_value", "fieldtype": "Currency", "width": 150},
#         {"label": "Manual Partial", "fieldname": "manual_partial_value", "fieldtype": "Currency", "width": 150},
#         {"label": "Manual Completed", "fieldname": "manual_completed_value", "fieldtype": "Currency", "width": 150},
#     ]

# def get_data(filters=None):
#     where_clause = ""
#     sql_params = {"price_list": "Standard Buying"}

#     if filters and filters.get("from_date") and filters.get("to_date"):
#         where_clause += " AND mr.transaction_date BETWEEN %(from_date)s AND %(to_date)s "
#         sql_params["from_date"] = filters.get("from_date")
#         sql_params["to_date"] = filters.get("to_date")

#     result = frappe.db.sql(f"""
#         SELECT 
#             mr.custom_tujuan AS tujuan,

#             SUM(CASE WHEN mr.name LIKE 'AUTO-REP-%%' THEN 1 ELSE 0 END) AS auto_qty,
#             SUM(CASE WHEN mr.name LIKE 'AUTO-REP-%%' THEN IFNULL(mri.qty * ip.price_list_rate, 0) ELSE 0 END) AS auto_value,

#             SUM(CASE WHEN mr.name LIKE 'REQINV-%%%%' THEN 1 ELSE 0 END) AS manual_qty,
#             SUM(CASE WHEN mr.name LIKE 'REQINV-%%%%' THEN IFNULL(mri.qty * ip.price_list_rate, 0) ELSE 0 END) AS manual_value,

#             -- Gabungan Pending
#             SUM(CASE WHEN mr.status = 'Pending' THEN IFNULL(mri.qty * ip.price_list_rate, 0) ELSE 0 END) AS pending_value,
#             -- Gabungan Stopped
#             SUM(CASE WHEN mr.status = 'Stopped' THEN IFNULL(mri.qty * ip.price_list_rate, 0) ELSE 0 END) AS partial_value,
#             -- Gabungan Completed
#             SUM(CASE WHEN mr.transfer_status = 'Completed' THEN IFNULL(mri.qty * ip.price_list_rate, 0) ELSE 0 END) AS completed_value,

#             -- AUTO Detail
#             SUM(CASE WHEN mr.name LIKE 'AUTO-REP-%%' AND mr.status = 'Pending' THEN IFNULL(mri.qty * ip.price_list_rate, 0) ELSE 0 END) AS auto_pending_value,
#             SUM(CASE WHEN mr.name LIKE 'AUTO-REP-%%' AND mr.status = 'Stopped' THEN IFNULL(mri.qty * ip.price_list_rate, 0) ELSE 0 END) AS auto_partial_value,
#             SUM(CASE WHEN mr.name LIKE 'AUTO-REP-%%' AND mr.transfer_status = 'Completed' THEN IFNULL(mri.qty * ip.price_list_rate, 0) ELSE 0 END) AS auto_completed_value,

#             -- MANUAL Detail
#             SUM(CASE WHEN mr.name LIKE 'REQINV-%%%%' AND mr.status = 'Pending' THEN IFNULL(mri.qty * ip.price_list_rate, 0) ELSE 0 END) AS manual_pending_value,
#             SUM(CASE WHEN mr.name LIKE 'REQINV-%%%%' AND mr.status = 'Stopped' THEN IFNULL(mri.qty * ip.price_list_rate, 0) ELSE 0 END) AS manual_partial_value,
#             SUM(CASE WHEN mr.name LIKE 'REQINV-%%%%' AND mr.transfer_status = 'Completed' THEN IFNULL(mri.qty * ip.price_list_rate, 0) ELSE 0 END) AS manual_completed_value

#         FROM `tabMaterial Request` mr
#         LEFT JOIN `tabMaterial Request Item` mri ON mr.name = mri.parent
#         LEFT JOIN (
#             SELECT item_code, price_list_rate
#             FROM `tabItem Price`
#             WHERE price_list = %(price_list)s AND buying = 1
#         ) ip ON mri.item_code = ip.item_code

#         WHERE mr.docstatus = 1
#         AND mr.custom_asal IS NOT NULL
#         AND mr.custom_asal LIKE 'DC%%'
#         AND mr.material_request_type = 'Material Transfer'
#         {where_clause}
#         GROUP BY mr.custom_tujuan
#         ORDER BY mr.custom_tujuan
#     """, sql_params, as_dict=True)

#     return result


import frappe

def execute(filters=None):
    return get_columns(), get_data(filters)

def get_columns():
    return [
        {"label": "Warehouse", "fieldname": "tujuan", "fieldtype": "Data", "width": 200},

        {"label": "Auto (Qty)", "fieldname": "auto_qty", "fieldtype": "Int", "width": 120},
        {"label": "Auto (Value)", "fieldname": "auto_value", "fieldtype": "Currency", "width": 150},
        {"label": "Auto Pending", "fieldname": "auto_pending_value", "fieldtype": "Currency", "width": 150},
        {"label": "Auto Completed", "fieldname": "auto_completed_value", "fieldtype": "Currency", "width": 150},

        {"label": "Manual (Qty)", "fieldname": "manual_qty", "fieldtype": "Int", "width": 120},
        {"label": "Manual (Value)", "fieldname": "manual_value", "fieldtype": "Currency", "width": 150},
        {"label": "Manual Pending", "fieldname": "manual_pending_value", "fieldtype": "Currency", "width": 150},
        {"label": "Manual Completed", "fieldname": "manual_completed_value", "fieldtype": "Currency", "width": 150},
    ]

# def get_data(filters=None):
#     where_clause = ""
#     sql_params = {"price_list": "Standard Buying"}

#     if filters and filters.get("from_date") and filters.get("to_date"):
#         where_clause += " AND mr.transaction_date BETWEEN %(from_date)s AND %(to_date)s "
#         sql_params["from_date"] = filters.get("from_date")
#         sql_params["to_date"] = filters.get("to_date")

#     return frappe.db.sql(f"""
#         SELECT 
#             mr.custom_tujuan AS tujuan,

#             -- AUTO
#             SUM(CASE WHEN mr.name LIKE 'AUTO-REP-%%' THEN 1 ELSE 0 END) AS auto_qty,
#             SUM(CASE WHEN mr.name LIKE 'AUTO-REP-%%' THEN IFNULL(mri.qty * ip.price_list_rate, 0) ELSE 0 END) AS auto_value,
#             SUM(CASE WHEN mr.name LIKE 'AUTO-REP-%%' AND mr.transfer_status != 'Completed' THEN IFNULL(mri.qty * ip.price_list_rate, 0) ELSE 0 END) AS auto_pending_value,
#             SUM(CASE WHEN mr.name LIKE 'AUTO-REP-%%' AND mr.transfer_status = 'Completed' THEN IFNULL(mri.qty * ip.price_list_rate, 0) ELSE 0 END) AS auto_completed_value,

#             -- MANUAL
#             SUM(CASE WHEN mr.name LIKE 'REQINV-%%' THEN 1 ELSE 0 END) AS manual_qty,
#             SUM(CASE WHEN mr.name LIKE 'REQINV-%%' THEN IFNULL(mri.qty * ip.price_list_rate, 0) ELSE 0 END) AS manual_value,
#             SUM(CASE WHEN mr.name LIKE 'REQINV-%%' AND mr.transfer_status != 'Completed' THEN IFNULL(mri.qty * ip.price_list_rate, 0) ELSE 0 END) AS manual_pending_value,
#             SUM(CASE WHEN mr.name LIKE 'REQINV-%%' AND mr.transfer_status = 'Completed' THEN IFNULL(mri.qty * ip.price_list_rate, 0) ELSE 0 END) AS manual_completed_value

#         FROM `tabMaterial Request` mr
#         LEFT JOIN `tabMaterial Request Item` mri ON mr.name = mri.parent
#         LEFT JOIN (
#             SELECT item_code, price_list_rate
#             FROM `tabItem Price`
#             WHERE price_list = %(price_list)s AND buying = 1
#         ) ip ON mri.item_code = ip.item_code

#         WHERE mr.docstatus = 1
#         AND mr.custom_asal IS NOT NULL
#         AND mr.custom_asal LIKE 'DC%%'
#         AND mr.material_request_type = 'Material Transfer'
#         {where_clause}
#         GROUP BY mr.custom_tujuan
#         ORDER BY mr.custom_tujuan
#     """, sql_params, as_dict=True)

def get_data(filters=None):
    where_clause = ""
    sql_params = {"price_list": "Standard Buying"}

    if filters and filters.get("from_date") and filters.get("to_date"):
        where_clause += " AND mr.transaction_date BETWEEN %(from_date)s AND %(to_date)s "
        sql_params["from_date"] = filters.get("from_date")
        sql_params["to_date"] = filters.get("to_date")

    return frappe.db.sql(f"""
        SELECT 
            mr.custom_tujuan AS tujuan,

            -- AUTO
            SUM(CASE WHEN mr.name LIKE 'AUTO-REP-%%' THEN 1 ELSE 0 END) AS auto_qty,
            SUM(CASE WHEN mr.name LIKE 'AUTO-REP-%%' THEN IFNULL(mri.qty * ip.price_list_rate, 0) ELSE 0 END) AS auto_value,
            SUM(CASE WHEN mr.name LIKE 'AUTO-REP-%%' THEN IFNULL(mri.ordered_qty * ip.price_list_rate, 0) ELSE 0 END) AS auto_completed_value,
            SUM(CASE WHEN mr.name LIKE 'AUTO-REP-%%' THEN IFNULL( (mri.stock_qty - mri.ordered_qty) * ip.price_list_rate, 0) ELSE 0 END) AS auto_pending_value,

            -- MANUAL
            SUM(CASE WHEN mr.name LIKE 'REQINV-%%' THEN 1 ELSE 0 END) AS manual_qty,
            SUM(CASE WHEN mr.name LIKE 'REQINV-%%' THEN IFNULL(mri.qty * ip.price_list_rate, 0) ELSE 0 END) AS manual_value,
            SUM(CASE WHEN mr.name LIKE 'REQINV-%%' AND mr.transfer_status != 'Completed' THEN IFNULL(mri.qty * ip.price_list_rate, 0) ELSE 0 END) AS manual_pending_value,
            SUM(CASE WHEN mr.name LIKE 'REQINV-%%' AND mr.transfer_status = 'Completed' THEN IFNULL(mri.qty * ip.price_list_rate, 0) ELSE 0 END) AS manual_completed_value

        FROM `tabMaterial Request` mr
        LEFT JOIN `tabMaterial Request Item` mri ON mr.name = mri.parent
        LEFT JOIN (
            SELECT item_code, price_list_rate
            FROM `tabItem Price`
            WHERE price_list = %(price_list)s AND buying = 1
        ) ip ON mri.item_code = ip.item_code

        WHERE mr.docstatus = 1
        AND mr.status != 'Stopped'
        AND mr.custom_asal IS NOT NULL

        AND mr.material_request_type = 'Material Transfer'
        {where_clause}
        GROUP BY mr.custom_tujuan
        ORDER BY mr.custom_tujuan
    """, sql_params, as_dict=True)

