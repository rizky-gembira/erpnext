
# import frappe

# def execute(filters=None):
# 	if not filters:
# 		filters = {}

# 	area = filters.get("area")
# 	if not area:
# 		frappe.throw("Silakan pilih area terlebih dahulu.")

# 	# 1. Ambil semua item_code yang memiliki Competitor Price
# 	items_with_competitor = frappe.db.sql("""
# 		SELECT DISTINCT ip.item_code
# 		FROM `tabItem Price` ip
# 		JOIN `tabCompetitor Prices` cp ON cp.parent = ip.name
# 		WHERE ip.price_list LIKE %s
# 	""", (f"%{area}%",), as_dict=True)

# 	if not items_with_competitor:
# 		return [], []

# 	item_codes = [d.item_code for d in items_with_competitor]

# 	# 2. Ambil semua Item Price dari item yang ditemukan (untuk area terkait)
# 	price_list_acuan = filters.get("price_list_acuan")
# 	if not price_list_acuan:
# 		frappe.throw("Silakan pilih harga acuan terlebih dahulu.")

# 	item_prices = frappe.db.sql("""
# 		SELECT
# 			ip.name AS item_price_name,
# 			ip.item_code,
# 			i.item_name,
# 			ip.price_list,
# 			ip.price_list_rate
# 		FROM `tabItem Price` ip
# 		LEFT JOIN `tabItem` i ON i.name = ip.item_code
# 		JOIN `tabCompetitor Prices` cp ON cp.parent = ip.name
# 		WHERE ip.item_code IN %(item_codes)s
# 		AND ip.price_list = %(price_list_acuan)s
# 		AND ip.selling = 1
# 		GROUP BY ip.name
# 	""", {
# 		"item_codes": item_codes,
# 		"price_list_acuan": price_list_acuan
# 	}, as_dict=True)

# 	# 3. Ambil Competitor Prices untuk item terkait
# 	competitor_prices = frappe.db.sql("""
# 		SELECT
# 			ip.item_code,
# 			cp.competitor_name,
# 			cp.competitor_price AS competitor_price,
# 			cp.last_checked
# 		FROM `tabItem Price` ip
# 		JOIN `tabCompetitor Prices` cp ON cp.parent = ip.name
# 		WHERE ip.item_code IN %(item_codes)s
# 		AND ip.price_list LIKE %(area_pattern)s
# 	""", {
# 		"item_codes": item_codes,
# 		"area_pattern": f"%{area}%"
# 	}, as_dict=True)

# 	# 3.5 Ambil Harga Beli
# 	harga_beli_list = frappe.db.sql("""
# 		SELECT
# 			ip.item_code,
# 			ip.price_list_rate
# 		FROM `tabItem Price` ip
# 		WHERE ip.item_code IN %(item_codes)s
# 		AND ip.buying = 1
# 	""", {"item_codes": item_codes}, as_dict=True)

# 	# 4. Bangun struktur data
# 	data_map = {}
# 	price_lists = set()
# 	competitors = set()
# 	internal_price_map = {}

# 	for row in item_prices:
# 		key = row.item_code
# 		if key not in data_map:
# 			data_map[key] = {
# 				"item_code": row.item_code,
# 				"item_name": row.item_name
# 			}
# 		data_map[key][f"Harga {row.price_list}"] = row.price_list_rate
# 		internal_price_map[key] = row.price_list_rate  # Simpan harga kita
# 		price_lists.add(row.price_list)

# 	for row in competitor_prices:
# 		key = row.item_code
# 		if key not in data_map:
# 			continue

# 		comp_price = row.competitor_price
# 		internal_price = internal_price_map.get(key)

# 		data_map[key][row.competitor_name] = comp_price
# 		data_map[key][f"Last Checked ({row.competitor_name})"] = row.last_checked if row.last_checked else ""
# 		competitors.add(row.competitor_name)

# 		# Hitung selisih harga
# 		if internal_price:
# 			diff_value = comp_price - internal_price
# 			diff_pct = (diff_value / internal_price * 100) if internal_price else 0

