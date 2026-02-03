# import frappe
# from frappe.utils import getdate

# def execute(filters=None):
# 	if not filters:
# 		filters = {}

# 	area = filters.get("area")
# 	from_date = filters.get("from_date")
# 	to_date = filters.get("to_date")
# 	item_code = filters.get("item_code")

# 	# === Mapping Area ke Warehouse ===
# 	area_mapping = {
# 		"Gorontalo": [
# 			("%DC IPILO%", "%DC IPILO%"),
# 			("GHW", "STOCK GHW - PTGGS"),
# 			("GGS", "STOCK GGS - PTGGS"),
# 			("GRA", "STOCK GRA - PTGGS"),
# 			("GHTM", "STOCK GHTM - PTGGS"),
# 			("GHL", "STOCK GHL - PTGGS"),
# 			("GHM", "STOCK GHM - PTGGS"),
# 			("GHTI", "STOCK GHTI - PTGGS"),
# 			("GHDS", "STOCK GHDS - PTGGS"),
# 			("GHI", "STOCK GHI - PTGGS"),
# 		],
# 		"Manado": [
# 			("%DC MANADO%", "%DC MANADO%"),
# 			("GHPD", "STOCK GHPD - PTGGS"),
# 			("GHKR", "STOCK GHKR - PTGGS"),
# 			("GHTU", "STOCK GHTU - PTGGS"),
# 			("GHSR", "STOCK GHSR - PTGGS"),
# 			("GHGI", "STOCK GHGI - PTGGS"),
# 		],
# 		"Makassar": [
# 			("%DC MAKASSAR%", "%DC MAKASSAR%"),
# 			("GHAN", "STOCK GHAN - PTGGS"),
# 		],
# 	}

# 	warehouse_map = dict(area_mapping.get(area, []))

# 	# === Kolom Dinamis Berdasarkan Area ===
# 	columns = [
# 		{"label": "Item Code", "fieldname": "item_code", "fieldtype": "Data", "width": 130},
# 		{"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 220},
# 	]

# 	# Tambahkan kolom berdasarkan warehouse area
# 	for short, wh in area_mapping.get(area, []):
# 		columns.append({
# 			"label": short,
# 			"fieldname": short.lower(),
# 			"fieldtype": "Float",
# 			"precision": 0,
# 			"width": 90,
# 		})

# 	# Kolom tambahan
# 	columns += [
# 		{"label": "Total Sold Qty", "fieldname": "total_sold_qty", "fieldtype": "Float", "width": 120},
# 		{"label": "Avg Inventory", "fieldname": "avg_inventory", "fieldtype": "Float", "width": 120},
# 		{"label": "Turnover Ratio", "fieldname": "turnover_ratio", "fieldtype": "Float", "width": 120},
# 		{"label": "Days to Sell", "fieldname": "days_to_sell", "fieldtype": "Float", "width": 120},
# 	]

# 	# === Query Sales Data ===
# 	sales_conditions = f"AND sii.item_code = '{item_code}'" if item_code else ""
# 	sales_data = frappe.db.sql(f"""
# 		SELECT
# 			sii.item_code,
# 			SUM(sii.qty) as sold_qty,
# 			si.set_warehouse
# 		FROM
# 			`tabSales Invoice Item` sii
# 			JOIN `tabSales Invoice` si ON si.name = sii.parent
# 		WHERE
# 			si.docstatus = 1
# 			AND si.posting_date BETWEEN %s AND %s
# 			{sales_conditions}
# 		GROUP BY sii.item_code, si.set_warehouse
# 	""", (from_date, to_date), as_dict=True)

# 	sales_map = {}
# 	for s in sales_data:
# 		if s.set_warehouse not in sales_map:
# 			sales_map[s.set_warehouse] = {}
# 		sales_map[s.set_warehouse][s.item_code] = s.sold_qty

# 	# === Ambil Stock Saat Ini (tabBin) ===
# 	bin_conditions = f"AND item_code = '{item_code}'" if item_code else ""
# 	bin_data = frappe.db.sql(f"""
# 		SELECT
# 			item_code,
# 			warehouse,
# 			actual_qty
# 		FROM
# 			`tabBin`
# 		WHERE
# 			actual_qty > 0
# 			{bin_conditions}
# 	""", as_dict=True)

# 	inv_map = {}
# 	for b in bin_data:
# 		if b.warehouse not in inv_map:
# 			inv_map[b.warehouse] = {}
# 		inv_map[b.warehouse][b.item_code] = b.actual_qty

# 	# === Satukan Data per Item ===
# 	# === Satukan Data per Item ===
# 	item_codes = set()
# 	for s in sales_data:
# 		item_codes.add(s.item_code)
# 	for b in bin_data:
# 		item_codes.add(b.item_code)

# 	# Hitung selisih hari antara from_date dan to_date
# 	days_range = (getdate(to_date) - getdate(from_date)).days or 1

# 	data = []
# 	for code in item_codes:
# 		item = frappe.db.get_value("Item", code, ["item_name"], as_dict=True)
# 		row = {"item_code": code, "item_name": item.item_name if item else ""}

# 		total_sold = 0
# 		total_inv = 0

# 		# Loop setiap warehouse area
# 		for short, wh in area_mapping.get(area, []):
# 			sold_qty = sales_map.get(wh, {}).get(code, 0)
# 			stock_qty = inv_map.get(wh, {}).get(code, 0)
# 			row[short.lower()] = sold_qty
# 			total_sold += sold_qty
# 			total_inv += stock_qty

