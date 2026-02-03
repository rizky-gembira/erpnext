import frappe

def execute(filters=None):
    if not filters:
        filters = {}

    from_date = filters.get("from_date")
    to_date = filters.get("to_date")

    if not from_date or not to_date:
        return [], []

    # Mapping tujuan → pricelist grosir
    price_map = {
        "GGS": "Grosir Gorontalo",
        "GRA": "Grosir Gorontalo",
        "GHW": "Grosir Gorontalo",
        "GHL": "Grosir Gorontalo",
        "GHTM": "Grosir Gorontalo",
        "GHTI": "Grosir Tilamuta",
        "GHM": "Grosir Marisa",
        "GHTU": "Grosir Manado",
        "GHPD": "Grosir Manado",
        "GHKR": "Grosir Manado",
        "GHSR": "Grosir Manado",
        "GHGI": "Grosir Bitung",
        "GHAN": "Grosir Makassar",
    }

    data = frappe.db.sql("""
        SELECT 
            mr.name,
            mr.transaction_date,
            mr.custom_asal AS asal,
            mr.custom_tujuan AS tujuan
        FROM `tabMaterial Request` mr
        WHERE mr.docstatus = 1
        AND mr.material_request_type = 'Material Transfer'
        AND mr.custom_asal LIKE 'DC%%'
        AND mr.transaction_date BETWEEN %(from_date)s AND %(to_date)s
    """, {
        "from_date": from_date,
        "to_date": to_date
    }, as_dict=True)

    if not data:
        return get_columns(), []

    mr_names = [d.name for d in data]

    item_data = frappe.db.sql("""
        SELECT 
            parent, item_code, qty, uom
        FROM `tabMaterial Request Item`
        WHERE parent IN %(parents)s
    """, {
        "parents": tuple(mr_names)
    }, as_dict=True)

    item_map = {}
    for row in item_data:
        item_map.setdefault(row.parent, []).append(row)

    price_cache = {}

    results = []

    def get_price(item_code, pricelist, uom=None):
        key = (item_code, pricelist, uom)
        if key in price_cache:
            return price_cache[key]
        
        price = frappe.db.get_value("Item Price", {
            "item_code": item_code,
            "price_list": pricelist,
            "uom": uom
        }, "price_list_rate")

        # fallback tanpa uom
        if price is None:
            price = frappe.db.get_value("Item Price", {
                "item_code": item_code,
                "price_list": pricelist
            }, "price_list_rate")

        price_cache[key] = price or 0
        return price or 0

    for d in data:
        tujuan = d.tujuan
        pricelist_grosir = price_map.get(tujuan, "Standard Buying")
        pricelist_beli = "Standard Buying"

        total_order = 0
        total_beli_value = 0
        total_grosir_value = 0

        tipe = "Auto" if "AUTO-REP" in d.name else "Manual" if "REQINV-" in d.name else "Lainnya"

        items = item_map.get(d.name, [])
        total_order = len(items)

        for item in items:
            item_code = item.item_code
            qty = item.qty or 0
            uom = item.uom or None

            beli = get_price(item_code, pricelist_beli, uom)
            grosir = get_price(item_code, pricelist_grosir, uom)

            total_beli_value += beli * qty
            total_grosir_value += grosir * qty

        results.append({
            "asal": d.asal,
            "tujuan": tujuan,
            "tipe": tipe,
            "total_order": total_order,
            "standard_buying_value": total_beli_value,
            "grosir_value": total_grosir_value,
        })

    return get_columns(), results


def get_columns():
    return [
        {"label": "Asal", "fieldname": "asal", "fieldtype": "Data", "width": 140},
        {"label": "Tujuan", "fieldname": "tujuan", "fieldtype": "Data", "width": 140},
        {"label": "Tipe", "fieldname": "tipe", "fieldtype": "Data", "width": 90},
        {"label": "Total Item", "fieldname": "total_order", "fieldtype": "Int", "width": 100},
        {"label": "Standard Buying Value", "fieldname": "standard_buying_value", "fieldtype": "Currency", "width": 150},
        {"label": "Grosir Value", "fieldname": "grosir_value", "fieldtype": "Currency", "width": 140},
		{"label": "No Dokumen", "fieldname": "document_names", "fieldtype": "Data", "width": 300},
    ]
