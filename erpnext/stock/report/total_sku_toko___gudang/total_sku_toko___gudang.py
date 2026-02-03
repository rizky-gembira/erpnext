# import frappe
# from frappe.utils import getdate

# def execute(filters=None):
#     filters = filters or {}
#     to_date = filters.get("to_date")
#     if not to_date:
#         frappe.throw("Filter 'to_date' diperlukan. Format: YYYY-MM-DD")

#     to_date_obj = getdate(to_date)
#     to_date_str = to_date_obj.strftime("%Y-%m-%d") + " 23:59:59"

#     area_filter = filters.get("area")
#     site_filter = filters.get("site")

#     rows = _fetch_snapshot(to_date_str, area_filter, site_filter)
#     columns = _build_columns()
#     return columns, rows

# def _fetch_snapshot(to_date_str, area_filter=None, site_filter=None):
#     params = {"to_date": to_date_str}
#     where_clauses = []

#     if site_filter:
#         where_clauses.append("tbl.site = %(site)s")
#         params["site"] = site_filter

#     if area_filter and area_filter != "Gorontalo":
#         area_map = {
#             "North Sulawesi": ("DC_Mdo", "GHPD", "GHKR", "GHTU", "GHSR", "GHGI"),
#             "South Sulawesi": ("DC_Mks", "GHAN"),
#         }
#         sites = area_map.get(area_filter)
#         if sites:
#             where_clauses.append("tbl.site IN %(area_sites)s")
#             params["area_sites"] = sites

#     where_sql = ""
#     if where_clauses:
#         where_sql = "WHERE " + " AND ".join(where_clauses)

