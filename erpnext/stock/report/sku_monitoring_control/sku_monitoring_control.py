import frappe

def execute(filters=None):
	if not filters:
		filters = {}

	item_filter = filters.get("item_code")
	wilayah_filter = filters.get("wilayah")
	kuadran_filter = filters.get("kuadran")
	show_summary = frappe.utils.cint(filters.get("show_summary"))

	if show_summary:
		columns = get_summary_columns()
		data = get_summary_data()
	else:
		columns = get_columns()
		data = get_data(item_filter, wilayah_filter, kuadran_filter)

	return columns, data


# === KOLUMN REPORT NORMAL ===
def get_columns():
	return [
		{"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 120},
		{"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 250},
		{"label": "UOM", "fieldname": "uom", "fieldtype": "Link", "options": "UOM", "width": 60},

		# {"label": "Kuadran Grosir Gtlo", "fieldname": "custom_grosir_gorontalo", "fieldtype": "Data", "width": 140},
		# {"label": "Kuadran Retail Gtlo", "fieldname": "custom_langganan_gorontalo", "fieldtype": "Data", "width": 140},
		{"label": "Kuadran Grtlo", "fieldname": "kuadran_gorontalo", "fieldtype": "Data", "width": 120},
		{"label": "Kuadran Mdo", "fieldname": "custom_manado", "fieldtype": "Data", "width": 120},
		{"label": "SKU Status", "fieldname": "sku_status", "fieldtype": "Data", "width": 100},

		{"label": "DC SBY", "fieldname": "surabaya", "fieldtype": "Data", "width": 90},
		{"label": "DC MKS", "fieldname": "mks", "fieldtype": "Data", "width": 90},
		{"label": "DC IPILO", "fieldname": "ipilo", "fieldtype": "Data", "width": 90},
		{"label": "DC MDO", "fieldname": "mdo", "fieldtype": "Data", "width": 90},

		{"label": "GHW", "fieldname": "ghw", "fieldtype": "Data", "width": 70},
		{"label": "GGS", "fieldname": "ggs", "fieldtype": "Data", "width": 70},
		{"label": "GRA", "fieldname": "gra", "fieldtype": "Data", "width": 70},
		{"label": "GHTM", "fieldname": "ghtm", "fieldtype": "Data", "width": 70},
		{"label": "GHL", "fieldname": "ghl", "fieldtype": "Data", "width": 70},
		{"label": "GHM", "fieldname": "ghm", "fieldtype": "Data", "width": 70},
		{"label": "GHTI", "fieldname": "ghti", "fieldtype": "Data", "width": 70},
		{"label": "GHDS", "fieldname": "ghds", "fieldtype": "Data", "width": 70},
		{"label": "GHI", "fieldname": "ghi", "fieldtype": "Data", "width": 70},
		{"label": "GHPD", "fieldname": "ghpd", "fieldtype": "Data", "width": 70},
		{"label": "GHKR", "fieldname": "ghkr", "fieldtype": "Data", "width": 70},
		{"label": "GHTU", "fieldname": "ghtu", "fieldtype": "Data", "width": 70},
		{"label": "GHSR", "fieldname": "ghsr", "fieldtype": "Data", "width": 70},
		{"label": "GHGI", "fieldname": "ghgi", "fieldtype": "Data", "width": 70},
		{"label": "GHAN", "fieldname": "ghan", "fieldtype": "Data", "width": 70},
		{"label": "GHPE", "fieldname": "ghpe", "fieldtype": "Data", "width": 70},
	]


# === KOLUMN UNTUK SUMMARY ===
def get_summary_columns():
	return [
		{"label": "Warehouse", "fieldname": "warehouse", "fieldtype": "Data", "width": 200},
		{"label": "A", "fieldname": "A", "fieldtype": "Int", "width": 90},
		{"label": "B", "fieldname": "B", "fieldtype": "Int", "width": 90},
		{"label": "C", "fieldname": "C", "fieldtype": "Int", "width": 90},
		{"label": "C-", "fieldname": "C_minus", "fieldtype": "Int", "width": 90},
		{"label": "D", "fieldname": "D", "fieldtype": "Int", "width": 90},
		{"label": "N", "fieldname": "N", "fieldtype": "Int", "width": 90},
	]


# === DATA MODE NORMAL ===
def get_data(item_filter=None, wilayah_filter=None, kuadran_filter=None):
	conditions = """
		INSTR(ti.item_code, 'x') = 0
		AND ti.is_fixed_asset = 0
		AND ti.disabled = 0
	"""
	values = {}

	if item_filter:
		conditions += " AND ti.item_code = %(item_code)s"
		values["item_code"] = item_filter

	if wilayah_filter == "Gorontalo":
		conditions += " AND ti.kuadran_gorontalo IS NOT NULL"
	elif wilayah_filter == "Manado":
		conditions += " AND ti.custom_manado IS NOT NULL"

	if kuadran_filter:
		if wilayah_filter == "Gorontalo":
			conditions += " AND ti.kuadran_gorontalo = %(kuadran)s"
		elif wilayah_filter == "Manado":
			conditions += " AND ti.custom_manado = %(kuadran)s"
		else:
			conditions += """ AND (
				ti.kuadran_gorontalo = %(kuadran)s OR
				ti.custom_manado = %(kuadran)s
			)"""
		values["kuadran"] = kuadran_filter

	warehouses = [
		("surabaya", "SURABAYA GUDANG 1 - PTGGS"),
		("mks", "%DC MAKASSAR%"),
		("ipilo", "%DC IPILO GUDANG%"),
		("mdo", "%DC MANADO GUDANG%"),
		("ghw", "STOCK GHW - PTGGS"),
		("ggs", "STOCK GGS - PTGGS"),
		("gra", "STOCK GRA - PTGGS"),
		("ghtm", "STOCK GHTM - PTGGS"),
		("ghl", "STOCK GHL - PTGGS"),
		("ghm", "STOCK GHM - PTGGS"),
		("ghti", "STOCK GHTI - PTGGS"),
		("ghds", "STOCK GHDS - PTGGS"),
		("ghi", "STOCK GHI - PTGGS"),
		("ghpd", "STOCK GHPD - PTGGS"),
		("ghkr", "STOCK GHKR - PTGGS"),
		("ghtu", "STOCK GHTU - PTGGS"),
		("ghsr", "STOCK GHSR - PTGGS"),
		("ghgi", "STOCK GHGI - PTGGS"),
		("ghan", "STOCK GHAN - PTGGS"),
		("ghpe", "STOCK GHPE - PTGGS"),
	]

	selects, joins = [], []
	for alias, wh in warehouses:
		selects.append(f"COALESCE(FORMAT(tb_{alias}.actual_qty, 2), 'N/A') AS {alias}")
		safe_wh = wh.replace('%', '%%')
		cond = f"warehouse LIKE '{safe_wh}'" if '%' in wh else f"warehouse = '{safe_wh}'"
		joins.append(
			f"LEFT JOIN (SELECT item_code, SUM(actual_qty) AS actual_qty FROM `tabBin` WHERE {cond} GROUP BY item_code) tb_{alias} ON ti.item_code = tb_{alias}.item_code"
		)

	sql_query = f"""
		SELECT
			ti.item_code,
			ti.item_name,
			ti.stock_uom AS uom,
			ti.kuadran_gorontalo,
			ti.custom_grosir_gorontalo,
			ti.custom_langganan_gorontalo,
			ti.custom_manado,
			ti.sku_status,
			{", ".join(selects)}
		FROM `tabItem` ti
		{' '.join(joins)}
		WHERE {conditions}
	"""

	data = frappe.db.sql(sql_query, values=values, as_dict=True)

	for row in data:
		for key, val in row.items():
			if isinstance(val, str) and val.replace('.', '', 1).isdigit():
				num = float(val)
				row[key] = int(num) if num.is_integer() else round(num, 2)
	return data


# === DATA MODE SUMMARY (KUADRAN PER WAREHOUSE) ===
def get_summary_data():
	warehouses = [
		("DC Surabaya", "SURABAYA GUDANG 1 - PTGGS"),
		("DC Makassar", "%DC MAKASSAR%"),
		("DC IPILO", "%DC IPILO%"),
		("DC Manado", "%DC MANADO%"),
		("GHW", "STOCK GHW - PTGGS"),
		("GGS", "STOCK GGS - PTGGS"),
		("GRA", "STOCK GRA - PTGGS"),
		("GHTM", "STOCK GHTM - PTGGS"),
		("GHL", "STOCK GHL - PTGGS"),
		("GHM", "STOCK GHM - PTGGS"),
		("GHTI", "STOCK GHTI - PTGGS"),
		("GHDS", "STOCK GHDS - PTGGS"),
		("GHI", "STOCK GHI - PTGGS"),
		("GHPD", "STOCK GHPD - PTGGS"),
		("GHKR", "STOCK GHKR - PTGGS"),
		("GHTU", "STOCK GHTU - PTGGS"),
		("GHSR", "STOCK GHSR - PTGGS"),
		("GHGI", "STOCK GHGI - PTGGS"),
		("GHAN", "STOCK GHAN - PTGGS"),
		("GHPE", "STOCK GHPE - PTGGS"),
	]

	# warehouse yang pakai KUADRAN MANADO
	manado_group = {"DC Manado", "GHPD", "GHKR", "GHTU", "GHSR", "GHGI"}

	result = []

	for label, wh in warehouses:
		cond = f"warehouse LIKE '{wh.replace('%', '%%')}'" if '%' in wh else f"warehouse = '{wh}'"

		# pilih field kuadran yang benar
		if label in manado_group:
			kuadran = "ti.custom_manado"
		else:
			kuadran = "ti.custom_grosir_gorontalo"

		query = f"""
			SELECT 
				SUM({kuadran}='A') AS A,
				SUM({kuadran}='B') AS B,
				SUM({kuadran}='C') AS C,
				SUM({kuadran}='C-') AS C_minus,
				SUM({kuadran}='D') AS D,
				SUM({kuadran}='N') AS N
			FROM `tabItem` ti
			INNER JOIN `tabBin` tb ON tb.item_code = ti.item_code
			WHERE {cond} 
			  AND tb.actual_qty > 0
		"""

		row = frappe.db.sql(query, as_dict=True)[0]
		row["warehouse"] = label
		result.append(row)

	return result

# def get_summary_data():
#     warehouses = [
#         ("DC Surabaya", "SURABAYA GUDANG 1 - PTGGS"),
#         ("DC Makassar", "%DC MAKASSAR%"),
#         ("DC IPILO", "%DC IPILO%"),
#         ("DC Manado", "%DC MANADO%"),
#         ("GHW", "STOCK GHW - PTGGS"),
#         ("GGS", "STOCK GGS - PTGGS"),
#         ("GRA", "STOCK GRA - PTGGS"),
#         ("GHTM", "STOCK GHTM - PTGGS"),
#         ("GHL", "STOCK GHL - PTGGS"),
#         ("GHM", "STOCK GHM - PTGGS"),
#         ("GHTI", "STOCK GHTI - PTGGS"),
#         ("GHDS", "STOCK GHDS - PTGGS"),
#         ("GHI", "STOCK GHI - PTGGS"),
#         ("GHPD", "STOCK GHPD - PTGGS"),
#         ("GHKR", "STOCK GHKR - PTGGS"),
#         ("GHTU", "STOCK GHTU - PTGGS"),
#         ("GHSR", "STOCK GHSR - PTGGS"),
#         ("GHGI", "STOCK GHGI - PTGGS"),
#         ("GHAN", "STOCK GHAN - PTGGS"),
#	      ("GHPE", "STOCK GHPE - PTGGS"),
#     ]

#     # Warehouse yang wajib pakai custom_manado
#     manado_warehouses = [
#         "STOCK GHPD - PTGGS",
#         "STOCK GHKR - PTGGS",
#         "STOCK GHTU - PTGGS",
#         "STOCK GHSR - PTGGS",
#         "STOCK GHGI - PTGGS",
#     ]

#     result = []

#     for label, wh in warehouses:

#         # Tentukan kuadran berdasarkan mapping
#         if wh in manado_warehouses or "%DC MANADO%" in wh:
#             kuadran_field = "custom_manado"
#         else:
#             kuadran_field = "custom_grosir_gorontalo"

#         # Kondisi warehouse
#         cond = f"tb.warehouse LIKE '{wh.replace('%', '%%')}'" if '%' in wh else f"tb.warehouse = '{wh}'"

#         # Query kuadran summary
#         query = f"""
#             SELECT 
#                 SUM(ti.{kuadran_field}='A') AS A,
#                 SUM(ti.{kuadran_field}='B') AS B,
#                 SUM(ti.{kuadran_field}='C') AS C,
#                 SUM(ti.{kuadran_field}='C-') AS C_minus,
#                 SUM(ti.{kuadran_field}='D') AS D,
#                 SUM(ti.{kuadran_field}='N') AS N
#             FROM `tabItem` ti
#             INNER JOIN `tabBin` tb ON tb.item_code = ti.item_code
#             WHERE {cond} AND tb.actual_qty > 0
#         """

#         row = frappe.db.sql(query, as_dict=True)[0]
#         row["warehouse"] = label
#         result.append(row)

#     return result