# 			# Tampilkan warna merah jika harga kompetitor lebih murah
# 			diff_value_str = (
# 				f"<span style='color:red'>{diff_value:,.2f}</span>" if diff_value < 0 else f"{diff_value:,.2f}"
# 			)
# 			diff_pct_str = (
# 				f"<span style='color:red'>{diff_pct:.1f}%</span>" if diff_pct < 0 else f"{diff_pct:.1f}%"
# 			)

# 			data_map[key][f"Selisih (Rp) {row.competitor_name}"] = diff_value_str
# 			data_map[key][f"Selisih (%) {row.competitor_name}"] = diff_pct_str

# 	# Mapping Harga Beli
# 	harga_beli_map = {d.item_code: d.price_list_rate for d in harga_beli_list}
# 	for key in data_map.keys():
# 		data_map[key]["harga_beli"] = harga_beli_map.get(key, 0)

# 	# 5. Susun kolom
# 	columns = [
# 		{"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 120},
# 		{"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 200},
# 		# {"label": "Harga Beli", "fieldname": "harga_beli", "fieldtype": "Currency", "width": 120},
# 	]

# 	for pl in sorted(price_lists):
# 		columns.append({
# 			"label": f"Harga {pl}",
# 			"fieldname": f"Harga {pl}",
# 			"fieldtype": "Currency",
# 			"width": 120
# 		})

# 	for comp in sorted(competitors):
# 		columns.append({
# 			"label": comp,
# 			"fieldname": comp,
# 			"fieldtype": "Currency",
# 			"width": 120
# 		})
# 		columns.append({
# 			"label": f"Last Checked ({comp})",
# 			"fieldname": f"Last Checked ({comp})",
# 			"fieldtype": "Date",
# 			"width": 120
# 		})
# 		columns.append({
# 			"label": f"Selisih (Rp) {comp}",
# 			"fieldname": f"Selisih (Rp) {comp}",
# 			"fieldtype": "Data",
# 			"width": 120
# 		})
# 		columns.append({
# 			"label": f"Selisih (%) {comp}",
# 			"fieldname": f"Selisih (%) {comp}",
# 			"fieldtype": "Data",
# 			"width": 120
# 		})

# 	data = list(data_map.values())
# 	return columns, data


# ----------------- Ikky V1 -----------------

# import frappe

# def execute(filters=None):
#     area = filters.get("area")
#     if not area:
#         return [], []

#     # ----------------------------------------
#     # 1. GET DISTINCT COMPETITORS FOR THIS AREA
#     # ----------------------------------------
#     competitors = frappe.get_all(
#         "Competitor Price Detail",
#         filters={"area": area},
#         fields=["distinct competitor_name as competitor"]
#     )
#     competitor_list = [c.competitor for c in competitors]

#     # ----------------------------------------
#     # 2. FIXED + DYNAMIC COLUMNS
#     # ----------------------------------------
#     columns = [
#         {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 140},
#         {"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 200},
#         {"label": "UOM", "fieldname": "uom", "fieldtype": "Link", "options": "UOM", "width": 80},
#         {"label": "Umum", "fieldname": "umum", "fieldtype": "Currency", "width": 110},
#         {"label": "Langganan", "fieldname": "langganan", "fieldtype": "Currency", "width": 110},
#         {"label": "Grosir", "fieldname": "grosir", "fieldtype": "Currency", "width": 110},
#     ]

#     for comp in competitor_list:
#         columns.append({
#             "label": comp,
#             "fieldname": frappe.scrub(comp),
#             "fieldtype": "Currency",
#             "width": 110
#         })

#     # ----------------------------------------
#     # 3. READ ALL COMPETITOR ROWS
#     # ----------------------------------------
#     competitor_rows = frappe.db.sql("""
#         SELECT
#             cpd.competitor_name,
#             cpd.area,
#             cpd.uom AS competitor_uom,
#             cpd.competitor_price,
#             cp.item_code,
#             cp.item_name
#         FROM `tabCompetitor Price Detail` cpd
#         INNER JOIN `tabCompetitor Price` cp
#             ON cp.name = cpd.parent
#         WHERE cpd.area = %s
#     """, (area,), as_dict=True)

