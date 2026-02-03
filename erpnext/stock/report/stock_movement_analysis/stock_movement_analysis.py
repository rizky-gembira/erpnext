# Copyright (c) 2025, Your Company and contributors
# For license information, please see license.txt

import frappe
from frappe import _

def execute(filters=None):
	if not filters:
		filters = {}

	columns = get_columns(filters)
	data = get_data(filters)

	return columns, data

def get_columns(filters):
	deadstock_only = filters.get("deadstock_only")
	group_by_item_group = filters.get("group_by_item_group")
	
	if deadstock_only:
		return [
            {"label": "Warehouse", "fieldname": "warehouse", "fieldtype": "Link", "options": "Warehouse", "width": 200},
            {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 150},
            {"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 250},
			 {"label": "Movement Status", "fieldname": "movement_status", "fieldtype": "Data", "width": 160},
            {"label": "Qty", "fieldname": "qty", "fieldtype": "Float", "width": 100, "precision": 2},
            {"label": "UOM", "fieldname": "uom", "fieldtype": "Link", "options": "UOM", "width": 80},
            {"label": "Stock Value", "fieldname": "stock_value", "fieldtype": "Currency", "width": 150},
        ]

	elif group_by_item_group:
		return [
			{"label": "Item Group", "fieldname": "item_group", "fieldtype": "Link", "options": "Item Group", "width": 200},
			{"label": "Total Qty", "fieldname": "total_qty", "fieldtype": "Float", "width": 100, "precision": 2},
			{"label": "UOM", "fieldname": "uom", "fieldtype": "Link", "options": "UOM", "width": 60},
			{"label": "Total Stock Value", "fieldname": "total_stock_value", "fieldtype": "Currency", "width": 150},
			{"label": "Received Qty", "fieldname": "received_qty", "fieldtype": "Float", "width": 120, "precision": 2},
			{"label": "Sold Qty", "fieldname": "sold_qty", "fieldtype": "Float", "width": 120, "precision": 2},
			{"label": "Transferred Qty", "fieldname": "transferred_qty", "fieldtype": "Float", "width": 140, "precision": 2},
			{"label": "Status", "fieldname": "movement_status", "fieldtype": "Data", "width": 190}
		]
	else:
		return [
			{"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 120},
			{"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 350},
			{"label": "Warehouse", "fieldname": "warehouse", "fieldtype": "Link", "options": "Warehouse", "width": 150},
			{"label": "Status", "fieldname": "movement_status", "fieldtype": "Data", "width": 190},
			{"label": "Qty", "fieldname": "qty", "fieldtype": "Float", "width": 80, "precision": 2},
			{"label": "UOM", "fieldname": "uom", "fieldtype": "Link", "options": "UOM", "width": 60},
			{"label": "Stock Value", "fieldname": "stock_value", "fieldtype": "Currency", "width": 180},
			{"label": "Received Qty (Period)", "fieldname": "received_qty", "fieldtype": "Float", "width": 190, "precision": 2},
			{"label": "Sold Qty (Period)", "fieldname": "sold_qty", "fieldtype": "Float", "width": 190, "precision": 2},
			{"label": "Transferred Qty (Period)", "fieldname": "transferred_qty", "fieldtype": "Float", "width": 190, "precision": 2},
			{"label": "Last Entry", "fieldname": "last_entry_date", "fieldtype": "Date", "width": 100},
			{"label": "Last Sale", "fieldname": "last_sale_date", "fieldtype": "Date", "width": 100},
			{"label": "Last Transfer", "fieldname": "last_transfer_date", "fieldtype": "Date", "width": 100},
			{"label": "Item Group", "fieldname": "item_group", "fieldtype": "Link", "options": "Item Group", "width": 150},
		]
def get_data(filters):
	deadstock_only = filters.get("deadstock_only")
	from_date = filters.get("from_date")
	to_date = filters.get("to_date")
	warehouse = filters.get("warehouse")
	item_group = filters.get("item_group")
	group_by_item_group = filters.get("group_by_item_group")
	show_dc_only = filters.get("show_dc_only")
	
	WAREHOUSE_TOKO = [
		"STOCK GGS - PTGGS",
		"STOCK GRA - PTGGS",
		"STOCK GHW - PTGGS",
		"STOCK GHL - PTGGS",
		"STOCK GHM - PTGGS",
		"STOCK GHTM - PTGGS",
		"STOCK GHTI - PTGGS",
		"STOCK GHDS - PTGGS",
		"STOCK GHI - PTGGS",
		"STOCK GHPD - PTGGS",
		"STOCK GHKR - PTGGS",
		"STOCK GHTU - PTGGS",
		"STOCK GHGI - PTGGS",
		"STOCK GHSR - PTGGS"
	]

	# Build conditions for Bin and Item
	bin_conditions = ["bin.actual_qty > 0"]
	if show_dc_only:
		bin_conditions.append("bin.warehouse LIKE '%%DC%%'")
	else:
		# hanya tampilkan gudang DC atau STOCK, kecuali user sudah filter warehouse spesifik
		bin_conditions.append("(bin.warehouse LIKE '%%DC%%' OR bin.warehouse LIKE '%%STOCK%%')")
		bin_conditions.append("bin.warehouse NOT LIKE '%%TRANSIT%%'")
		bin_conditions.append("bin.warehouse NOT LIKE '%%SERVICE%%'")
		bin_conditions.append("bin.warehouse NOT LIKE '%%PROMO%%'")
		bin_conditions.append("bin.warehouse NOT LIKE '%%BS%%'")
	if warehouse:
		bin_conditions.append("bin.warehouse = %(warehouse)s")
	if item_group:
		bin_conditions.append("it.item_group = %(item_group)s")
	bin_where = " AND ".join(bin_conditions)


	sle_subquery = """
		SELECT
			item_code,
			warehouse,
			MAX(CASE WHEN actual_qty > 0 AND is_cancelled = 0 AND posting_date BETWEEN %(from_date)s AND %(to_date)s
				AND (
					voucher_type = 'Purchase Receipt' OR
					(voucher_type = 'Stock Entry' AND voucher_no LIKE 'GRN%%') OR
					(voucher_type = 'Stock Reconciliation' AND voucher_no LIKE 'MAT-RECO-%%')
				)
				THEN posting_date END) AS last_entry_date,
			
			SUM(CASE WHEN actual_qty > 0 AND is_cancelled = 0 AND posting_date BETWEEN %(from_date)s AND %(to_date)s
				AND (
					voucher_type = 'Purchase Receipt' OR
					(voucher_type = 'Stock Entry' AND voucher_no LIKE 'GRN%%') OR
					(voucher_type = 'Stock Reconciliation' AND voucher_no LIKE 'MAT-RECO-%%')
				)
				THEN actual_qty ELSE 0 END) AS received_qty,

			MAX(CASE WHEN actual_qty < 0 AND is_cancelled = 0 AND posting_date BETWEEN %(from_date)s AND %(to_date)s
				AND voucher_type IN ('Sales Invoice', 'Delivery Note')
				THEN posting_date END) AS last_sale_date,

			SUM(CASE WHEN actual_qty < 0 AND is_cancelled = 0 AND posting_date BETWEEN %(from_date)s AND %(to_date)s
				AND voucher_type IN ('Sales Invoice', 'Delivery Note')
				THEN actual_qty ELSE 0 END) AS sold_qty,

			MAX(CASE WHEN voucher_type = 'Stock Entry' AND voucher_no LIKE 'TRF%%'
				AND actual_qty < 0 AND is_cancelled = 0 AND posting_date BETWEEN %(from_date)s AND %(to_date)s
				THEN posting_date END) AS last_transfer_date,

			SUM(CASE WHEN voucher_type = 'Stock Entry' AND voucher_no LIKE 'TRF%%'
				AND actual_qty < 0 AND is_cancelled = 0 AND posting_date BETWEEN %(from_date)s AND %(to_date)s
				THEN actual_qty ELSE 0 END) AS transferred_qty

		FROM `tabStock Ledger Entry`
		GROUP BY item_code, warehouse
	"""
	if deadstock_only:
		warehouse_placeholders = ','.join([f"%(wh{i})s" for i in range(len(WAREHOUSE_TOKO))])
		query = f"""
			SELECT
				bin.item_code,
				it.item_name,
				bin.warehouse,
				bin.actual_qty AS qty,
				it.stock_uom AS uom,
				bin.stock_value AS stock_value,
				CASE
					WHEN sle.last_sale_date IS NULL AND sle.last_transfer_date IS NULL THEN
						CASE
							WHEN TIMESTAMPDIFF(MONTH, sle.last_entry_date, CURDATE()) <= 2 THEN 'New Item'
							WHEN TIMESTAMPDIFF(MONTH, sle.last_entry_date, CURDATE()) <= 6 THEN 'Slow Moving'
							ELSE 'Non Moving / Dead Stock'
						END
					ELSE
						CASE
							WHEN TIMESTAMPDIFF(MONTH, sle.last_entry_date, GREATEST(COALESCE(sle.last_sale_date, sle.last_entry_date), COALESCE(sle.last_transfer_date, sle.last_entry_date))) <= 2 THEN 'Fast Moving'
							WHEN TIMESTAMPDIFF(MONTH, sle.last_entry_date, GREATEST(COALESCE(sle.last_sale_date, sle.last_entry_date), COALESCE(sle.last_transfer_date, sle.last_entry_date))) <= 6 THEN 'Slow Moving'
							ELSE 'Non Moving / Dead Stock'
						END
				END AS movement_status
			FROM tabBin bin
			INNER JOIN tabItem it ON bin.item_code = it.name
			LEFT JOIN ({sle_subquery}) sle ON bin.item_code = sle.item_code AND bin.warehouse = sle.warehouse
			WHERE bin.warehouse IN ({warehouse_placeholders})
			AND bin.actual_qty > 0
		"""

		params = {f"wh{i}": wh for i, wh in enumerate(WAREHOUSE_TOKO)}
		params["from_date"] = from_date
		params["to_date"] = to_date

		raw_data = frappe.db.sql(query, params, as_dict=True)

		# Kelompokkan per item
		from collections import defaultdict
		grouped = defaultdict(list)
		for row in raw_data:
			grouped[row.item_code].append(row)

		# Filter hanya item yang semua toko tempat dia ada adalah slow/dead stock
		result = []
		for item_code, rows in grouped.items():
			toko_statuses = [r.movement_status for r in rows]

			# Jika semua toko tempat item ada statusnya slow/dead stock → tampilkan
			# if all(status in ["Slow Moving", "Non Moving / Dead Stock"] for status in toko_statuses):
			if all(status == "Non Moving / Dead Stock" for status in toko_statuses):
				result.extend(rows)

		return result
	# Main query
	if group_by_item_group:
		query = f"""
			SELECT
				it.item_group,
				SUM(bin.actual_qty) as total_qty,
				it.stock_uom as uom,
				SUM(bin.stock_value) as total_stock_value,
				SUM(COALESCE(sle.received_qty, 0)) as received_qty,
				SUM(ABS(COALESCE(sle.sold_qty, 0))) as sold_qty,
				SUM(ABS(COALESCE(sle.transferred_qty, 0))) as transferred_qty,
				CASE
					WHEN SUM(CASE WHEN bin.warehouse LIKE 'DC%%' OR bin.warehouse LIKE 'GGS%%' OR bin.warehouse LIKE 'GRA%%' OR bin.warehouse LIKE '%%GHW' THEN 1 ELSE 0 END) > 0 THEN
						CASE
							WHEN MAX(sle.last_transfer_date) IS NULL THEN
								CASE
									WHEN TIMESTAMPDIFF(MONTH, MAX(sle.last_entry_date), CURDATE()) <= 2 THEN 'New Item'
									WHEN TIMESTAMPDIFF(MONTH, MAX(sle.last_entry_date), CURDATE()) <= 6 THEN 'Slow Moving'
									ELSE 'Non Moving / Dead Stock'
								END
							ELSE
								CASE
									WHEN TIMESTAMPDIFF(MONTH, MAX(sle.last_entry_date), MAX(sle.last_transfer_date)) <= 2 THEN 'Fast Moving'
									WHEN TIMESTAMPDIFF(MONTH, MAX(sle.last_entry_date), MAX(sle.last_transfer_date)) <= 6 THEN 'Slow Moving'
									ELSE 'Non Moving / Dead Stock'
								END
						END
					ELSE
						CASE
							WHEN MAX(sle.last_sale_date) IS NULL THEN
								CASE
									WHEN TIMESTAMPDIFF(MONTH, MAX(sle.last_entry_date), CURDATE()) <= 2 THEN 'New Item'
									WHEN TIMESTAMPDIFF(MONTH, MAX(sle.last_entry_date), CURDATE()) <= 6 THEN 'Slow Moving'
									ELSE 'Non Moving / Dead Stock'
								END
							ELSE
								CASE
									WHEN TIMESTAMPDIFF(MONTH, MAX(sle.last_entry_date), MAX(sle.last_sale_date)) <= 2 THEN 'Fast Moving'
									WHEN TIMESTAMPDIFF(MONTH, MAX(sle.last_entry_date), MAX(sle.last_sale_date)) <= 6 THEN 'Slow Moving'
									ELSE 'Non Moving / Dead Stock'
								END
						END
				END AS movement_status
			FROM tabBin bin
			INNER JOIN tabItem it ON bin.item_code = it.name
			LEFT JOIN ({sle_subquery}) sle ON bin.item_code = sle.item_code AND bin.warehouse = sle.warehouse
			WHERE {bin_where}
			GROUP BY it.item_group
		"""
	else:
		query = f"""
			SELECT
				bin.item_code,
				it.item_name,
				it.item_group,
				bin.warehouse,
				bin.actual_qty as qty,
				it.stock_uom as uom,
				bin.stock_value as stock_value,
				COALESCE(sle.last_entry_date, '2023-12-01') AS last_entry_date,
				sle.last_sale_date,
				COALESCE(sle.last_transfer_date, '2023-12-01') AS last_transfer_date,
				COALESCE(sle.received_qty, 0) as received_qty,
				ABS(COALESCE(sle.sold_qty, 0)) as sold_qty,
				ABS(COALESCE(sle.transferred_qty, 0)) as transferred_qty,
				CASE
					WHEN bin.warehouse LIKE 'DC%%' OR bin.warehouse LIKE 'GGS%%' OR bin.warehouse LIKE 'GRA%%' OR bin.warehouse LIKE '%%GHW' THEN
						CASE
							WHEN COALESCE(sle.last_transfer_date, '2000-01-01') = '2000-01-01' THEN
								CASE
									WHEN TIMESTAMPDIFF(MONTH, sle.last_entry_date, CURDATE()) <= 2 THEN 'New Item'
									WHEN TIMESTAMPDIFF(MONTH, sle.last_entry_date, CURDATE()) <= 6 THEN 'Slow Moving'
									ELSE 'Non Moving / Dead Stock'
								END
							ELSE
								CASE
									WHEN TIMESTAMPDIFF(MONTH, sle.last_entry_date, sle.last_transfer_date) <= 2 THEN 'Fast Moving'
									WHEN TIMESTAMPDIFF(MONTH, sle.last_entry_date, sle.last_transfer_date) <= 6 THEN 'Slow Moving'
									ELSE 'Non Moving / Dead Stock'
								END
						END
					ELSE
						CASE
							WHEN sle.last_sale_date IS NULL THEN
								CASE
									WHEN TIMESTAMPDIFF(MONTH, sle.last_entry_date, CURDATE()) <= 2 THEN 'New Item'
									WHEN TIMESTAMPDIFF(MONTH, sle.last_entry_date, CURDATE()) <= 6 THEN 'Slow Moving'
									ELSE 'Non Moving / Dead Stock'
								END
							ELSE
								CASE
									WHEN TIMESTAMPDIFF(MONTH, sle.last_entry_date, sle.last_sale_date) <= 2 THEN 'Fast Moving'
									WHEN TIMESTAMPDIFF(MONTH, sle.last_entry_date, sle.last_sale_date) <= 6 THEN 'Slow Moving'
									ELSE 'Non Moving / Dead Stock'
								END
						END
				END AS movement_status
			FROM tabBin bin
			INNER JOIN tabItem it ON bin.item_code = it.name
			LEFT JOIN ({sle_subquery}) sle ON bin.item_code = sle.item_code AND bin.warehouse = sle.warehouse
			WHERE {bin_where}
			GROUP BY bin.item_code, bin.warehouse
		"""

	return frappe.db.sql(query, {
		"from_date": from_date,
		"to_date": to_date,
		"warehouse": warehouse,
		"item_group": item_group
	}, as_dict=True)



# import frappe
# from frappe import _

# def execute(filters=None):
#     if not filters:
#         filters = {}

#     columns = get_columns(filters)
#     data = get_data(filters)

#     return columns, data


# def get_columns(filters):
#     group_by_item_group = filters.get("group_by_item_group")

#     if group_by_item_group:
#         return [
#             {"label": "Item Group", "fieldname": "item_group", "fieldtype": "Link", "options": "Item Group", "width": 200},
#             {"label": "Total Qty", "fieldname": "total_qty", "fieldtype": "Float", "width": 100, "precision": 2},
#             {"label": "UOM", "fieldname": "uom", "fieldtype": "Link", "options": "UOM", "width": 60},
#             {"label": "Total Stock Value", "fieldname": "total_stock_value", "fieldtype": "Currency", "width": 150},
#             {"label": "Received Qty", "fieldname": "received_qty", "fieldtype": "Float", "width": 120, "precision": 2},
#             {"label": "Sold Qty", "fieldname": "sold_qty", "fieldtype": "Float", "width": 120, "precision": 2},
#             {"label": "Transferred Qty", "fieldname": "transferred_qty", "fieldtype": "Float", "width": 140, "precision": 2},
#             {"label": "Status", "fieldname": "movement_status", "fieldtype": "Data", "width": 190}
#         ]
#     else:
#         return [
#             {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 120},
#             {"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 350},
#             {"label": "Item Group", "fieldname": "item_group", "fieldtype": "Link", "options": "Item Group", "width": 150},
#             {"label": "Warehouse", "fieldname": "warehouse", "fieldtype": "Link", "options": "Warehouse", "width": 150},
#             {"label": "Status", "fieldname": "movement_status", "fieldtype": "Data", "width": 190},
#             {"label": "Qty", "fieldname": "qty", "fieldtype": "Float", "width": 80, "precision": 2},
#             {"label": "UOM", "fieldname": "uom", "fieldtype": "Link", "options": "UOM", "width": 60},
#             {"label": "Stock Value", "fieldname": "stock_value", "fieldtype": "Currency", "width": 180},
#             {"label": "Received Qty (Period)", "fieldname": "received_qty", "fieldtype": "Float", "width": 190, "precision": 2},
#             {"label": "Sold Qty (Period)", "fieldname": "sold_qty", "fieldtype": "Float", "width": 190, "precision": 2},
#             {"label": "Transferred Qty (Period)", "fieldname": "transferred_qty", "fieldtype": "Float", "width": 190, "precision": 2},
#             {"label": "Last Entry", "fieldname": "last_entry_date", "fieldtype": "Date", "width": 100},
#             {"label": "Last Sale", "fieldname": "last_sale_date", "fieldtype": "Date", "width": 100},
#             {"label": "Last Transfer", "fieldname": "last_transfer_date", "fieldtype": "Date", "width": 100}
#         ]


# def get_data(filters):
#     from_date = filters.get("from_date")
#     to_date = filters.get("to_date")
#     warehouse = filters.get("warehouse")
#     item_group = filters.get("item_group")
#     group_by_item_group = filters.get("group_by_item_group")
#     show_dc_only = filters.get("show_dc_only")

#     conditions = []
#     if show_dc_only:
#         conditions.append("bin.warehouse LIKE 'DC%%'")
#     elif warehouse:
#         conditions.append("bin.warehouse = %(warehouse)s")
#     if item_group:
#         conditions.append("it.item_group = %(item_group)s")
#     conditions.append("bin.actual_qty > 0")

#     where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""

#     query = get_grouped_query() if group_by_item_group else get_detailed_query()

#     return frappe.db.sql(query.format(where_clause=where_clause), {
#         "from_date": from_date,
#         "to_date": to_date,
#         "warehouse": warehouse,
#         "item_group": item_group
#     }, as_dict=True)


# def get_grouped_query():
#     return """
#         SELECT 
#             it.item_group,
#             SUM(bin.actual_qty) as total_qty,
#             it.stock_uom as uom,
#             SUM(bin.stock_value) as total_stock_value,
#             SUM(COALESCE(entry.received_qty, 0)) as received_qty,
#             SUM(COALESCE(ABS(sales.sold_qty), 0)) as sold_qty,
#             SUM(COALESCE(ABS(trans.transferred_qty), 0)) as transferred_qty,
#             CASE
#                 WHEN SUM(CASE 
#                     WHEN bin.warehouse LIKE 'DC%%' OR bin.warehouse LIKE 'GGS%%' 
#                          OR bin.warehouse LIKE 'GRA%%' OR bin.warehouse LIKE '%%GHW' THEN 1 
#                     ELSE 0 END) > 0 THEN
#                     CASE
#                         WHEN MAX(trans.last_transfer_date) IS NULL THEN
#                             CASE
#                                 WHEN TIMESTAMPDIFF(MONTH, MAX(entry.last_entry_date), CURDATE()) <= 2 THEN 'New Item'
#                                 WHEN TIMESTAMPDIFF(MONTH, MAX(entry.last_entry_date), CURDATE()) <= 6 THEN 'Slow Moving'
#                                 ELSE 'Non Moving / Dead Stock'
#                             END
#                         ELSE
#                             CASE
#                                 WHEN TIMESTAMPDIFF(MONTH, MAX(entry.last_entry_date), MAX(trans.last_transfer_date)) <= 2 THEN 'Fast Moving'
#                                 WHEN TIMESTAMPDIFF(MONTH, MAX(entry.last_entry_date), MAX(trans.last_transfer_date)) <= 6 THEN 'Slow Moving'
#                                 ELSE 'Non Moving / Dead Stock'
#                             END
#                     END
#                 ELSE
#                     CASE
#                         WHEN MAX(sales.last_sale_date) IS NULL THEN
#                             CASE
#                                 WHEN TIMESTAMPDIFF(MONTH, MAX(entry.last_entry_date), CURDATE()) <= 2 THEN 'New Item'
#                                 WHEN TIMESTAMPDIFF(MONTH, MAX(entry.last_entry_date), CURDATE()) <= 6 THEN 'Slow Moving'
#                                 ELSE 'Non Moving / Dead Stock'
#                             END
#                         ELSE
#                             CASE
#                                 WHEN TIMESTAMPDIFF(MONTH, MAX(entry.last_entry_date), MAX(sales.last_sale_date)) <= 2 THEN 'Fast Moving'
#                                 WHEN TIMESTAMPDIFF(MONTH, MAX(entry.last_entry_date), MAX(sales.last_sale_date)) <= 6 THEN 'Slow Moving'
#                                 ELSE 'Non Moving / Dead Stock'
#                             END
#                     END
#             END AS movement_status
#         FROM tabBin bin
#         INNER JOIN tabItem it ON bin.item_code = it.name
#         LEFT JOIN (
#             SELECT item_code, warehouse, SUM(actual_qty) as transferred_qty, MAX(posting_date) as last_transfer_date
#             FROM `tabStock Ledger Entry`
#             WHERE voucher_type = 'Stock Entry' AND voucher_no LIKE 'TRF%%'
#             AND actual_qty < 0 AND is_cancelled = 0 AND posting_date BETWEEN %(from_date)s AND %(to_date)s
#             GROUP BY item_code, warehouse
#         ) trans ON bin.item_code = trans.item_code AND bin.warehouse = trans.warehouse
#         LEFT JOIN (
#             SELECT item_code, warehouse, MAX(posting_date) as last_entry_date, SUM(actual_qty) as received_qty
#             FROM `tabStock Ledger Entry`
#             WHERE actual_qty > 0 AND is_cancelled = 0 AND posting_date BETWEEN %(from_date)s AND %(to_date)s
#             AND ((voucher_type = 'Stock Entry' AND voucher_no LIKE 'GRN%%') OR
#                  (voucher_type = 'Stock Reconciliation' AND voucher_no LIKE 'MAT-RECO-%%'))
#             GROUP BY item_code, warehouse
#         ) entry ON bin.item_code = entry.item_code AND bin.warehouse = entry.warehouse
#         LEFT JOIN (
#             SELECT item_code, warehouse, MAX(posting_date) as last_sale_date, SUM(actual_qty) as sold_qty
#             FROM `tabStock Ledger Entry`
#             WHERE actual_qty < 0 AND is_cancelled = 0 AND posting_date BETWEEN %(from_date)s AND %(to_date)s
#             AND voucher_type IN ('Sales Invoice', 'Delivery Note')
#             GROUP BY item_code, warehouse
#         ) sales ON bin.item_code = sales.item_code AND bin.warehouse = sales.warehouse
#         {where_clause}
#         GROUP BY it.item_group
#     """

# def get_detailed_query():
#     return """
#         SELECT 
#             bin.item_code,
#             it.item_name,
#             it.item_group,
#             bin.warehouse,
#             bin.actual_qty as qty,
#             it.stock_uom as uom,
#             bin.stock_value as stock_value,
#             COALESCE(entry.last_entry_date, '2023-12-01') AS last_entry_date,
#             sales.last_sale_date,
#             COALESCE(trans.last_transfer_date, '2023-12-01') AS last_transfer_date,
#             COALESCE(entry.received_qty, 0) as received_qty,
#             COALESCE(ABS(sales.sold_qty), 0) as sold_qty,
#             COALESCE(ABS(trans.transferred_qty), 0) as transferred_qty,
#             CASE
#                 WHEN bin.warehouse LIKE 'DC%%' 
#                     OR bin.warehouse LIKE 'GGS%%' 
#                     OR bin.warehouse LIKE 'GRA%%' 
#                     OR bin.warehouse LIKE '%%GHW' THEN 
#                     CASE
#                         WHEN COALESCE(trans.last_transfer_date, '2000-01-01') = '2000-01-01' THEN
#                             CASE
#                                 WHEN TIMESTAMPDIFF(MONTH, entry.last_entry_date, CURDATE()) <= 2 THEN 'New Item'
#                                 WHEN TIMESTAMPDIFF(MONTH, entry.last_entry_date, CURDATE()) <= 6 THEN 'Slow Moving'
#                                 ELSE 'Non Moving / Dead Stock'
#                             END
#                         ELSE
#                             CASE
#                                 WHEN TIMESTAMPDIFF(MONTH, entry.last_entry_date, trans.last_transfer_date) <= 2 THEN 'Fast Moving'
#                                 WHEN TIMESTAMPDIFF(MONTH, entry.last_entry_date, trans.last_transfer_date) <= 6 THEN 'Slow Moving'
#                                 ELSE 'Non Moving / Dead Stock'
#                             END
#                     END
#                 ELSE
#                     CASE
#                         WHEN sales.last_sale_date IS NULL THEN
#                             CASE
#                                 WHEN TIMESTAMPDIFF(MONTH, entry.last_entry_date, CURDATE()) <= 2 THEN 'New Item'
#                                 WHEN TIMESTAMPDIFF(MONTH, entry.last_entry_date, CURDATE()) <= 6 THEN 'Slow Moving'
#                                 ELSE 'Non Moving / Dead Stock'
#                             END
#                         ELSE
#                             CASE
#                                 WHEN TIMESTAMPDIFF(MONTH, entry.last_entry_date, sales.last_sale_date) <= 2 THEN 'Fast Moving'
#                                 WHEN TIMESTAMPDIFF(MONTH, entry.last_entry_date, sales.last_sale_date) <= 6 THEN 'Slow Moving'
#                                 ELSE 'Non Moving / Dead Stock'
#                             END
#                     END
#             END AS movement_status
#         FROM tabBin bin
#         INNER JOIN tabItem it ON bin.item_code = it.name
#         LEFT JOIN (
#             SELECT 
#                 item_code,
#                 warehouse,
#                 SUM(actual_qty) as transferred_qty,
#                 MAX(posting_date) as last_transfer_date
#             FROM `tabStock Ledger Entry`
#             WHERE 
#                 voucher_type = 'Stock Entry'
#                 AND voucher_no LIKE 'TRF%%'
#                 AND actual_qty < 0
#                 AND is_cancelled = 0
#                 AND posting_date BETWEEN %(from_date)s AND %(to_date)s
#             GROUP BY item_code, warehouse
#         ) trans ON bin.item_code = trans.item_code AND bin.warehouse = trans.warehouse
#         LEFT JOIN (
#             SELECT 
#                 item_code,
#                 warehouse,
#                 MAX(posting_date) as last_entry_date,
#                 SUM(actual_qty) as received_qty
#             FROM `tabStock Ledger Entry`
#             WHERE 
#                 actual_qty > 0
#                 AND is_cancelled = 0
#                 AND posting_date BETWEEN %(from_date)s AND %(to_date)s
#                 AND (
#                     (voucher_type = 'Stock Entry' AND voucher_no LIKE 'GRN%%') OR
#                     (voucher_type = 'Stock Reconciliation' AND voucher_no LIKE 'MAT-RECO-%%')
#                 )
#             GROUP BY item_code, warehouse
#         ) entry ON bin.item_code = entry.item_code AND bin.warehouse = entry.warehouse
#         LEFT JOIN (
#             SELECT 
#                 item_code,
#                 warehouse,
#                 MAX(posting_date) as last_sale_date,
#                 SUM(actual_qty) as sold_qty
#             FROM `tabStock Ledger Entry`
#             WHERE 
#                 actual_qty < 0
#                 AND is_cancelled = 0
#                 AND posting_date BETWEEN %(from_date)s AND %(to_date)s
#                 AND voucher_type IN ('Sales Invoice', 'Delivery Note')
#             GROUP BY item_code, warehouse
#         ) sales ON bin.item_code = sales.item_code AND bin.warehouse = sales.warehouse
#         {where_clause}
#         GROUP BY bin.item_code, bin.warehouse
#     """
