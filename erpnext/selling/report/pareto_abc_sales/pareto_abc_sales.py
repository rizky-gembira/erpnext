import frappe
from frappe import _

WAREHOUSES = [
    "STOCK GRA - PTGGS",
    "STOCK GHW - PTGGS",
    "STOCK GGS - PTGGS",
    "STOCK GHL - PTGGS",
    "STOCK GHM - PTGGS",
    "STOCK GHTM - PTGGS",
    "STOCK GHTI - PTGGS",
    "STOCK GHI - PTGGS",
    "STOCK GHDS - PTGGS",
    "STOCK GHPD - PTGGS",
    "STOCK GHKR - PTGGS",
    "STOCK GHTU - PTGGS",
    "STOCK GHSR - PTGGS",
    "STOCK GHGI - PTGGS",
    "STOCK GHAN - PTGGS",
]

def get_warehouse_label(warehouse_name):
    # STOCK GRA - PTGGS -> GRA
    try:
        return warehouse_name.split(" ")[1]
    except Exception:
        return warehouse_name


def execute(filters=None):
    columns = get_columns()
    data = get_data(filters)
    return columns, data


def get_columns():
    columns = [
        {"label": _("Item Code"), "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 140},
        {"label": _("Item Name"), "fieldname": "item_name", "fieldtype": "Data", "width": 200},
    ]

    for wh in WAREHOUSES:
        columns.append({
            "label": get_warehouse_label(wh),
            "fieldname": wh,
            "fieldtype": "Currency",
            "width": 120,
        })

    columns.extend([
        {"label": _("Total Value"), "fieldname": "total_value", "fieldtype": "Currency", "width": 140},
        {"label": _("% Value"), "fieldname": "percent_value", "fieldtype": "Percent", "width": 100},
        {"label": _("Cum %"), "fieldname": "cum_percent", "fieldtype": "Percent", "width": 100},
        {"label": _("ABC"), "fieldname": "abc_class", "fieldtype": "Data", "width": 80},
    ])

    return columns


def get_data(filters):
    if not filters or not filters.get("from_date") or not filters.get("to_date"):
        frappe.throw(_("From Date dan To Date wajib diisi"))

    raw_data = frappe.db.sql(
        """
        SELECT
            sii.item_code,
            sii.item_name,
            sii.warehouse,
            SUM(sii.amount) AS amount
        FROM `tabSales Invoice` si
        JOIN `tabSales Invoice Item` sii ON sii.parent = si.name
        WHERE
            si.docstatus = 1
            AND sii.warehouse IN %(warehouses)s
            AND si.posting_date BETWEEN %(from_date)s AND %(to_date)s
        GROUP BY sii.item_code, sii.warehouse
        """,
        {
            "warehouses": tuple(WAREHOUSES),
            "from_date": filters["from_date"],
            "to_date": filters["to_date"],
        },
        as_dict=True,
    )

    # Pivot data
    item_map = {}

    for row in raw_data:
        item = row.item_code

        if item not in item_map:
            item_map[item] = {
                "item_code": row.item_code,
                "item_name": row.item_name,
            }
            for wh in WAREHOUSES:
                item_map[item][wh] = 0

        item_map[item][row.warehouse] += row.amount or 0

    # Hitung total per item
    for item in item_map.values():
        item["total_value"] = sum(item[wh] for wh in WAREHOUSES)

    # Buang item dengan total 0
    data = [item for item in item_map.values() if item["total_value"] > 0]

    # Urutkan DESC
    data.sort(key=lambda x: x["total_value"], reverse=True)

    grand_total = sum(d["total_value"] for d in data)
    cumulative = 0

    for d in data:
        percent = (d["total_value"] / grand_total * 100) if grand_total else 0
        cumulative += percent

        d["percent_value"] = round(percent, 2)
        d["cum_percent"] = round(cumulative, 2)

        if cumulative <= 70:
            d["abc_class"] = "A"
        elif cumulative <= 90:
            d["abc_class"] = "B"
        else:
            d["abc_class"] = "C"

    return data