#     if not competitor_rows:
#         return columns, []

#     # Only these pairs should appear in final report
#     competitor_keys = {(row.item_code, row.competitor_uom) for row in competitor_rows}

#     # competitor_map[(item_code, uom)] → { competitor_name: price }
#     competitor_map = {}
#     for row in competitor_rows:
#         key = (row.item_code, row.competitor_uom)
#         if key not in competitor_map:
#             competitor_map[key] = {}
#         competitor_map[key][row.competitor_name] = row.competitor_price

#     # ----------------------------------------
#     # 4. FETCH ITEM PRICES ONLY FOR THOSE UOM PAIRS
#     # ----------------------------------------
#     area_cap = area.title()
#     price_lists = [
#         f"Umum {area_cap}",
#         f"Langganan {area_cap}",
#         f"Grosir {area_cap}"
#     ]

#     item_prices = frappe.db.sql("""
#         SELECT
#             ip.item_code,
#             ip.item_name,
#             ip.uom,
#             ip.price_list,
#             ip.price_list_rate
#         FROM `tabItem Price` ip
#         WHERE (ip.item_code, ip.uom) IN %(pairs)s
#           AND ip.price_list IN %(price_lists)s
#     """, {
#         "pairs": tuple(competitor_keys),
#         "price_lists": tuple(price_lists)
#     }, as_dict=True)

#     # base_price_map[(item_code, uom)]
#     base_price_map = {}
#     for row in item_prices:
#         key = (row.item_code, row.uom)
#         if key not in base_price_map:
#             base_price_map[key] = {
#                 "item_code": row.item_code,
#                 "item_name": row.item_name,
#                 "uom": row.uom,
#                 "umum": None,
#                 "langganan": None,
#                 "grosir": None
#             }

#         pl = row.price_list.lower()
#         if "umum" in pl:
#             base_price_map[key]["umum"] = row.price_list_rate
#         elif "langganan" in pl:
#             base_price_map[key]["langganan"] = row.price_list_rate
#         elif "grosir" in pl:
#             base_price_map[key]["grosir"] = row.price_list_rate

#     # ----------------------------------------
#     # 5. ENSURE EVERY COMPETITOR ROW HAS A BASE ROW
#     # ----------------------------------------
#     for (item_code, uom) in competitor_keys:
#         if (item_code, uom) not in base_price_map:
#             sample = next(r for r in competitor_rows if r.item_code == item_code and r.competitor_uom == uom)
#             base_price_map[(item_code, uom)] = {
#                 "item_code": item_code,
#                 "item_name": sample.item_name,
#                 "uom": uom,
#                 "umum": None,
#                 "langganan": None,
#                 "grosir": None
#             }

#     # ----------------------------------------
#     # 6. BUILD FINAL DATA: ONLY COMPETITOR UOM ROWS
#     # ----------------------------------------
#     data = []

#     for key in competitor_keys:  # <-- only these UOMs allowed
#         row = base_price_map[key].copy()

#         for comp in competitor_list:
#             comp_key = frappe.scrub(comp)
#             row[comp_key] = competitor_map.get(key, {}).get(comp)

#         data.append(row)

#     return columns, data


# ----------------- Ikky V2 -----------------

# import frappe
# from frappe.utils import cint, flt

# def execute(filters=None):
#     if not filters:
#         filters = {}

#     area = filters.get("area")
#     if not area:
#         return [], []

#     # normalize comparation_mode (could be '1', 1, True, '0', etc.)
#     comparation_mode = bool(filters.get("comparation_mode") and str(filters.get("comparation_mode")) not in ("0", "False", "false", ""))

