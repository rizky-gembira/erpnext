# import frappe

# def execute(filters=None):
#     if not filters:
#         filters = {}

#     columns = get_columns()
#     data = get_data(filters)

#     return columns, data


# def get_columns():
#     return [
#         {"label": "Store", "fieldname": "cost_center", "fieldtype": "Data", "width": 150},
#         {"label": "Date", "fieldname": "date", "fieldtype": "Date", "width": 100},

#         {"label": "Total Revenue", "fieldname": "total_revenue", "fieldtype": "Currency", "width": 140},
#         {"label": "Total Return", "fieldname": "total_return", "fieldtype": "Currency", "width": 140},

        
#         {"label": "Trx Umum", "fieldname": "trx_umum", "fieldtype": "Int", "width": 90},
#         {"label": "Trx Langganan", "fieldname": "trx_langganan", "fieldtype": "Int", "width": 110},
#         {"label": "Trx Grosir", "fieldname": "trx_grosir", "fieldtype": "Int", "width": 100},
# 		{"label": "Return Trx", "fieldname": "trx_return", "fieldtype": "Int", "width": 90},

# 		{"label": "Total Trx", "fieldname": "trx_total", "fieldtype": "Int", "width": 90},

#         {"label": "New Member Trx", "fieldname": "trx_new_member", "fieldtype": "Int", "width": 120},
#     ]


# def get_data(filters):
#     from_date = filters.get("from_date")
#     to_date = filters.get("to_date")
#     cost_center = filters.get("cost_center")

#     if not from_date or not to_date:
#         frappe.throw("From Date and To Date are required")

#     condition = ""
#     params = [from_date, to_date]

#     if cost_center:
#         condition = " AND si.cost_center = %s "
#         params.append(cost_center)

#     sql = f"""
#         SELECT
#             si.cost_center,
#             si.posting_date AS date,

#             SUM(CASE WHEN si.is_return = 0 THEN si.base_grand_total ELSE 0 END) AS total_revenue,
#             SUM(CASE WHEN si.is_return = 1 THEN ABS(si.base_grand_total) ELSE 0 END) AS total_return,
# 			 SUM(CASE WHEN si.is_return = 1 THEN 1 ELSE 0 END) AS trx_return,

#             COUNT(si.name) AS trx_total,

#             SUM(CASE 
# 				WHEN si.customer_group LIKE 'Umum%%' 
# 					OR si.customer_group LIKE 'UMUM%%' 
# 				THEN 1 ELSE 0 
# 			END) AS trx_umum,

# 			SUM(CASE 
# 				WHEN si.customer_group LIKE 'Langganan%%' 
# 					OR si.customer_group LIKE 'Lggn%%' 
# 				THEN 1 ELSE 0 
# 			END) AS trx_langganan,

# 			SUM(CASE 
# 				WHEN si.customer_group LIKE 'Grosir%%' 
# 					OR si.customer_group LIKE 'Grsr%%' 
# 				THEN 1 ELSE 0 
# 			END) AS trx_grosir,

#             SUM(
#                 CASE 
#                     WHEN EXISTS (
#                         SELECT 1
#                         FROM `tabSales Invoice Item` sii
#                         WHERE sii.parent = si.name
#                         AND sii.item_code = '10020275'
#                     )
#                     THEN 1 ELSE 0
#                 END
#             ) AS trx_new_member

#         FROM
#             `tabSales Invoice` si
#         WHERE
#             si.docstatus = 1
#             AND si.posting_date BETWEEN %s AND %s
#             {condition}
#         GROUP BY
#             si.cost_center, si.posting_date
#         ORDER BY
#             si.posting_date DESC, si.cost_center
#     """

#     return frappe.db.sql(sql, params, as_dict=True)

# import frappe


# def execute(filters=None):
#     if not filters:
#         filters = {}

#     columns = get_columns()
#     data = get_data(filters)

#     return columns, data


# def get_columns():
#     return [
#         {"label": "Store", "fieldname": "cost_center", "fieldtype": "Data", "width": 150},
#         {"label": "Date", "fieldname": "date", "fieldtype": "Date", "width": 100},

