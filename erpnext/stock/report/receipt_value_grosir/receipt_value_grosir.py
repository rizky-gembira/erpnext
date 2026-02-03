import frappe
from frappe.utils import flt

def execute(filters=None):
    columns = get_columns()
    data = get_data(filters)
    return columns, data

def get_columns():
    return [
        {"label": "Supplier", "fieldname": "supplier", "fieldtype": "Link", "options": "Supplier", "width": 180},
        {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 130},
        {"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 200},
        {"label": "Total Qty", "fieldname": "qty", "fieldtype": "Float", "width": 90},
        {"label": "UOM", "fieldname": "uom", "fieldtype": "Data", "width": 70},
        {"label": "Harga Grosir Gorontalo", "fieldname": "harga_gorontalo", "fieldtype": "Currency", "width": 130},
        {"label": "Value Gorontalo", "fieldname": "value_gorontalo", "fieldtype": "Currency", "width": 130},
        {"label": "Harga Grosir Manado", "fieldname": "harga_manado", "fieldtype": "Currency", "width": 130},
        {"label": "Value Manado", "fieldname": "value_manado", "fieldtype": "Currency", "width": 130},
        {"label": "Harga Grosir Makasar", "fieldname": "harga_makasar", "fieldtype": "Currency", "width": 130},
        {"label": "Value Makasar", "fieldname": "value_makasar", "fieldtype": "Currency", "width": 130},
    ]

def get_data(filters):
    from_date = filters.get("from_date")
    to_date = filters.get("to_date")

    conditions = ""
    if from_date:
        conditions += f" AND pr.posting_date >= '{from_date}'"
    if to_date:
        conditions += f" AND pr.posting_date <= '{to_date}'"

    pr_items = frappe.db.sql(f"""
        SELECT 
            pr.supplier,
            pri.item_code,
            pri.item_name,
            pri.uom,
            SUM(pri.qty) as qty
        FROM `tabPurchase Receipt Item` pri
        JOIN `tabPurchase Receipt` pr ON pri.parent = pr.name
        WHERE pr.docstatus = 1 {conditions}
        GROUP BY pr.supplier, pri.item_code
        ORDER BY pr.supplier ASC
    """, as_dict=True)

    # Ambil semua item_code unik
    item_codes = list({item.item_code for item in pr_items})

    # Ambil harga jual grosir per item dari 3 pricelist
    price_lists = {
        "Grosir Gorontalo": {},
        "Grosir Manado": {},
        "Grosir Makasar": {}
    }

    if item_codes:
        prices = frappe.db.sql("""
            SELECT item_code, price_list, price_list_rate
            FROM `tabItem Price`
            WHERE item_code IN %(item_codes)s
            AND price_list IN %(price_lists)s
            AND selling = 1
        """, {
            "item_codes": item_codes,
            "price_lists": tuple(price_lists.keys())
        }, as_dict=True)

        for p in prices:
            price_lists[p.price_list][p.item_code] = flt(p.price_list_rate)

    data = []
    for row in pr_items:
        harga_gorontalo = price_lists["Grosir Gorontalo"].get(row.item_code, 0)
        harga_manado   = price_lists["Grosir Manado"].get(row.item_code, 0)
        harga_makasar  = price_lists["Grosir Makasar"].get(row.item_code, 0)

        data.append({
            "supplier": row.supplier,
            "item_code": row.item_code,
            "item_name": row.item_name,
            "qty": row.qty,
            "uom": row.uom,
            "harga_gorontalo": harga_gorontalo,
            "value_gorontalo": row.qty * harga_gorontalo,
            "harga_manado": harga_manado,
            "value_manado": row.qty * harga_manado,
            "harga_makasar": harga_makasar,
            "value_makasar": row.qty * harga_makasar,
        })

    return data
