# import frappe
# from frappe.utils import nowdate, add_days, flt
# from frappe.model.document import Document
# from math import ceil

# # =====================================================
# # DEFAULT WAREHOUSE FACTOR
# # =====================================================
# WAREHOUSE_FACTOR = {
#     "STOCK GRA - PTGGS": 14,
#     "STOCK GHW - PTGGS": 14,
#     "STOCK GGS - PTGGS": 14,
#     "STOCK GHL - PTGGS": 8,
#     "STOCK GHM - PTGGS": 14,
#     "STOCK GHTM - PTGGS": 8,
#     "STOCK GHTI - PTGGS": 14,
#     "STOCK GHI - PTGGS": 0,
#     "STOCK GHDS - PTGGS": 0,
#     "STOCK GHPD - PTGGS": 8,
#     "STOCK GHKR - PTGGS": 8,
#     "STOCK GHTU - PTGGS": 8,
#     "STOCK GHSR - PTGGS": 8,
#     "STOCK GHGI - PTGGS": 8,
#     "STOCK GHAN - PTGGS": 14,
# }

# BATCH_SIZE = 300


# @frappe.whitelist()
# def scheduled_update_stock_cover_snapshot():
#     today = nowdate()
#     from_date = add_days(today, -180)

#     # -------------------------------------------------
#     # 1. ADS 180 (PER ITEM + WAREHOUSE)
#     # -------------------------------------------------
#     ads_rows = frappe.db.sql("""
#         SELECT
#             sii.item_code,
#             si.set_warehouse AS warehouse,
#             SUM(sii.qty) / 180 AS ads_180
#         FROM `tabSales Invoice Item` sii
#         INNER JOIN `tabSales Invoice` si
#             ON si.name = sii.parent
#         WHERE
#             si.docstatus = 1
#             AND si.posting_date >= %s
#             AND si.set_warehouse IS NOT NULL
#             AND si.set_warehouse != ''
#         GROUP BY
#             sii.item_code,
#             si.set_warehouse
#     """, from_date, as_dict=True)

#     ads_map = {
#         (r.item_code, r.warehouse): flt(r.ads_180)
#         for r in ads_rows
#     }

#     # -------------------------------------------------
#     # 2. ACTUAL STOCK (BIN)
#     # -------------------------------------------------
#     bin_rows = frappe.db.sql("""
#         SELECT
#             b.item_code,
#             b.warehouse,
#             b.actual_qty,
#             i.item_name
#         FROM `tabBin` b
#         INNER JOIN `tabItem` i ON i.name = b.item_code
#     """, as_dict=True)

#     if not bin_rows:
#         return

#     rows = []

#     for r in bin_rows:
#         warehouse = r.warehouse
#         default_factor = WAREHOUSE_FACTOR.get(warehouse, 0)

#         if not default_factor:
#             continue

#         item_code = r.item_code
#         item_name = r.item_name
#         actual_stock = flt(r.actual_qty)

#         ads_180 = flt(ads_map.get((item_code, warehouse), 0))

#         if ads_180 > 0:
#             scd_180 = actual_stock / ads_180

#             # ==============================
#             # REORDER LOGIC (WAREHOUSE BASED)
#             # ==============================
#             if warehouse == "STOCK GGS - PTGGS":
#                 reorder_level = ceil(ads_180 * 30)
#                 reorder_qty = ceil(ads_180 * 14)
#             else:
#                 reorder_level = ceil(ads_180 * default_factor)
#                 reorder_qty = reorder_level
#         else:
#             scd_180 = 0
#             reorder_level = 0
#             reorder_qty = 0

#         name = f"{item_code}::{warehouse}"

#         rows.append((
#             name,
#             item_code,
#             item_name,
#             warehouse,
#             actual_stock,
#             ads_180,
#             scd_180,
#             reorder_level,
#             reorder_qty,
#             "Transfer",
#             today
#         ))

#     # -------------------------------------------------
#     # 3. REPLACE SNAPSHOT
#     # -------------------------------------------------
#     frappe.db.sql("TRUNCATE `tabStock Cover Snapshot`")

#     for i in range(0, len(rows), BATCH_SIZE):
#         batch = rows[i:i + BATCH_SIZE]

#         frappe.db.sql("""
#             INSERT INTO `tabStock Cover Snapshot`
#             (
#                 name,
#                 item_code,
#                 item_name,
#                 warehouse,
#                 actual_stock,
#                 ads_180,
#                 scd_180,
#                 reorder_level,
#                 reorder_qty,
#                 transfer_type,
#                 last_calculated
#             )
#             VALUES {}
#         """.format(
#             ",".join(["(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"] * len(batch))
#         ),
#         sum(batch, ())
#         )