#     query = f"""
#     WITH latest_bin AS (
#         SELECT bin.*
#         FROM `tabBin` bin
#         JOIN (
#             SELECT item_code, warehouse, MAX(creation) AS creation
#             FROM `tabBin`
#             WHERE creation <= %(to_date)s
#             GROUP BY item_code, warehouse
#         ) b2 ON bin.item_code = b2.item_code
#              AND bin.warehouse = b2.warehouse
#              AND bin.creation = b2.creation
#     ),
#     cleaned_qty AS (
#         SELECT
#             bin.item_code,
#             item.item_name,
#             bin.stock_uom,
#             bin.actual_qty,
#             bin.creation,
#             CASE
#                 WHEN bin.warehouse IN ('DC IPILO GUDANG 1 - PTGGS', 'DC IPILO GUDANG 2 - PTGGS', 'DC IPILO GUDANG 3 - PTGGS', 'DC IPILO GUDANG 4 - PTGGS') THEN 1
#                 WHEN bin.warehouse IN ('STOCK GGS - PTGGS', 'TRANSIT GGS - PTGGS') THEN 2
#                 WHEN bin.warehouse IN ('STOCK GRA - PTGGS', 'TRANSIT GRA - PTGGS') THEN 3
#                 WHEN bin.warehouse IN ('STOCK GHW - PTGGS', 'TRANSIT GHW - PTGGS') THEN 4
#                 WHEN bin.warehouse IN ('STOCK GHL - PTGGS', 'TRANSIT GHL - PTGGS') THEN 5
#                 WHEN bin.warehouse IN ('STOCK GHM - PTGGS', 'TRANSIT GHM - PTGGS') THEN 6
#                 WHEN bin.warehouse IN ('STOCK GHTM - PTGGS', 'TRANSIT GHTM - PTGGS') THEN 7
#                 WHEN bin.warehouse IN ('STOCK GHTI - PTGGS', 'TRANSIT GHTI - PTGGS') THEN 8
#                 WHEN bin.warehouse IN ('STOCK GHI - PTGGS', 'TRANSIT GHI - PTGGS') THEN 9
#                 WHEN bin.warehouse IN ('STOCK GHDS - PTGGS', 'TRANSIT GHDS - PTGGS') THEN 10
#                 WHEN bin.warehouse = 'DC MANADO GUDANG 1 - PTGGS' THEN 11
#                 WHEN bin.warehouse IN ('STOCK GHPD - PTGGS', 'TRANSIT GHPD - PTGGS') THEN 12
#                 WHEN bin.warehouse IN ('STOCK GHKR - PTGGS', 'TRANSIT GHKR - PTGGS') THEN 13
#                 WHEN bin.warehouse IN ('STOCK GHTU - PTGGS', 'TRANSIT GHTU - PTGGS') THEN 14
#                 WHEN bin.warehouse IN ('STOCK GHSR - PTGGS', 'TRANSIT GHSR - PTGGS') THEN 15
#                 WHEN bin.warehouse IN ('STOCK GHGI - PTGGS', 'TRANSIT GHGI - PTGGS') THEN 16
#                 WHEN bin.warehouse = 'DC MAKASSAR GUDANG 1 - PTGGS' THEN 17
#                 WHEN bin.warehouse IN ('STOCK GHAN - PTGGS', 'TRANSIT GHAN - PTGGS') THEN 18
#             END AS sort,
#             CASE
#                 WHEN bin.warehouse IN ('DC IPILO GUDANG 1 - PTGGS', 'DC IPILO GUDANG 2 - PTGGS', 'DC IPILO GUDANG 3 - PTGGS', 'DC IPILO GUDANG 4 - PTGGS') THEN 'DC_Gto'
#                 WHEN bin.warehouse IN ('STOCK GGS - PTGGS', 'TRANSIT GGS - PTGGS') THEN 'GGS'
#                 WHEN bin.warehouse IN ('STOCK GRA - PTGGS', 'TRANSIT GRA - PTGGS') THEN 'GRA'
#                 WHEN bin.warehouse IN ('STOCK GHW - PTGGS', 'TRANSIT GHW - PTGGS') THEN 'GHW'
#                 WHEN bin.warehouse IN ('STOCK GHL - PTGGS', 'TRANSIT GHL - PTGGS') THEN 'GHL'
#                 WHEN bin.warehouse IN ('STOCK GHM - PTGGS', 'TRANSIT GHM - PTGGS') THEN 'GHM'
#                 WHEN bin.warehouse IN ('STOCK GHTM - PTGGS', 'TRANSIT GHTM - PTGGS') THEN 'GHTM'
#                 WHEN bin.warehouse IN ('STOCK GHTI - PTGGS', 'TRANSIT GHTI - PTGGS') THEN 'GHTI'
#                 WHEN bin.warehouse IN ('STOCK GHI - PTGGS', 'TRANSIT GHI - PTGGS') THEN 'GHI'
#                 WHEN bin.warehouse IN ('STOCK GHDS - PTGGS', 'TRANSIT GHDS - PTGGS') THEN 'GHDS'
#                 WHEN bin.warehouse = 'DC MANADO GUDANG 1 - PTGGS' THEN 'DC_Mdo'
#                 WHEN bin.warehouse IN ('STOCK GHPD - PTGGS', 'TRANSIT GHPD - PTGGS') THEN 'GHPD'
#                 WHEN bin.warehouse IN ('STOCK GHKR - PTGGS', 'TRANSIT GHKR - PTGGS') THEN 'GHKR'
#                 WHEN bin.warehouse IN ('STOCK GHTU - PTGGS', 'TRANSIT GHTU - PTGGS') THEN 'GHTU'
#                 WHEN bin.warehouse IN ('STOCK GHSR - PTGGS', 'TRANSIT GHSR - PTGGS') THEN 'GHSR'
#                 WHEN bin.warehouse IN ('STOCK GHGI - PTGGS', 'TRANSIT GHGI - PTGGS') THEN 'GHGI'
#                 WHEN bin.warehouse = 'DC MAKASSAR GUDANG 1 - PTGGS' THEN 'DC_Mks'
#                 WHEN bin.warehouse IN ('STOCK GHAN - PTGGS', 'TRANSIT GHAN - PTGGS') THEN 'GHAN'
#             END AS site
#         FROM latest_bin bin
#         LEFT JOIN `tabItem` item ON bin.item_code = item.item_code
#     )
#     SELECT
#         CASE
#             WHEN tbl.site IN ('DC_Mdo', 'GHPD', 'GHKR', 'GHTU', 'GHSR', 'GHGI') THEN 'North Sulawesi'
#             WHEN tbl.site IN ('DC_Mks', 'GHAN') THEN 'South Sulawesi'
#             ELSE 'Gorontalo'
#         END AS area,
#         tbl.site,
#         tbl.current_SKU,
#         tbl.ideal_SKU,
#         CASE 
#             WHEN tbl.site IN ('DCGto', 'DCMdo', 'DCMks') THEN 3300
#             ELSE tbl.current_SKU - tbl.ideal_SKU 
#         END AS selisih,
#         tbl.sort
#     FROM (
#         SELECT
#             cq.site,
#             SUM(CASE WHEN cq.actual_qty > 0 THEN 1 ELSE 0 END) AS current_SKU,
#             CASE
#                 WHEN cq.site IN ('DC_Gto', 'DC_Mdo', 'DC_Mks') THEN 3300
#                 WHEN cq.site IN ('GGS', 'GRA', 'GHTI') THEN 4000
#                 WHEN cq.site IN ('GHI', 'GHDS') THEN 1000
#                 ELSE 3300
#             END AS ideal_SKU,
#             MAX(cq.sort) AS sort
#         FROM cleaned_qty cq
#         WHERE cq.site IS NOT NULL
#         GROUP BY cq.site
#     ) tbl
#     {where_sql}
#     ORDER BY tbl.sort;
#     """.format(where_sql=where_sql)