#         {"label": "Total Revenue", "fieldname": "total_revenue", "fieldtype": "Currency", "width": 140},
#         {"label": "Total Return", "fieldname": "total_return", "fieldtype": "Currency", "width": 140},

#         {"label": "Trx Umum", "fieldname": "trx_umum", "fieldtype": "Int", "width": 90},
#         {"label": "Trx Langganan", "fieldname": "trx_langganan", "fieldtype": "Int", "width": 110},
#         {"label": "Trx Grosir", "fieldname": "trx_grosir", "fieldtype": "Int", "width": 100},
#         {"label": "Return Trx", "fieldname": "trx_return", "fieldtype": "Int", "width": 90},

#         {"label": "Total Trx", "fieldname": "trx_total", "fieldtype": "Int", "width": 90},
#         {"label": "New Member Trx", "fieldname": "trx_new_member", "fieldtype": "Int", "width": 120},

#         # === MODE OF PAYMENT (VALUE) ===
#         {"label": "Tunai", "fieldname": "pay_cash", "fieldtype": "Currency", "width": 120},
#         {"label": "Transfer", "fieldname": "pay_transfer", "fieldtype": "Currency", "width": 120},
#         {"label": "EDC", "fieldname": "pay_edc", "fieldtype": "Currency", "width": 120},
#         {"label": "OVO", "fieldname": "pay_ovo", "fieldtype": "Currency", "width": 120},
#         {"label": "Voucher", "fieldname": "pay_voucher", "fieldtype": "Currency", "width": 120},
#     ]


# def get_data(filters):
#     from_date = filters.get("from_date")
#     to_date = filters.get("to_date")
#     cost_center = filters.get("cost_center")

#     if not from_date or not to_date:
#         frappe.throw("From Date and To Date are required")

#     condition = ""
#     params = [from_date, to_date]

#     if cost_center:
#         condition = " AND si.cost_center = %s "
#         params.append(cost_center)

#     sql = f"""
#         SELECT
#             si.cost_center,
#             si.posting_date AS date,

#             /* Revenue & Return */
#             SUM(CASE WHEN si.is_return = 0 THEN si.base_grand_total ELSE 0 END) AS total_revenue,
#             SUM(CASE WHEN si.is_return = 1 THEN ABS(si.base_grand_total) ELSE 0 END) AS total_return,
#             SUM(CASE WHEN si.is_return = 1 THEN 1 ELSE 0 END) AS trx_return,

#             COUNT(si.name) AS trx_total,

#             /* Customer Group */
#             SUM(CASE 
#                 WHEN si.customer_group LIKE 'Umum%%' OR si.customer_group LIKE 'UMUM%%'
#                 THEN 1 ELSE 0 END) AS trx_umum,

#             SUM(CASE 
#                 WHEN si.customer_group LIKE 'Langganan%%' OR si.customer_group LIKE 'Lggn%%'
#                 THEN 1 ELSE 0 END) AS trx_langganan,

#             SUM(CASE 
#                 WHEN si.customer_group LIKE 'Grosir%%' OR si.customer_group LIKE 'Grsr%%'
#                 THEN 1 ELSE 0 END) AS trx_grosir,

#             /* New Member */
#             SUM(
#                 CASE 
#                     WHEN EXISTS (
#                         SELECT 1
#                         FROM `tabSales Invoice Item` sii
#                         WHERE sii.parent = si.name
#                           AND sii.item_code = '10020275'
#                     )
#                     THEN 1 ELSE 0
#                 END
#             ) AS trx_new_member,

