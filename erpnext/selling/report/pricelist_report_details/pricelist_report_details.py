# import frappe

# def execute(filters=None):
# 	if not filters:
# 		filters = {}

# 	columns = get_columns()
# 	data = get_data(filters)
# 	return columns, data


# def get_columns():
# 	return [
# 		{"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 150},
# 		{"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 200},
# 		{"label": "UOM", "fieldname": "uom", "fieldtype": "Link", "options": "UOM", "width": 80},
# 		{"label": "Harga Grosir", "fieldname": "harga_grosir", "fieldtype": "Currency", "width": 120},
# 		{"label": "Harga Langganan", "fieldname": "harga_langganan", "fieldtype": "Currency", "width": 120},
# 		{"label": "Harga Umum", "fieldname": "harga_umum", "fieldtype": "Currency", "width": 120},
# 		{"label": "Harga Beli (Standard Buying)", "fieldname": "harga_beli", "fieldtype": "Currency", "width": 150},
# 	]


# def get_data(filters):
# 	conditions = []
# 	values = {}

# 	if filters.get("item_code"):
# 		conditions.append("i.name LIKE %(item_code)s")
# 		values["item_code"] = f"%{filters.get('item_code')}%"

# 	if filters.get("item_name"):
# 		conditions.append("i.item_name LIKE %(item_name)s")
# 		values["item_name"] = f"%{filters.get('item_name')}%"

# 	wilayah = filters.get("wilayah")
# 	if wilayah:
# 		values["wilayah"] = f"%{wilayah}%"

# 	where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""

# 	# --- Ambil semua item dan semua UOM dari UOM Conversion Detail (kalau ada)
# 	query = f"""
# 		SELECT
# 			i.name AS item_code,
# 			i.item_name,
# 			COALESCE(u.uom, i.stock_uom) AS uom,
# 			IFNULL((
# 				SELECT ip.price_list_rate
# 				FROM `tabItem Price` ip
# 				WHERE ip.item_code = i.name
# 					AND ip.uom = COALESCE(u.uom, i.stock_uom)
# 					AND ip.price_list LIKE '%%Grosir%%'
# 					{"AND ip.price_list LIKE %(wilayah)s" if wilayah else ""}
# 					AND ip.selling = 1
# 				ORDER BY ip.valid_from DESC, ip.creation DESC
# 				LIMIT 1
# 			), 0) AS harga_grosir,
# 			IFNULL((
# 				SELECT ip.price_list_rate
# 				FROM `tabItem Price` ip
# 				WHERE ip.item_code = i.name
# 					AND ip.uom = COALESCE(u.uom, i.stock_uom)
# 					AND ip.price_list LIKE '%%Langganan%%'
# 					{"AND ip.price_list LIKE %(wilayah)s" if wilayah else ""}
# 					AND ip.selling = 1
# 				ORDER BY ip.valid_from DESC, ip.creation DESC
# 				LIMIT 1
# 			), 0) AS harga_langganan,
# 			IFNULL((
# 				SELECT ip.price_list_rate
# 				FROM `tabItem Price` ip
# 				WHERE ip.item_code = i.name
# 					AND ip.uom = COALESCE(u.uom, i.stock_uom)
# 					AND ip.price_list LIKE '%%Umum%%'
# 					{"AND ip.price_list LIKE %(wilayah)s" if wilayah else ""}
# 					AND ip.selling = 1
# 				ORDER BY ip.valid_from DESC, ip.creation DESC
# 				LIMIT 1
# 			), 0) AS harga_umum,
# 			IFNULL(i.standard_rate, 0) AS harga_beli
# 		FROM `tabItem` i
# 		LEFT JOIN `tabUOM Conversion Detail` u ON u.parent = i.name
# 		{where_clause}
# 		ORDER BY i.name, u.uom
# 	"""

# 	data = frappe.db.sql(query, values, as_dict=True)
# 	return data

import frappe