#     # normalize selected competitors: can be [] (list), "A,B" (string), or None
#     selected_competitors = []
#     comp_filter = filters.get("competitor")
#     if comp_filter:
#         if isinstance(comp_filter, (list, tuple)):
#             selected_competitors = [c for c in comp_filter if c]
#         elif isinstance(comp_filter, str):
#             # MultiSelectList sometimes passes a JSON array string or comma-separated string.
#             try:
#                 # try json-like list string: '["A","B"]'
#                 import json
#                 parsed = json.loads(comp_filter)
#                 if isinstance(parsed, (list, tuple)):
#                     selected_competitors = [c for c in parsed if c]
#                 else:
#                     # fallback to comma split
#                     selected_competitors = [c.strip() for c in comp_filter.split(",") if c.strip()]
#             except Exception:
#                 selected_competitors = [c.strip() for c in comp_filter.split(",") if c.strip()]

#     # ----------------------------------------
#     # 1) Read competitor detail rows (correct field names)
#     # ----------------------------------------
#     competitor_rows = frappe.db.sql("""
#         SELECT
#             cpd.parent AS parent_doc,
#             cpd.competitor_name,
#             cpd.area,
#             cpd.uom AS competitor_uom,
#             cpd.competitor_price,
#             cp.item_code,
#             cp.item_name
#         FROM `tabCompetitor Price Detail` cpd
#         INNER JOIN `tabCompetitor Price` cp
#             ON cp.name = cpd.parent
#         WHERE cpd.area = %s
#     """, (area,), as_dict=True)

#     if not competitor_rows:
#         # no competitor data for area
#         # still return base columns so report UI doesn't break
#         columns = _build_columns([])
#         return columns, []

#     # build set of distinct competitors and item/uom keys
#     competitors_set = {r.competitor_name for r in competitor_rows if r.competitor_name}
#     # if selected_competitors supplied and comparation_mode ON, filter down later
#     # build mapping key = (item_code, uom)
#     competitor_keys = {(r.item_code, r.competitor_uom) for r in competitor_rows if r.item_code and r.competitor_uom}
#     item_codes = {k[0] for k in competitor_keys}

#     # Build competitor_map: (item_code, uom) -> { competitor_name: price }
#     competitor_map = {}
#     for r in competitor_rows:
#         key = (r.item_code, r.competitor_uom)
#         competitor_map.setdefault(key, {})
#         competitor_map[key][r.competitor_name] = r.competitor_price

#     # Determine which competitor columns to use
#     if comparation_mode and selected_competitors:
#         # keep order of selected_competitors but filter out unknown values
#         competitors_used = [c for c in selected_competitors if c in competitors_set]
#     else:
#         competitors_used = sorted(list(competitors_set))

#     # ----------------------------------------
#     # 2) Build price list names per area (uses your earlier mapping logic)
#     # ----------------------------------------
#     def area_price_name(area_val, level):
#         # area_val is like "GORONTALO", "MANADO"... we create "Umum Gorontalo" etc.
#         return f"{level} {area_val.title()}"

#     price_levels = ["Umum", "Langganan", "Grosir"]
#     price_lists = [area_price_name(area, lvl) for lvl in price_levels]

#     # ----------------------------------------
#     # 3) Fetch Item Price rows for item_codes and relevant price lists
#     #    We'll map by (item_code, uom) and price_list type
#     # ----------------------------------------
#     base_price_map = {}  # (item_code, uom) -> { "item_code", "item_name", "uom", "Umum":..., ... }
#     if item_codes:
#         # fetch item prices for these item_codes and the price_lists only
#         item_prices = frappe.db.sql("""
#             SELECT item_code, item_name, uom, price_list, price_list_rate
#             FROM `tabItem Price`
#             WHERE item_code IN %s
#               AND price_list IN %s
#         """, (tuple(item_codes), tuple(price_lists)), as_dict=True)

#         # reverse map price_list -> level name (Umum/Langganan/Grosir)
#         price_list_to_level = {area_price_name(area, lvl): lvl for lvl in price_levels}

#         for ip in item_prices:
#             key = (ip.item_code, ip.uom)
#             base_price_map.setdefault(key, {
#                 "item_code": ip.item_code,
#                 "item_name": ip.item_name,
#                 "uom": ip.uom,
#                 "Umum": None,
#                 "Langganan": None,
#                 "Grosir": None
#             })
#             level = price_list_to_level.get(ip.price_list)
#             if level:
#                 base_price_map[key][level] = ip.price_list_rate