#             /* ===== MODE OF PAYMENT ===== */
#             SUM(CASE WHEN sip.mode_of_payment LIKE 'TUNAI%%' THEN sip.amount ELSE 0 END) AS pay_cash,
#             SUM(CASE WHEN sip.mode_of_payment LIKE 'TRF%%' THEN sip.amount ELSE 0 END) AS pay_transfer,
#             SUM(CASE WHEN sip.mode_of_payment LIKE 'EDC%%' THEN sip.amount ELSE 0 END) AS pay_edc,
#             SUM(CASE WHEN sip.mode_of_payment LIKE 'OVO%%' THEN sip.amount ELSE 0 END) AS pay_ovo,
#             SUM(CASE WHEN sip.mode_of_payment LIKE 'VCR%%' THEN sip.amount ELSE 0 END) AS pay_voucher

#         FROM
#             `tabSales Invoice` si
#         LEFT JOIN
#             `tabSales Invoice Payment` sip
#             ON sip.parent = si.name

#         WHERE
#             si.docstatus = 1
#             AND si.posting_date BETWEEN %s AND %s
#             {condition}

#         GROUP BY
#             si.cost_center, si.posting_date

#         ORDER BY
#             si.posting_date DESC, si.cost_center
#     """

#     return frappe.db.sql(sql, params, as_dict=True)


# import frappe

# def execute(filters=None):
#     if not filters:
#         filters = {}

#     columns = get_columns()
#     data = get_data(filters)

#     return columns, data


# def get_columns():
#     return [
#         {"label": "Store", "fieldname": "cost_center", "fieldtype": "Data", "width": 150},
#         {"label": "Date", "fieldname": "date", "fieldtype": "Date", "width": 100},

#         {"label": "Total Revenue", "fieldname": "total_revenue", "fieldtype": "Currency", "width": 140},
#         {"label": "Total Return", "fieldname": "total_return", "fieldtype": "Currency", "width": 140},

#         {"label": "Cash", "fieldname": "cash_amount", "fieldtype": "Currency", "width": 120},
#         {"label": "EDC", "fieldname": "edc_amount", "fieldtype": "Currency", "width": 120},
#         {"label": "Transfer", "fieldname": "transfer_amount", "fieldtype": "Currency", "width": 120},
#         {"label": "E-Wallet", "fieldname": "ewallet_amount", "fieldtype": "Currency", "width": 120},
#         {"label": "Voucher", "fieldname": "voucher_amount", "fieldtype": "Currency", "width": 120},

#         {"label": "Trx Umum", "fieldname": "trx_umum", "fieldtype": "Int", "width": 90},
#         {"label": "Trx Langganan", "fieldname": "trx_langganan", "fieldtype": "Int", "width": 110},
#         {"label": "Trx Grosir", "fieldname": "trx_grosir", "fieldtype": "Int", "width": 100},
#         {"label": "Return Trx", "fieldname": "trx_return", "fieldtype": "Int", "width": 90},
#         {"label": "Total Trx", "fieldname": "trx_total", "fieldtype": "Int", "width": 90},
#         {"label": "New Member Trx", "fieldname": "trx_new_member", "fieldtype": "Int", "width": 120},
#     ]


# def get_data(filters):
#     from_date = filters.get("from_date")
#     to_date = filters.get("to_date")
#     cost_center = filters.get("cost_center")

#     if not from_date or not to_date:
#         frappe.throw("From Date and To Date are required")

#     condition = ""
#     params = [from_date, to_date]

#     if cost_center:
#         condition = " AND si.cost_center = %s "
#         params.append(cost_center)

#     sql = f"""
#     SELECT
#         si.cost_center,
#         si.posting_date AS date,

#         -- Invoice side
#         SUM(CASE WHEN si.is_return = 0 THEN si.base_grand_total ELSE 0 END) AS total_revenue,
#         SUM(CASE WHEN si.is_return = 1 THEN ABS(si.base_grand_total) ELSE 0 END) AS total_return,
#         SUM(CASE WHEN si.is_return = 1 THEN 1 ELSE 0 END) AS trx_return,
#         COUNT(si.name) AS trx_total,

#         SUM(CASE 
#             WHEN si.customer_group LIKE 'Umum%%' OR si.customer_group LIKE 'UMUM%%' 
#             THEN 1 ELSE 0 END) AS trx_umum,