#     return frappe.db.sql(query, params, as_dict=1)

# def _build_columns():
#     return [
#         {"fieldname": "area", "label": "Area", "fieldtype": "Data", "width": 150},
#         {"fieldname": "site", "label": "Site", "fieldtype": "Data", "width": 120},
#         {"fieldname": "current_SKU", "label": "Current SKU", "fieldtype": "Int", "width": 120},
#         {"fieldname": "ideal_SKU", "label": "Ideal SKU", "fieldtype": "Int", "width": 120},
#         {"fieldname": "selisih", "label": "Selisih", "fieldtype": "Int", "width": 100},
#         # {"fieldname": "sort", "label": "Sort Order", "fieldtype": "Int", "width": 80},
#     ]

import frappe

def execute(filters=None):
    if not filters:
        filters = {}

    conditions = "1=1"
    params = {}

    if filters.get("from_date") and filters.get("to_date"):
        conditions += " AND tanggal BETWEEN %(from_date)s AND %(to_date)s"
        params.update({
            "from_date": filters.get("from_date"),
            "to_date": filters.get("to_date")
        })

    if filters.get("site"):
        conditions += " AND site = %(site)s"
        params["site"] = filters.get("site")

    # ambil data snapshot
    rows = frappe.db.sql(f"""
        SELECT site, tanggal, current_sku, ideal_sku
        FROM `tabTotal SKU Snapshot`
        WHERE {conditions}
          AND site IS NOT NULL
          AND site != ''
        ORDER BY site, tanggal
    """, params, as_dict=True)

    # kumpulkan tanggal unik
    dates = sorted(list({r.tanggal for r in rows}))

    # definisikan kolom
    columns = [
        {"label": "Site", "fieldname": "site", "fieldtype": "Data", "width": 120},
        {"label": "Ideal SKU", "fieldname": "ideal_sku", "fieldtype": "Int", "width": 100},
    ]

    for d in dates:
        columns.append({"label": str(d), "fieldname": f"sku_{d}", "fieldtype": "Int", "width": 100})
        columns.append({"label": f"Delta {d}", "fieldname": f"delta_{d}", "fieldtype": "Int", "width": 100})

    # struktur data per site
    data_map = {}
    for r in rows:
        key = r.site
        if key not in data_map:
            data_map[key] = {"site": r.site, "ideal_sku": r.ideal_sku}

        data_map[key][f"sku_{r.tanggal}"] = r.current_sku
        data_map[key][f"delta_{r.tanggal}"] = r.current_sku - r.ideal_sku

    data = list(data_map.values())

    return columns, data
