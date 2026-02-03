
import frappe
from frappe.utils import nowdate, add_days, getdate

SORT_ORDER = {
    "DC_Gto": 1,
    "GGS": 2,
    "GRA": 3,
    "GHW": 4,
    "GHL": 5,
    "GHM": 6,
    "GHTM": 7,
    "GHTI": 8,
    "GHI": 9,
    "GHDS": 10,
    "DC_Mdo": 11,
    "GHPD": 12,
    "GHKR": 13,
    "GHTU": 14,
    "GHSR": 15,
    "GHGI": 16,
    "DC_Mks": 17,
    "GHAN": 18,
    "GHPE": 19
}


def execute(filters=None):
    if not filters:
        filters = {}

    today = getdate(nowdate())
    from_date = filters.get("from_date") or add_days(today, -30)
    to_date = filters.get("to_date") or today

    conditions = "tanggal BETWEEN %(from_date)s AND %(to_date)s"
    params = {"from_date": from_date, "to_date": to_date}

    # Ambil data snapshot
    rows = frappe.db.sql(f"""
        SELECT site, tanggal, current_sku, ideal_sku
        FROM `tabTotal SKU Snapshot`
        WHERE {conditions}
          AND site IS NOT NULL
          AND site != ''
        ORDER BY site, tanggal
    """, params, as_dict=True)

    if not rows:
        return [], [], None, None, None

    # Ambil daftar tanggal
    dates_asc = sorted({r.tanggal for r in rows})
    dates_desc = sorted(dates_asc, reverse=True)

    hide_delta = filters.get("hide_delta")

    # Kolom untuk tabel
    columns = [
        {"label": "Site", "fieldname": "site", "fieldtype": "Data", "width": 120},
        {"label": "Ideal SKU", "fieldname": "ideal_sku", "fieldtype": "Int", "width": 100},
    ]

    for d in dates_desc:
        d_str = str(d)
        columns.append({
            "label": d_str,
            "fieldname": f"sku_{d_str}",
            "fieldtype": "Int",
            "width": 100
        })
        if not hide_delta:
            columns.append({
                "label": f"Δ {d_str}",
                "fieldname": f"delta_{d_str}",
                "fieldtype": "Int",
                "width": 90
            })

    # Mapping per site
    data_map = {}
    for r in rows:
        key = r.site
        if key not in data_map:
            data_map[key] = {"site": r.site, "ideal_sku": r.ideal_sku}
        d_str = str(r.tanggal)
        data_map[key][f"sku_{d_str}"] = r.current_sku
        data_map[key][f"delta_{d_str}"] = r.current_sku - r.ideal_sku

    data = sorted(list(data_map.values()), key=lambda x: SORT_ORDER.get(x["site"], 999))

    # ======= CHART (Bar) =======
    ordered_sites = [row["site"] for row in data]
    datasets = []

    # Ideal SKU dulu (harus di kiri)
    ideals = [row["ideal_sku"] for row in data]
    datasets.append({"name": "Ideal SKU", "values": ideals})

    # Ambil 7 tanggal terakhir untuk trend
    max_dates = dates_asc[-7:] if len(dates_asc) > 7 else dates_asc
    for d in max_dates:
        label = str(d)
        values = [data_map[s].get(f"sku_{label}", 0) for s in ordered_sites]
        datasets.append({"name": label, "values": values})

    chart = {
        "data": {
            "labels": ordered_sites,
            "datasets": datasets
        },
        "type": "bar",
        "height": 350,
        "colors": ["#FFD700", "#1E90FF", "#3CB371", "#FF6347", "#A020F0", "#708090", "#FF8C00", "#32CD32"]
    }

       # ======= SUMMARY (Number Cards) =======
    report_summary = []
    if from_date == to_date:
        latest_date = max(dates_asc)
        below_sites = []
        above_sites = []

        for site in ordered_sites:
            current_sku = data_map[site].get(f"sku_{str(latest_date)}", 0)
            ideal_sku = data_map[site]["ideal_sku"]
            if current_sku < ideal_sku:
                below_sites.append(site)
            else:
                above_sites.append(site)

        report_summary = [
            {
                "value": f"{len(below_sites)} Warehouse",
                "indicator": "Red",
                "label": "Di bawah SKU Ideal"
            },
            {
                "value": f"{len(above_sites)} Warehouse",
                "indicator": "Green",
                "label": "Sesuai / di atas SKU Ideal"
            },
            {
                "value": len(below_sites) + len(above_sites),
                "indicator": "Blue",
                "label": "Total Warehouse Aktif"
            }
        ]

    return columns, data, None, chart, report_summary