#         SUM(CASE 
#             WHEN si.customer_group LIKE 'Langganan%%' OR si.customer_group LIKE 'Lggn%%' 
#             THEN 1 ELSE 0 END) AS trx_langganan,

#         SUM(CASE 
#             WHEN si.customer_group LIKE 'Grosir%%' OR si.customer_group LIKE 'Grsr%%' 
#             THEN 1 ELSE 0 END) AS trx_grosir,

#         SUM(
#             CASE WHEN EXISTS (
#                 SELECT 1 FROM `tabSales Invoice Item` sii
#                 WHERE sii.parent = si.name
#                 AND sii.item_code = '10020275'
#             ) THEN 1 ELSE 0 END
#         ) AS trx_new_member,

#         -- Payment side (already cleaned)
#         SUM(p.cash_amount) AS cash_amount,
#         SUM(p.edc_amount) AS edc_amount,
#         SUM(p.transfer_amount) AS transfer_amount,
#         SUM(p.ewallet_amount) AS ewallet_amount,
#         SUM(p.voucher_amount) AS voucher_amount

#     FROM `tabSales Invoice` si

#     LEFT JOIN (
# 		SELECT
# 			si.name AS parent,

# 			/* total cash per invoice */
# 			(SUM(CASE 
# 				WHEN sip.mode_of_payment LIKE 'TUNAI%%' 
# 				THEN sip.amount ELSE 0 END) 
# 			- MAX(si.change_amount)
# 			) * IF(si.is_return = 1, -1, 1) AS cash_amount,

# 			/* EDC */
# 			SUM(CASE 
# 				WHEN sip.mode_of_payment LIKE 'EDC%%' 
# 				THEN sip.amount ELSE 0 END) * IF(si.is_return = 1, -1, 1) AS edc_amount,

# 			/* Transfer */
# 			SUM(CASE 
# 				WHEN sip.mode_of_payment LIKE 'TRF%%' 
# 				THEN sip.amount ELSE 0 END) * IF(si.is_return = 1, -1, 1) AS transfer_amount,

# 			/* E-Wallet */
# 			SUM(CASE 
# 				WHEN sip.mode_of_payment LIKE 'OVO%%' 
# 				THEN sip.amount ELSE 0 END) * IF(si.is_return = 1, -1, 1) AS ewallet_amount,

# 			/* Voucher */
# 			SUM(CASE 
# 				WHEN sip.mode_of_payment LIKE 'VCR%%' 
# 				THEN sip.amount ELSE 0 END) * IF(si.is_return = 1, -1, 1) AS voucher_amount

# 		FROM `tabSales Invoice` si
# 		LEFT JOIN `tabSales Invoice Payment` sip ON sip.parent = si.name
# 		WHERE si.docstatus = 1
# 		GROUP BY si.name
# 	) p ON p.parent = si.name

#     WHERE
#         si.docstatus = 1
#         AND si.posting_date BETWEEN %s AND %s
#         {condition}

#     GROUP BY si.cost_center, si.posting_date
#     ORDER BY si.posting_date DESC, si.cost_center
#     """

#     return frappe.db.sql(sql, params, as_dict=True)


# import frappe

# def execute(filters=None):
#     if not filters:
#         filters = {}

#     columns = get_columns()
#     data = get_data(filters)

#     return columns, data


# def get_columns():
#     return [
#         {"label": "Store", "fieldname": "cost_center", "fieldtype": "Data", "width": 150},
#         {"label": "Date", "fieldname": "date", "fieldtype": "Date", "width": 100},

#         {"label": "Total Revenue", "fieldname": "total_revenue", "fieldtype": "Currency", "width": 140},
#         {"label": "Total Return", "fieldname": "total_return", "fieldtype": "Currency", "width": 140},

#         {"label": "Cash", "fieldname": "cash_amount", "fieldtype": "Currency", "width": 120},
#         {"label": "EDC", "fieldname": "edc_amount", "fieldtype": "Currency", "width": 120},
#         {"label": "Transfer", "fieldname": "transfer_amount", "fieldtype": "Currency", "width": 120},
#         {"label": "E-Wallet", "fieldname": "ewallet_amount", "fieldtype": "Currency", "width": 120},
#         {"label": "Voucher", "fieldname": "voucher_amount", "fieldtype": "Currency", "width": 120},

