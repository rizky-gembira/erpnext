
import frappe
from frappe import _
from frappe.utils import flt, nowdate


def execute(filters=None):
    filters = filters or {}

    columns = get_columns()
    data = get_data(filters)

    return columns, data


def get_columns():
    return [
        {"label": _("Item Code"), "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 130},
        {"label": _("Item Name"), "fieldname": "item_name", "fieldtype": "Data", "width": 200},
        {"label": _("Warehouse"), "fieldname": "warehouse", "fieldtype": "Link", "options": "Warehouse", "width": 160},
        {"label": _("Area"), "fieldname": "Area", "fieldtype": "Data", "width": 120},
        {"label": _("ADS 180"), "fieldname": "ads_180", "fieldtype": "Float", "width": 100},
        {"label": _("Stock Cover (Days)"), "fieldname": "scd_180", "fieldtype": "Float", "width": 130},
        {"label": _("Actual Stock"), "fieldname": "actual_stock", "fieldtype": "Float", "width": 120},
        {"label": _("Source DC Stock"), "fieldname": "source_stock", "fieldtype": "Float", "width": 130},
        {"label": _("Reorder Level"), "fieldname": "reorder_level", "fieldtype": "Float", "width": 120},
        {"label": _("Reorder Qty"), "fieldname": "reorder_qty", "fieldtype": "Float", "width": 120},
        {"label": _("Status"), "fieldname": "status", "fieldtype": "Data", "width": 140},
    ]


def get_data(filters):
    where_conditions = []
    having_conditions = []
    values = {}

    values["today"] = filters.get("date") or nowdate()
    where_conditions.append("scs.last_calculated = %(today)s")

    if filters.get("warehouse"):
        where_conditions.append("scs.warehouse = %(warehouse)s")
        values["warehouse"] = filters["warehouse"]

    if filters.get("item_code"):
        where_conditions.append("scs.item_code = %(item_code)s")
        values["item_code"] = filters["item_code"]

    # 🔍 Sold but empty + DC has stock
    if filters.get("sold_but_empty"):
        where_conditions.append("scs.ads_180 > 0")
        where_conditions.append("scs.actual_stock = 0")
        having_conditions.append("SUM(b.actual_qty) > 0")

    where_sql = " AND ".join(where_conditions)
    having_sql = f"HAVING {' AND '.join(having_conditions)}" if having_conditions else ""

    rows = frappe.db.sql(f"""
        SELECT
            scs.item_code,
            scs.item_name,
            scs.warehouse,
            scs.actual_stock,
            scs.ads_180,
            scs.scd_180,
            scs.reorder_level,
            scs.reorder_qty,
            IFNULL(SUM(b.actual_qty), 0) AS source_stock,
            w.custom_area AS Area
        FROM `tabStock Cover Snapshot` scs
        LEFT JOIN `tabBin` b
            ON b.item_code = scs.item_code
            AND (
                (
                    scs.warehouse IN (
                        'STOCK GRA - PTGGS','STOCK GHW - PTGGS','STOCK GGS - PTGGS',
                        'STOCK GHL - PTGGS','STOCK GHM - PTGGS','STOCK GHTM - PTGGS',
                        'STOCK GHTI - PTGGS','STOCK GHI - PTGGS','STOCK GHDS - PTGGS'
                    )
                    AND b.warehouse LIKE 'DC IPILO GUDANG%%'
                )
                OR
                (
                    scs.warehouse IN (
                        'STOCK GHPD - PTGGS','STOCK GHKR - PTGGS','STOCK GHTU - PTGGS',
                        'STOCK GHSR - PTGGS','STOCK GHGI - PTGGS'
                    )
                    AND b.warehouse = 'DC MANADO GUDANG 1 - PTGGS'
                )
                OR
                (
                    scs.warehouse = 'STOCK GHAN - PTGGS'
                    AND b.warehouse = 'DC MAKASSAR GUDANG 1 - PTGGS'
                )
            )
        LEFT JOIN `tabWarehouse` w
            ON w.name = scs.warehouse
       
        WHERE {where_sql}
        GROUP BY scs.item_code, scs.warehouse
        {having_sql}
        ORDER BY scs.warehouse, scs.item_code
    """, values, as_dict=True)

    result = []

    for r in rows:
        actual = flt(r.actual_stock)
        reorder_level = flt(r.reorder_level)
        r["status"] = "NEED REORDER" if actual <= reorder_level else "OK"
        result.append(r)

    return result