# 		# Hitung metric
# 		avg_inventory = (total_inv + total_sold) / 2 if total_inv else 0
# 		turnover_ratio = (total_sold / avg_inventory) if avg_inventory else 0
# 		days_to_sell = (days_range / turnover_ratio) if turnover_ratio else 0

# 		row.update({
# 			"total_sold_qty": total_sold,
# 			"avg_inventory": avg_inventory,
# 			"turnover_ratio": turnover_ratio,
# 			"days_to_sell": days_to_sell
# 		})
# 		data.append(row)
# 	return columns, data

import frappe
from frappe.utils import getdate

def execute(filters=None):
	if not filters:
		filters = {}

	area = filters.get("area")
	from_date = filters.get("from_date")
	to_date = filters.get("to_date")
	item_code = filters.get("item_code")

	# === Mapping Area ke Warehouse ===
	area_mapping = {
		"Gorontalo": [
			("%DC IPILO%", "%DC IPILO GUDANG%"),
			("GHW", "%GHW%"),
			("GGS", "%GGS%"),
			("GRA", "%GRA%"),
			("GHTM", "%GHTM%"),
			("GHL", "%GHL%"),
			("GHM", "%GHM%"),
			("GHTI", "%GHTI%"),
			("GHDS", "%GHDS%"),
			("GHI", "%GHI%"),
		],
		"Manado": [
			("%DC MANADO%", "%DC MANADO%"),
			("GHPD", "%GHPD%"),
			("GHKR", "%GHKR%"),
			("GHTU", "%GHTU%"),
			("GHSR", "%GHSR%"),
			("GHGI", "%GHGI%"),
		],
		"Makassar": [
			("%DC MAKASSAR%", "%DC MAKASSAR%"),
			("GHAN", "%GHAN%"),
		],
	}

	# === Kolom Report ===
	columns = [
		{"label": "Item Code", "fieldname": "item_code", "fieldtype": "Data", "width": 130},
		{"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 220},
	]

	# Kolom toko (tanpa DC)
	for short, wh_pattern in area_mapping.get(area, []):
		if not short.startswith("%"):
			columns.append({
				"label": short,
				"fieldname": short.lower(),
				"fieldtype": "Float",
				"precision": 0,
				"width": 90,
			})

	# Kolom tambahan
	columns += [
		{"label": "Total Sold Qty", "fieldname": "total_sold_qty", "fieldtype": "Float", "width": 120},
		{"label": "DC Stock", "fieldname": "dc_stock", "fieldtype": "Float", "width": 120},
		{"label": "Avg Inventory", "fieldname": "avg_inventory", "fieldtype": "Float", "width": 120},
		{"label": "Turnover Ratio", "fieldname": "turnover_ratio", "fieldtype": "Float", "width": 120},
		{"label": "Days to Sell", "fieldname": "days_to_sell", "fieldtype": "Float", "width": 120},
	]

	# === Query Sales Data dari Sales Invoice Item ===
	sales_conditions = f"AND sii.item_code = '{item_code}'" if item_code else ""
	sales_data = frappe.db.sql(f"""
		SELECT
			sii.item_code,
			sii.warehouse,
			SUM(sii.qty) AS sold_qty
		FROM
			`tabSales Invoice Item` sii
			JOIN `tabSales Invoice` si ON si.name = sii.parent
		WHERE
			si.docstatus = 1
			AND si.posting_date BETWEEN %s AND %s
			{sales_conditions}
		GROUP BY sii.item_code, sii.warehouse
	""", (from_date, to_date), as_dict=True)

	# Simpan hasil penjualan ke dalam map
	sales_map = {}
	for s in sales_data:
		sales_map.setdefault(s.warehouse, {})[s.item_code] = s.sold_qty

	# === Ambil Stok DC dari tabBin ===
	dc_pattern = area_mapping.get(area, [])[0][1] if area_mapping.get(area) else ""
	dc_condition = f"AND item_code = '{item_code}'" if item_code else ""
	dc_data = frappe.db.sql(f"""
		SELECT
			item_code,
			SUM(actual_qty) AS dc_stock
		FROM
			`tabBin`
		WHERE
			warehouse LIKE %s
			{dc_condition}
		GROUP BY item_code
	""", (dc_pattern,), as_dict=True)

	dc_map = {d.item_code: d.dc_stock for d in dc_data}

	# === Kumpulkan semua item unik ===
	item_codes = {s.item_code for s in sales_data} | {d.item_code for d in dc_data}
	days_range = (getdate(to_date) - getdate(from_date)).days or 1

	data = []
	for code in item_codes:
		item_name = frappe.db.get_value("Item", code, "item_name")
		row = {"item_code": code, "item_name": item_name or ""}
		total_sold = 0
		dc_stock = dc_map.get(code, 0)

		# Hitung per toko
		for short, wh_pattern in area_mapping.get(area, []):
			if short.startswith("%"):
				continue

			sold_qty = sum(
				s.sold_qty for s in sales_data
				if s.item_code == code
				and s.warehouse
				and wh_pattern.strip('%').upper() in s.warehouse.upper()
			)
			row[short.lower()] = sold_qty
			total_sold += sold_qty

		# Hitung metrik
		avg_inventory = (dc_stock + total_sold) / 2
		turnover_ratio = (total_sold / avg_inventory) if avg_inventory else 0
		days_to_sell = (days_range / turnover_ratio) if turnover_ratio else 0

		row.update({
			"total_sold_qty": total_sold,
			"dc_stock": dc_stock,
			"avg_inventory": avg_inventory,
			"turnover_ratio": turnover_ratio,
			"days_to_sell": days_to_sell,
		})
		data.append(row)

	return columns, data