#         {"label": "Unpaid Amount", "fieldname": "unpaid_amount", "fieldtype": "Currency", "width": 140},
#         {"label": "Unpaid Trx", "fieldname": "unpaid_trx", "fieldtype": "Int", "width": 110},

#         {"label": "Trx Umum", "fieldname": "trx_umum", "fieldtype": "Int", "width": 90},
#         {"label": "Trx Langganan", "fieldname": "trx_langganan", "fieldtype": "Int", "width": 110},
#         {"label": "Trx Grosir", "fieldname": "trx_grosir", "fieldtype": "Int", "width": 100},
#         {"label": "Return Trx", "fieldname": "trx_return", "fieldtype": "Int", "width": 90},
#         {"label": "Total Trx", "fieldname": "trx_total", "fieldtype": "Int", "width": 90},
#         {"label": "New Member Trx", "fieldname": "trx_new_member", "fieldtype": "Int", "width": 120},
#     ]


# def get_data(filters):
#     from_date = filters.get("from_date")
#     to_date = filters.get("to_date")
#     cost_center = filters.get("cost_center")

#     if not from_date or not to_date:
#         frappe.throw("From Date and To Date are required")

#     condition = ""
#     params = [from_date, to_date]

#     if cost_center:
#         condition = " AND si.cost_center = %s "
#         params.append(cost_center)

#     sql = f"""
#     SELECT
#         si.cost_center,
#         si.posting_date AS date,

#         -- Revenue
#         SUM(CASE WHEN si.is_return = 0 THEN si.base_grand_total ELSE 0 END) AS total_revenue,
#         SUM(CASE WHEN si.is_return = 1 THEN ABS(si.base_grand_total) ELSE 0 END) AS total_return,

#         -- Transactions
#         COUNT(si.name) AS trx_total,
#         SUM(CASE WHEN si.is_return = 1 THEN 1 ELSE 0 END) AS trx_return,

#         -- Customer group
#         SUM(CASE WHEN si.customer_group LIKE 'Umum%%' OR si.customer_group LIKE 'UMUM%%' THEN 1 ELSE 0 END) AS trx_umum,
#         SUM(CASE WHEN si.customer_group LIKE 'Langganan%%' OR si.customer_group LIKE 'Lggn%%' THEN 1 ELSE 0 END) AS trx_langganan,
#         SUM(CASE WHEN si.customer_group LIKE 'Grosir%%' OR si.customer_group LIKE 'Grsr%%' THEN 1 ELSE 0 END) AS trx_grosir,

#         -- New member
#         SUM(
#             CASE WHEN EXISTS (
#                 SELECT 1 FROM `tabSales Invoice Item` sii
#                 WHERE sii.parent = si.name
#                 AND sii.item_code = '10020275'
#             ) THEN 1 ELSE 0 END
#         ) AS trx_new_member,

#         -- Outstanding / Piutang
#         SUM(
#             CASE 
#                 WHEN si.outstanding_amount > 0 AND si.is_return = 0
#                 THEN si.outstanding_amount
#                 ELSE 0
#             END
#         ) AS unpaid_amount,

#         SUM(
#             CASE 
#                 WHEN si.outstanding_amount > 0 AND si.is_return = 0
#                 THEN 1 ELSE 0
#             END
#         ) AS unpaid_trx,

#         -- Payment
#         SUM(p.cash_amount) AS cash_amount,
#         SUM(p.edc_amount) AS edc_amount,
#         SUM(p.transfer_amount) AS transfer_amount,
#         SUM(p.ewallet_amount) AS ewallet_amount,
#         SUM(p.voucher_amount) AS voucher_amount

#     FROM `tabSales Invoice` si

#     LEFT JOIN (
#         SELECT
#             sip.parent,