#     # Ensure every competitor (item_code, uom) has a base entry (fill item_name from competitor row)
#     for (item_code, uom) in competitor_keys:
#         if (item_code, uom) not in base_price_map:
#             # find a sample row for item_name
#             sample = next((r for r in competitor_rows if r.item_code == item_code and r.competitor_uom == uom), None)
#             base_price_map[(item_code, uom)] = {
#                 "item_code": item_code,
#                 "item_name": sample.item_name if sample else "",
#                 "uom": uom,
#                 "Umum": None,
#                 "Langganan": None,
#                 "Grosir": None
#             }

#     # ----------------------------------------
#     # 4) Build columns and rows
#     # ----------------------------------------
#     columns = _build_columns(competitors_used)

#     data = []
#     # We only iterate over competitor_keys (so Item Price only rows won't appear)
#     for key in sorted(competitor_keys):
#         item_code, uom = key
#         # which competitors have values for this key?
#         comp_values = competitor_map.get(key, {})
#         # skip if none of the chosen competitors have a price (defensive; should not happen)
#         if comparation_mode and selected_competitors and not any(comp_values.get(c) for c in competitors_used):
#             continue
#         # also skip if none at all
#         if not any(comp_values.values()):
#             continue

#         base = base_price_map.get(key, {})
#         row = {
#             "item_code": base.get("item_code"),
#             "item_name": base.get("item_name"),
#             "uom": base.get("uom"),
#             "umum": base.get("Umum"),
#             "langganan": base.get("Langganan"),
#             "grosir": base.get("Grosir"),
#         }

#         # Build competitor cells
#         for comp in competitors_used:
#             price = comp_values.get(comp)
#             if not comparation_mode:
#                 # plain value (show as number or None)
#                 row[frappe.scrub(comp)] = price
#             else:
#                 # comparison mode: show price + diff + percentage colored
#                 base_level = filters.get("comparation_with") or "Umum"
#                 base_level = base_level if base_level in ["Umum", "Langganan", "Grosir"] else "Umum"
#                 base_price = flt(base.get(base_level))
#                 if price is None or price == "" or base_price == 0:
#                     # show price if exists or "-" when absent / cannot compute pct
#                     if price is None:
#                         row[frappe.scrub(comp)] = "-"
#                     else:
#                         row[frappe.scrub(comp)] = f"{price} (-)"
#                 else:
#                     diff = flt(price) - flt(base_price)
#                     # percentage relative to base_price
#                     pct = (diff / base_price) * 100 if base_price else 0
#                     color = "green" if diff > 0 else ("red" if diff < 0 else "black")
#                     sign = "+" if diff > 0 else ("-" if diff < 0 else "")
#                     # format percentage with no decimal when large or 1 decimal otherwise
#                     pct_str = f"{abs(pct):.0f}%" if abs(pct) >= 1 else f"{abs(pct):.1f}%"
#                     # HTML cell so coloring works in report
#                     cell = (
#                         f"{price} "
#                         f"<span style='color:{color};'>({sign}{abs(diff):.0f}) ({sign}{pct_str})</span>"
#                     )
#                     row[frappe.scrub(comp)] = cell

#         data.append(row)

#     return columns, data


# def _build_columns(competitors_used):
#     """Return base columns plus dynamic competitor columns (competitor_used is list)."""
#     cols = [
#         {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Data", "width": 120},
#         {"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 200},
#         {"label": "UOM", "fieldname": "uom", "fieldtype": "Data", "width": 80},
#         {"label": "Umum", "fieldname": "umum", "fieldtype": "Currency", "width": 100},
#         {"label": "Langganan", "fieldname": "langganan", "fieldtype": "Currency", "width": 120},
#         {"label": "Grosir", "fieldname": "grosir", "fieldtype": "Currency", "width": 100},
#     ]
#     for comp in competitors_used:
#         cols.append({
#             "label": comp,
#             "fieldname": frappe.scrub(comp),
#             "fieldtype": "HTML",
#             "width": 180
#         })
#     return cols