def execute(filters=None):
	if not filters:
		filters = {}

	columns = get_columns()
	data = get_data(filters)
	return columns, data


def get_columns():
	return [
		{"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 120},
		{"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 350},
		{"label": "UOM", "fieldname": "uom", "fieldtype": "Link", "options": "UOM", "width": 80},
		{"label": "Harga Grosir", "fieldname": "harga_grosir", "fieldtype": "Currency", "width": 150},
		{"label": "Harga Langganan", "fieldname": "harga_langganan", "fieldtype": "Currency", "width": 150},
		{"label": "Harga Umum", "fieldname": "harga_umum", "fieldtype": "Currency", "width": 150},
		{"label": "Harga Beli", "fieldname": "harga_beli", "fieldtype": "Currency", "width": 150},
	]


def get_data(filters):
	conditions = []
	values = {}

	if filters.get("item_code"):
		conditions.append("i.name LIKE %(item_code)s")
		values["item_code"] = f"%{filters.get('item_code')}%"

	if filters.get("item_name"):
		conditions.append("i.item_name LIKE %(item_name)s")
		values["item_name"] = f"%{filters.get('item_name')}%"

	wilayah = filters.get("wilayah")
	if wilayah:
		values["wilayah"] = f"%{wilayah}%"

	where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""

	# --- Ambil semua item dan semua UOM dari UOM Conversion Detail (kalau ada)
	query = f"""
		SELECT
			i.name AS item_code,
			i.item_name,
			COALESCE(u.uom, i.stock_uom) AS uom,

			-- Harga Grosir
			IFNULL((
				SELECT ip.price_list_rate
				FROM `tabItem Price` ip
				WHERE ip.item_code = i.name
					AND ip.uom = COALESCE(u.uom, i.stock_uom)
					AND ip.price_list LIKE '%%Grosir%%'
					{"AND ip.price_list LIKE %(wilayah)s" if wilayah else ""}
					AND ip.selling = 1
				ORDER BY ip.valid_from DESC, ip.creation DESC
				LIMIT 1
			), 0) AS harga_grosir,

			-- Harga Langganan
			IFNULL((
				SELECT ip.price_list_rate
				FROM `tabItem Price` ip
				WHERE ip.item_code = i.name
					AND ip.uom = COALESCE(u.uom, i.stock_uom)
					AND ip.price_list LIKE '%%Langganan%%'
					{"AND ip.price_list LIKE %(wilayah)s" if wilayah else ""}
					AND ip.selling = 1
				ORDER BY ip.valid_from DESC, ip.creation DESC
				LIMIT 1
			), 0) AS harga_langganan,

			-- Harga Umum
			IFNULL((
				SELECT ip.price_list_rate
				FROM `tabItem Price` ip
				WHERE ip.item_code = i.name
					AND ip.uom = COALESCE(u.uom, i.stock_uom)
					AND ip.price_list LIKE '%%Umum%%'
					{"AND ip.price_list LIKE %(wilayah)s" if wilayah else ""}
					AND ip.selling = 1
				ORDER BY ip.valid_from DESC, ip.creation DESC
				LIMIT 1
			), 0) AS harga_umum,

			-- Harga Beli (ambil dari Item Price jika ada Standard Buying)
			IFNULL((
				SELECT ip.price_list_rate
				FROM `tabItem Price` ip
				WHERE ip.item_code = i.name
					AND ip.uom = COALESCE(u.uom, i.stock_uom)
					AND ip.price_list LIKE '%%Standard Buying%%'
					AND ip.buying = 1
				ORDER BY ip.valid_from DESC, ip.creation DESC
				LIMIT 1
			), i.standard_rate) AS harga_beli

		FROM `tabItem` i
		LEFT JOIN `tabUOM Conversion Detail` u ON u.parent = i.name
		{where_clause}
		ORDER BY i.name, u.uom
	"""

	data = frappe.db.sql(query, values, as_dict=True)
	return data