#             SUM(
#                 CASE WHEN sip.mode_of_payment LIKE 'TUNAI%%' AND si.is_return = 0
#                 THEN (sip.amount - si.change_amount) * IF(si.is_return = 1, -1, 1)
#                 ELSE 0 END
#             ) AS cash_amount,

#             SUM(
#                 CASE WHEN sip.mode_of_payment LIKE 'EDC%%'
#                 THEN sip.amount * IF(si.is_return = 1, -1, 1) ELSE 0 END
#             ) AS edc_amount,

#             SUM(
#                 CASE WHEN sip.mode_of_payment LIKE 'TRF%%'
#                 THEN sip.amount * IF(si.is_return = 1, -1, 1) ELSE 0 END
#             ) AS transfer_amount,

#             SUM(
#                 CASE WHEN sip.mode_of_payment LIKE 'OVO%%'
#                 THEN sip.amount * IF(si.is_return = 1, -1, 1) ELSE 0 END
#             ) AS ewallet_amount,

#             SUM(
#                 CASE WHEN sip.mode_of_payment LIKE 'VCR%%'
#                 THEN sip.amount * IF(si.is_return = 1, -1, 1) ELSE 0 END
#             ) AS voucher_amount

#         FROM `tabSales Invoice Payment` sip
#         INNER JOIN `tabSales Invoice` si ON si.name = sip.parent
#         WHERE si.docstatus = 1
#         GROUP BY sip.parent
#     ) p ON p.parent = si.name

#     WHERE
#         si.docstatus = 1
#         AND si.posting_date BETWEEN %s AND %s
#         {condition}

#     GROUP BY si.cost_center, si.posting_date
#     ORDER BY si.posting_date DESC, si.cost_center
#     """

#     return frappe.db.sql(sql, params, as_dict=True)

import frappe

def execute(filters=None):
    if not filters:
        filters = {}

    columns = get_columns()
    data = get_data(filters)

    return columns, data


def get_columns():
    return [
        {"label": "Store", "fieldname": "cost_center", "fieldtype": "Data", "width": 150},
        {"label": "Date", "fieldname": "date", "fieldtype": "Date", "width": 100},

        {"label": "Total Revenue", "fieldname": "total_revenue", "fieldtype": "Currency", "width": 140},
        {"label": "Total Return", "fieldname": "total_return", "fieldtype": "Currency", "width": 140},

        {"label": "Cash", "fieldname": "cash_amount", "fieldtype": "Currency", "width": 120},
        {"label": "EDC", "fieldname": "edc_amount", "fieldtype": "Currency", "width": 120},
        {"label": "Transfer", "fieldname": "transfer_amount", "fieldtype": "Currency", "width": 120},
        {"label": "E-Wallet", "fieldname": "ewallet_amount", "fieldtype": "Currency", "width": 120},
        {"label": "Voucher", "fieldname": "voucher_amount", "fieldtype": "Currency", "width": 120},
        {"label": "Unpaid Amount", "fieldname": "unpaid_amount", "fieldtype": "Currency", "width": 140},

        {"label": "Trx Umum", "fieldname": "trx_umum", "fieldtype": "Int", "width": 90},
        {"label": "Trx Langganan", "fieldname": "trx_langganan", "fieldtype": "Int", "width": 110},
        {"label": "Trx Grosir", "fieldname": "trx_grosir", "fieldtype": "Int", "width": 100},
        {"label": "Return Trx", "fieldname": "trx_return", "fieldtype": "Int", "width": 90},
        {"label": "Total Trx", "fieldname": "trx_total", "fieldtype": "Int", "width": 90},
        {"label": "New Member Trx", "fieldname": "trx_new_member", "fieldtype": "Int", "width": 120},
    ]