# ----------------------- Ikky Latest ----------------

import frappe
from frappe.utils import flt

def execute(filters=None):
    if not filters:
        filters = {}

    area = filters.get("area")
    if not area:
        return [], []

    # normalize comparation_mode
    comparation_mode = bool(filters.get("comparation_mode") and str(filters.get("comparation_mode")) not in ("0", "False", "false", ""))

    # normalize selected competitors (list, JSON string, comma string)
    selected_competitors = []
    comp_filter = filters.get("competitor")
    if comp_filter:
        if isinstance(comp_filter, (list, tuple)):
            selected_competitors = [c for c in comp_filter if c]
        elif isinstance(comp_filter, str):
            try:
                import json
                parsed = json.loads(comp_filter)
                if isinstance(parsed, (list, tuple)):
                    selected_competitors = [c for c in parsed if c]
                else:
                    selected_competitors = [c.strip() for c in comp_filter.split(",") if c.strip()]
            except Exception:
                selected_competitors = [c.strip() for c in comp_filter.split(",") if c.strip()]

    # -----------------------
    # 1) Load competitor rows (child table) for area
    # -----------------------
    competitor_rows = frappe.db.sql("""
        SELECT
            cpd.parent AS parent_doc,
            cpd.competitor_name,
            cpd.area,
            cpd.uom AS competitor_uom,
            cpd.competitor_price,
            cp.item_code,
            cp.item_name
        FROM `tabCompetitor Price Detail` cpd
        INNER JOIN `tabCompetitor Price` cp
            ON cp.name = cpd.parent
        WHERE cpd.area = %s
    """, (area,), as_dict=True)

    if not competitor_rows:
        columns = _build_columns([], comparation_mode)
        return columns, []

    # distinct competitors and (item_code, uom) keys
    competitors_set = {r.competitor_name for r in competitor_rows if r.competitor_name}
    competitor_keys = {(r.item_code, r.competitor_uom) for r in competitor_rows if r.item_code and r.competitor_uom}
    item_codes = {k[0] for k in competitor_keys}
    uoms = {k[1] for k in competitor_keys}

    # build competitor_map: (item_code, uom) -> { competitor_name: price }
    competitor_map = {}
    for r in competitor_rows:
        key = (r.item_code, r.competitor_uom)
        competitor_map.setdefault(key, {})
        competitor_map[key][r.competitor_name] = r.competitor_price

    # decide which competitors to show
    if comparation_mode and selected_competitors:
        competitors_used = [c for c in selected_competitors if c in competitors_set]
    else:
        competitors_used = sorted(list(competitors_set))

    # -----------------------
    # 2) Build price list names for area
    # -----------------------
    def area_price_name(area_val, level):
        return f"{level} {area_val.title()}"

    price_levels = ["Umum", "Langganan", "Grosir"]
    price_lists = [area_price_name(area, lvl) for lvl in price_levels]

    # -----------------------
    # 3) Fetch Item Price rows but map them by (item_code, uom)
    #    We intentionally fetch by item_code IN and price_list IN to reduce rows,
    #    then map by (item_code, uom) so we never mix UOMs.
    # -----------------------
    base_price_map = {}  # (item_code, uom) -> {...}
    if item_codes:
        item_prices = frappe.db.sql("""
            SELECT item_code, item_name, uom, price_list, price_list_rate
            FROM `tabItem Price`
            WHERE item_code IN %s
              AND price_list IN %s
        """, (tuple(item_codes), tuple(price_lists)), as_dict=True)

        # reverse mapping price_list -> level name
        price_list_to_level = {area_price_name(area, lvl): lvl for lvl in price_levels}

        for ip in item_prices:
            key = (ip.item_code, ip.uom)
            base_price_map.setdefault(key, {
                "item_code": ip.item_code,
                "item_name": ip.item_name,
                "uom": ip.uom,
                "Umum": None,
                "Langganan": None,
                "Grosir": None
            })
            level = price_list_to_level.get(ip.price_list)
            if level:
                base_price_map[key][level] = ip.price_list_rate

    # Ensure every competitor key has a base entry (fill item_name from competitor row if missing)
    for (item_code, uom) in competitor_keys:
        if (item_code, uom) not in base_price_map:
            sample = next((r for r in competitor_rows if r.item_code == item_code and r.competitor_uom == uom), None)
            base_price_map[(item_code, uom)] = {
                "item_code": item_code,
                "item_name": sample.item_name if sample else "",
                "uom": uom,
                "Umum": None,
                "Langganan": None,
                "Grosir": None
            }

    # -----------------------
    # 4) Build columns & rows
    # -----------------------
    columns = _build_columns(competitors_used, comparation_mode)

    data = []
    # Only iterate keys that came from competitor rows to avoid showing ItemPrice-only UOMs
    for key in sorted(competitor_keys):
        item_code, uom = key
        comp_values = competitor_map.get(key, {})

        # Skip if no competitor values for chosen competitors (defensive)
        if comparation_mode and selected_competitors and not any(comp_values.get(c) for c in competitors_used):
            continue
        if not any(comp_values.values()):
            continue

        base = base_price_map.get((item_code, uom), {})
        # IMPORTANT: use the (item_code, uom) key only — prevents cross-UOM mismatch
        if not base:
            continue

        row = {
            "item_code": base.get("item_code"),
            "item_name": base.get("item_name"),
            "uom": base.get("uom"),
            "umum": base.get("Umum"),
            "langganan": base.get("Langganan"),
            "grosir": base.get("Grosir"),
        }

        if not comparation_mode:
            for comp in competitors_used:
                row[frappe.scrub(comp)] = comp_values.get(comp)
        else:
            # choose comparison base level, default to Umum
            comp_with = (filters.get("comparation_with") or "Umum").title()
            if comp_with not in ["Umum", "Langganan", "Grosir"]:
                comp_with = "Umum"
            base_price = flt(base.get(comp_with))

            for comp in competitors_used:
                comp_key = frappe.scrub(comp)
                price = comp_values.get(comp)

                # competitor price cell (number or "-")
                row[comp_key] = price if price is not None else "-"

                # selisih cell: show price difference (price - base_price) colored
                if price is None or base_price is None:
                    sel_html = ""
                else:
                    diff = flt(price) - base_price
                    color = "green" if diff > 0 else ("red" if diff < 0 else "black")
                    # format with thousands separator, no decimals
                    diff_formatted = f"{abs(diff):,.0f}"
                    sign = "+" if diff > 0 else "-" if diff < 0 else ""
                    sel_html = f"<span style='color:{color}; font-weight:600;'>{sign}{diff_formatted}</span>"

                row[comp_key + "_selisih"] = sel_html

        data.append(row)

    return columns, data


def _build_columns(competitors_used, comparation_mode):
    cols = [
        {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Data", "width": 120},
        {"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 200},
        {"label": "UOM", "fieldname": "uom", "fieldtype": "Data", "width": 80},
        {"label": "Umum", "fieldname": "umum", "fieldtype": "Currency", "width": 100},
        {"label": "Langganan", "fieldname": "langganan", "fieldtype": "Currency", "width": 120},
        {"label": "Grosir", "fieldname": "grosir", "fieldtype": "Currency", "width": 100},
    ]
    if not comparation_mode:
        for comp in competitors_used:
            cols.append({
                "label": comp,
                "fieldname": frappe.scrub(comp),
                "fieldtype": "Currency",
                "width": 140
            })
    else:
        for comp in competitors_used:
            cols.append({
                "label": comp,
                "fieldname": frappe.scrub(comp),
                "fieldtype": "Currency",
                "width": 120
            })
            cols.append({
                "label": f"Selisih ({comp})",
                "fieldname": frappe.scrub(comp) + "_selisih",
                "fieldtype": "HTML",
                "width": 120
            })
    return cols