#     frappe.db.commit()


# class StockCoverSnapshot(Document):
#     pass


import frappe
from frappe.utils import nowdate, add_days, flt
from frappe.model.document import Document
from math import ceil

# =====================================================
# DEFAULT WAREHOUSE FACTOR
# =====================================================
WAREHOUSE_FACTOR = {
    "STOCK GRA - PTGGS": 14,
    "STOCK GHW - PTGGS": 14,
    "STOCK GGS - PTGGS": 14,
    "STOCK GHL - PTGGS": 5,
    "STOCK GHM - PTGGS": 14,
    "STOCK GHTM - PTGGS": 5,
    "STOCK GHTI - PTGGS": 14,
    "STOCK GHI - PTGGS": 3,
    "STOCK GHDS - PTGGS": 3,
    "STOCK GHPD - PTGGS": 8,
    "STOCK GHKR - PTGGS": 8,
    "STOCK GHTU - PTGGS": 8,
    "STOCK GHSR - PTGGS": 8,
    "STOCK GHGI - PTGGS": 8,
    "STOCK GHAN - PTGGS": 14,
}

BATCH_SIZE = 300


@frappe.whitelist()
def scheduled_update_stock_cover_snapshot():
    today = nowdate()
    from_date = add_days(today, -180)

    # -------------------------------------------------
    # 1. ADS 180 (PER ITEM + PER WAREHOUSE)
    # -------------------------------------------------
    ads_map = {
        (r.item_code, r.warehouse): flt(r.ads_180)
        for r in frappe.db.sql("""
            SELECT
                sii.item_code,
                sii.warehouse,
                SUM(sii.qty) / 180 AS ads_180
            FROM `tabSales Invoice Item` sii
            INNER JOIN `tabSales Invoice` si
                ON si.name = sii.parent
            WHERE
                si.docstatus = 1
                AND si.posting_date >= %s
            GROUP BY
                sii.item_code,
                sii.warehouse
        """, from_date, as_dict=True)
    }

    # -------------------------------------------------
    # 2. Actual Stock (BIN)
    # -------------------------------------------------
    bin_rows = frappe.db.sql("""
        SELECT
            b.item_code,
            b.warehouse,
            b.actual_qty,
            i.item_name
        FROM `tabBin` b
        INNER JOIN `tabItem` i
            ON i.name = b.item_code
    """, as_dict=True)

    if not bin_rows:
        return

    rows = []

    for r in bin_rows:
        warehouse = r.warehouse
        default_factor = WAREHOUSE_FACTOR.get(warehouse, 0)

        # Skip warehouse yang memang tidak ikut perhitungan
        if not default_factor:
            continue

        item_code = r.item_code
        item_name = r.item_name
        actual_stock = flt(r.actual_qty)

        # 🔑 ADS PER ITEM + WAREHOUSE
        ads_180 = flt(ads_map.get((item_code, warehouse), 0))

        # -------------------------------------------------
        # 3. Calculation
        # -------------------------------------------------
        if ads_180 > 0:
            scd_180 = actual_stock / ads_180

            # Special rule: STOCK GGS
            if warehouse == "STOCK GGS - PTGGS":
                reorder_level = ceil(ads_180 * 30)
                reorder_qty = ceil(ads_180 * 14)
            else:
                reorder_level = ceil(ads_180 * default_factor)
                reorder_qty = reorder_level
        else:
            scd_180 = 0
            reorder_level = 0
            reorder_qty = 0

        name = f"{item_code}::{warehouse}"

        rows.append((
            name,
            item_code,
            item_name,
            warehouse,
            actual_stock,
            ads_180,
            scd_180,
            reorder_level,
            reorder_qty,
            "Transfer",
            today
        ))

    # -------------------------------------------------
    # 4. Replace Snapshot (SAFE FOR SCHEDULER)
    # -------------------------------------------------
    frappe.db.sql("TRUNCATE `tabStock Cover Snapshot`")

    for i in range(0, len(rows), BATCH_SIZE):
        batch = rows[i:i + BATCH_SIZE]

        frappe.db.sql("""
            INSERT INTO `tabStock Cover Snapshot`
            (
                name,
                item_code,
                item_name,
                warehouse,
                actual_stock,
                ads_180,
                scd_180,
                reorder_level,
                reorder_qty,
                transfer_type,
                last_calculated
            )
            VALUES {}
        """.format(
            ",".join(["(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"] * len(batch))
        ),
        sum(batch, ())
        )

    frappe.db.commit()


class StockCoverSnapshot(Document):
    pass