def get_data(filters):
    from_date = filters.get("from_date")
    to_date = filters.get("to_date")
    cost_center = filters.get("cost_center")

    if not from_date or not to_date:
        frappe.throw("From Date and To Date are required")

    condition = ""
    params = [from_date, to_date]

    if cost_center:
        condition = " AND si.cost_center = %s "
        params.append(cost_center)

    sql = f"""
    SELECT
        si.cost_center,
        si.posting_date AS date,

        -- Revenue side
        SUM(CASE WHEN si.is_return = 0 THEN si.base_grand_total ELSE 0 END) AS total_revenue,
        SUM(CASE WHEN si.is_return = 1 THEN ABS(si.base_grand_total) ELSE 0 END) AS total_return,
        SUM(CASE WHEN si.is_return = 1 THEN 1 ELSE 0 END) AS trx_return,
        COUNT(si.name) AS trx_total,

        SUM(CASE 
            WHEN si.customer_group LIKE 'Umum%%' OR si.customer_group LIKE 'UMUM%%'
            THEN 1 ELSE 0 END) AS trx_umum,

        SUM(CASE 
            WHEN si.customer_group LIKE 'Langganan%%' OR si.customer_group LIKE 'Lggn%%'
            THEN 1 ELSE 0 END) AS trx_langganan,

        SUM(CASE 
            WHEN si.customer_group LIKE 'Grosir%%' OR si.customer_group LIKE 'Grsr%%'
            THEN 1 ELSE 0 END) AS trx_grosir,

        SUM(
            CASE WHEN EXISTS (
                SELECT 1 FROM `tabSales Invoice Item` sii
                WHERE sii.parent = si.name
                AND sii.item_code = '10020275'
            ) THEN 1 ELSE 0 END
        ) AS trx_new_member,

        -- Payments
        SUM(p.cash_amount) AS cash_amount,
        SUM(p.edc_amount) AS edc_amount,
        SUM(p.transfer_amount) AS transfer_amount,
        SUM(p.ewallet_amount) AS ewallet_amount,
        SUM(p.voucher_amount) AS voucher_amount,

        -- What is not paid
        (
            SUM(CASE WHEN si.is_return = 0 THEN si.base_grand_total ELSE 0 END)
            - (
                SUM(p.cash_amount)
              + SUM(p.edc_amount)
              + SUM(p.transfer_amount)
              + SUM(p.ewallet_amount)
              + SUM(p.voucher_amount)
            )
        ) AS unpaid_amount

    FROM `tabSales Invoice` si

    LEFT JOIN (
        SELECT
            sip.parent,

            -- CASH : only non-return invoices, and reduce by change
            SUM(
                CASE 
                    WHEN sip.mode_of_payment LIKE 'TUNAI%%' and is_return = 0
                     AND si.is_return = 0
                    THEN (sip.amount - si.change_amount)
                    ELSE 0
                END
            ) AS cash_amount,

            SUM(
                CASE 
                    WHEN sip.mode_of_payment LIKE 'EDC%%'
                    THEN sip.amount * IF(si.is_return = 1, -1, 1)
                    ELSE 0
                END
            ) AS edc_amount,

            SUM(
                CASE 
                    WHEN sip.mode_of_payment LIKE 'TRF%%'
                    THEN sip.amount * IF(si.is_return = 1, -1, 1)
                    ELSE 0
                END
            ) AS transfer_amount,

            SUM(
                CASE 
                    WHEN sip.mode_of_payment LIKE 'OVO%%'
                    THEN sip.amount * IF(si.is_return = 1, -1, 1)
                    ELSE 0
                END
            ) AS ewallet_amount,

            -- Voucher is real payment, never reduced by change
            SUM(
                CASE 
                    WHEN sip.mode_of_payment LIKE 'VCR%%'
                    THEN sip.amount
                    ELSE 0
                END
            ) AS voucher_amount

        FROM `tabSales Invoice Payment` sip
        INNER JOIN `tabSales Invoice` si ON si.name = sip.parent
        WHERE si.docstatus = 1
        GROUP BY sip.parent
    ) p ON p.parent = si.name

    WHERE
        si.docstatus = 1
        AND si.posting_date BETWEEN %s AND %s
        {condition}

    GROUP BY si.cost_center, si.posting_date
    ORDER BY si.posting_date DESC, si.cost_center
    """

    return frappe.db.sql(sql, params, as_dict=True)
