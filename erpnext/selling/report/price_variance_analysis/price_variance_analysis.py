import frappe
from frappe.utils import flt


def execute(filters=None):
    if not filters:
        filters = {}

    from_date = filters.get("from_date")
    to_date = filters.get("to_date")
    price_list = filters.get("price_list")
    view_mode = filters.get("view_mode", "Summary")

    if not from_date or not to_date or not price_list:
        frappe.throw("From Date, To Date, dan Price List wajib diisi")

    # ==================================================
    # STEP 1 — Ambil Item Price (Selling)
    # ==================================================
    item_prices = frappe.get_all(
        "Item Price",
        filters={
            "selling": 1,
            "price_list": price_list
        },
        fields=[
            "name",
            "item_code",
            "item_name",
            "price_list",
        ]
    )

    if not item_prices:
        return [], []

    # ==================================================
    # STEP 2 — Bangun EVENT perubahan harga (Layer 3 base)
    # ==================================================
    events = []

    for ip in item_prices:
        history = frappe.get_all(
            "Item Price History",
            filters={
                "parent": ip.name,
                "valid_from": ["between", [from_date, to_date]]
            },
            fields=[
                "valid_from",
                "price_list_rate"
            ],
            order_by="valid_from ASC"
        )

        if not history:
            continue

        prev_rate = None

        # Ambil harga sebelum range
        prev = frappe.db.sql("""
            SELECT price_list_rate
            FROM `tabItem Price History`
            WHERE parent = %s
              AND valid_from < %s
            ORDER BY valid_from DESC
            LIMIT 1
        """, (ip.name, from_date))

        if prev:
            prev_rate = flt(prev[0][0])

        for h in history:
            current_rate = flt(h.price_list_rate)

            if not prev_rate or prev_rate <= 0:
                prev_rate = current_rate
                continue

            if current_rate == prev_rate:
                prev_rate = current_rate
                continue

            impact = current_rate - prev_rate
            variance = (impact / prev_rate) * 100 if prev_rate else 0

            events.append({
                "price_list": ip.price_list,
                "item_code": ip.item_code,
                "item_name": ip.item_name,
                "date": h.valid_from,
                "price_before": prev_rate,
                "price_after": current_rate,
                "absolute_impact": impact,
                "variance_percent": variance,
            })

            prev_rate = current_rate

    if not events:
        return [], []

    # ==================================================
    # LAYER 3 — BY ITEM (EVENT DETAIL)
    # ==================================================
    if view_mode == "By Item":
        columns = [
            {"label": "Date", "fieldname": "date", "fieldtype": "Date", "width": 110},
            {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 140},
            {"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 300},
            {"label": "Price Before", "fieldname": "price_before", "fieldtype": "Currency", "width": 130},
            {"label": "Price After", "fieldname": "price_after", "fieldtype": "Currency", "width": 130},
            {"label": "Absolute Impact", "fieldname": "absolute_impact", "fieldtype": "Currency", "width": 130},
            {"label": "Variance (%)", "fieldname": "variance_percent", "fieldtype": "Percent", "width": 120},
        ]

        data = []
        for e in events:
            data.append({
                "date": e["date"],
                "item_code": e["item_code"],
                "item_name": e["item_name"],
                "price_before": round(e["price_before"], 2),
                "price_after": round(e["price_after"], 2),
                "absolute_impact": round(e["absolute_impact"], 2),
                "variance_percent": round(e["variance_percent"], 2),
            })

        data.sort(key=lambda x: abs(x["absolute_impact"]), reverse=True)
        return columns, data

    # ==================================================
    # LAYER 2 — BY PRICE LIST
    # ==================================================
    if view_mode == "By Price List":
        pl_map = {}

        for e in events:
            pl = e["price_list"]
            if pl not in pl_map:
                pl_map[pl] = {
                    "price_list": pl,
                    "total_before": 0.0,
                    "total_after": 0.0,
                    "items_changed": 0
                }

            pl_map[pl]["total_before"] += e["price_before"]
            pl_map[pl]["total_after"] += e["price_after"]
            pl_map[pl]["items_changed"] += 1

        columns = [
            {"label": "Price List", "fieldname": "price_list", "fieldtype": "Link", "options": "Price List", "width": 200},
            {"label": "Total Before", "fieldname": "total_before", "fieldtype": "Currency", "width": 140},
            {"label": "Total After", "fieldname": "total_after", "fieldtype": "Currency", "width": 140},
            {"label": "Absolute Impact", "fieldname": "absolute_impact", "fieldtype": "Currency", "width": 140},
            {"label": "Variance (%)", "fieldname": "variance_percent", "fieldtype": "Percent", "width": 120},
            {"label": "Events", "fieldname": "items_changed", "fieldtype": "Int", "width": 90},
        ]

        data = []
        for r in pl_map.values():
            impact = r["total_after"] - r["total_before"]
            variance = (impact / r["total_before"]) * 100 if r["total_before"] else 0

            data.append({
                "price_list": r["price_list"],
                "total_before": round(r["total_before"]),
                "total_after": round(r["total_after"]),
                "absolute_impact": round(impact),
                "variance_percent": round(variance, 2),
                "items_changed": r["items_changed"],
            })

        data.sort(key=lambda x: abs(x["absolute_impact"]), reverse=True)
        return columns, data

    # ==================================================
    # LAYER 1 — SUMMARY
    # ==================================================
    total_before = sum(e["price_before"] for e in events)
    total_after = sum(e["price_after"] for e in events)
    impact = total_after - total_before
    variance = (impact / total_before) * 100 if total_before else 0

    columns = [
        {"label": "Metric", "fieldname": "metric", "fieldtype": "Data", "width": 260},
        {"label": "Value", "fieldname": "value", "fieldtype": "Currency", "width": 180},
    ]

    data = [
        {"metric": "Total Price Before", "value": round(total_before)},
        {"metric": "Total Price After", "value": round(total_after)},
        {"metric": "Absolute Impact", "value": round(impact)},
        {"metric": "Net Price Variance (%)", "value": round(variance, 2)},
        {"metric": "Total Price Change Events", "value": len(events)},
    ]

    return columns, data



# import frappe
# from frappe.utils import flt


# def get_last_supplier(item_code):
#     row = frappe.db.sql("""
#         SELECT pi.supplier
#         FROM `tabPurchase Invoice Item` pii
#         JOIN `tabPurchase Invoice` pi ON pi.name = pii.parent
#         WHERE
#             pii.item_code = %s
#             AND pi.docstatus = 1
#         ORDER BY pi.posting_date DESC, pi.creation DESC
#         LIMIT 1
#     """, item_code)

#     return row[0][0] if row else "No Purchase History"


# def execute(filters=None):
#     if not filters:
#         filters = {}

#     from_date = filters.get("from_date")
#     to_date = filters.get("to_date")
#     view_mode = filters.get("view_mode", "Summary")
#     supplier_filter = filters.get("supplier")

#     if not from_date or not to_date:
#         frappe.throw("From Date dan To Date wajib diisi")

#     prices = frappe.get_all(
#         "Item Price",
#         filters={
#             "buying": 1,
#             "valid_from": ["between", [from_date, to_date]],
#         },
#         fields=[
#             "item_code",
#             "item_name",
#             "price_list_rate",
#             "prev_rate",
#         ],
#     )

    # ==================================================
    # LAYER 1 — SUMMARY
    # ==================================================
    if view_mode == "Summary":
        total_before = total_after = 0.0
        items_changed = items_up = items_down = 0

        for p in prices:
            if not p.prev_rate or flt(p.prev_rate) <= 0:
                continue

            before = flt(p.prev_rate)
            after = flt(p.price_list_rate)

            if before == after:
                continue

            total_before += before
            total_after += after
            items_changed += 1

            if after > before:
                items_up += 1
            else:
                items_down += 1

        impact = total_after - total_before
        variance = (impact / total_before * 100) if total_before else 0

        columns = [
            {"label": "Metric", "fieldname": "metric", "fieldtype": "Data", "width": 240},
            {"label": "Value", "fieldname": "value", "fieldtype": "Currency", "width": 180},
        ]

        data = [
            {"metric": "Net Price Variance (%)", "value": round(variance, 2)},
            {"metric": "Total Price Before", "value": round(total_before)},
            {"metric": "Total Price After", "value": round(total_after)},
            {"metric": "Absolute Impact", "value": round(impact)},
            {"metric": "Items Changed", "value": items_changed},
            {"metric": "Items Price Increased", "value": items_up},
            {"metric": "Items Price Decreased", "value": items_down},
        ]

        return columns, data

    # ==================================================
    # LAYER 2 — BY SUPPLIER
    # ==================================================
    if view_mode == "By Supplier":
        supplier_map = {}

        for p in prices:
            if not p.prev_rate or flt(p.prev_rate) <= 0:
                continue

            before = flt(p.prev_rate)
            after = flt(p.price_list_rate)

            if before == after:
                continue

            supplier = get_last_supplier(p.item_code)

            if supplier not in supplier_map:
                supplier_map[supplier] = {
                    "supplier": supplier,
                    "total_before": 0.0,
                    "total_after": 0.0,
                    "items_changed": 0,
                }

            supplier_map[supplier]["total_before"] += before
            supplier_map[supplier]["total_after"] += after
            supplier_map[supplier]["items_changed"] += 1

        data = []
        for s in supplier_map.values():
            impact = s["total_after"] - s["total_before"]
            variance = (impact / s["total_before"] * 100) if s["total_before"] else 0

            data.append({
                "supplier": s["supplier"],
                "total_before": round(s["total_before"], 2),
                "total_after": round(s["total_after"], 2),
                "absolute_impact": round(impact, 2),
                "variance_percent": round(variance, 2),
                "items_changed": s["items_changed"],
            })

        data.sort(key=lambda x: abs(x["absolute_impact"]), reverse=True)

        columns = [
            {"label": "Supplier", "fieldname": "supplier", "fieldtype": "Link", "options": "Supplier", "width": 220},
            {"label": "Total Before", "fieldname": "total_before", "fieldtype": "Currency", "width": 140},
            {"label": "Total After", "fieldname": "total_after", "fieldtype": "Currency", "width": 140},
            {"label": "Absolute Impact", "fieldname": "absolute_impact", "fieldtype": "Currency", "width": 140},
            {"label": "Variance (%)", "fieldname": "variance_percent", "fieldtype": "Percent", "width": 120},
            {"label": "Items Changed", "fieldname": "items_changed", "fieldtype": "Int", "width": 120},
        ]

        return columns, data

    # ==================================================
    # LAYER 3 — BY ITEM (FINAL)
    # ==================================================
    data = []

    for p in prices:
        if not p.prev_rate or flt(p.prev_rate) <= 0:
            continue

        before = flt(p.prev_rate)
        after = flt(p.price_list_rate)

        if before == after:
            continue

        supplier = get_last_supplier(p.item_code)

        if supplier_filter and supplier != supplier_filter:
            continue

        impact = after - before
        variance = (impact / before * 100) if before else 0

        data.append({
            "supplier": supplier,
            "item_code": p.item_code,
            "item_name": p.item_name,
            "price_before": round(before, 2),
            "price_after": round(after, 2),
            "absolute_impact": round(impact, 2),
            "variance_percent": round(variance, 2),
        })

    data.sort(key=lambda x: abs(x["absolute_impact"]), reverse=True)

    columns = [
        {"label": "Supplier", "fieldname": "supplier", "fieldtype": "Link", "options": "Supplier", "width": 180},
        {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 140},
        {"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 350},
        {"label": "Price Before", "fieldname": "price_before", "fieldtype": "Currency", "width": 130},
        {"label": "Price After", "fieldname": "price_after", "fieldtype": "Currency", "width": 130},
        {"label": "Absolute Impact", "fieldname": "absolute_impact", "fieldtype": "Currency", "width": 130},
        {"label": "Variance (%)", "fieldname": "variance_percent", "fieldtype": "Percent", "width": 120},
    ]

    return columns, data

# import frappe
# from frappe.utils import flt


# def get_last_supplier(item_code):
#     row = frappe.db.sql("""
#         SELECT pi.supplier
#         FROM `tabPurchase Invoice Item` pii
#         JOIN `tabPurchase Invoice` pi ON pi.name = pii.parent
#         WHERE
#             pii.item_code = %s
#             AND pi.docstatus = 1
#         ORDER BY pi.posting_date DESC, pi.creation DESC
#         LIMIT 1
#     """, item_code)

#     return row[0][0] if row else "No Purchase History"


# def execute(filters=None):
#     if not filters:
#         filters = {}

#     from_date = filters.get("from_date")
#     to_date = filters.get("to_date")
#     view_mode = filters.get("view_mode", "Summary")

#     if not from_date or not to_date:
#         frappe.throw("From Date dan To Date wajib diisi")

#     prices = frappe.get_all(
#         "Item Price",
#         filters={
#             "buying": 1,
#             "valid_from": ["between", [from_date, to_date]],
#         },
#         fields=[
#             "item_code",
#             "price_list_rate",
#             "prev_rate",
#         ],
#     )

#     # ==================================================
#     # LAYER 1 — SUMMARY (KPI)
#     # ==================================================
#     if view_mode == "Summary":
#         total_before = 0.0
#         total_after = 0.0
#         items_changed = 0
#         items_up = 0
#         items_down = 0

#         for p in prices:
#             if not p.prev_rate or flt(p.prev_rate) <= 0:
#                 continue

#             before = flt(p.prev_rate)
#             after = flt(p.price_list_rate)

#             if before == after:
#                 continue

#             total_before += before
#             total_after += after
#             items_changed += 1

#             if after > before:
#                 items_up += 1
#             else:
#                 items_down += 1

#         absolute_impact = total_after - total_before
#         variance_percent = (
#             (absolute_impact / total_before) * 100 if total_before else 0
#         )

#         columns = [
#             {"label": "Metric", "fieldname": "metric", "fieldtype": "Data", "width": 240},
#             {"label": "Value", "fieldname": "value", "fieldtype": "Data", "width": 180},
#         ]

#         data = [
#             {"metric": "Net Price Variance (%)", "value": round(variance_percent, 2)},
#             {"metric": "Total Price Before", "value": round(total_before, 2)},
#             {"metric": "Total Price After", "value": round(total_after, 2)},
#             {"metric": "Absolute Impact", "value": round(absolute_impact, 2)},
#             {"metric": "Items Changed", "value": items_changed},
#             {"metric": "Items Price Increased", "value": items_up},
#             {"metric": "Items Price Decreased", "value": items_down},
#         ]

#         return columns, data

#     # ==================================================
#     # LAYER 2 — BY SUPPLIER
#     # ==================================================
#     supplier_map = {}

#     for p in prices:
#         if not p.prev_rate or flt(p.prev_rate) <= 0:
#             continue

#         before = flt(p.prev_rate)
#         after = flt(p.price_list_rate)

#         if before == after:
#             continue

#         supplier = get_last_supplier(p.item_code)

#         if supplier not in supplier_map:
#             supplier_map[supplier] = {
#                 "supplier": supplier,
#                 "total_before": 0.0,
#                 "total_after": 0.0,
#                 "items_changed": 0,
#             }

#         supplier_map[supplier]["total_before"] += before
#         supplier_map[supplier]["total_after"] += after
#         supplier_map[supplier]["items_changed"] += 1

#     data = []
#     for s in supplier_map.values():
#         impact = s["total_after"] - s["total_before"]
#         variance_percent = (
#             (impact / s["total_before"]) * 100 if s["total_before"] else 0
#         )

#         data.append({
#             "supplier": s["supplier"],
#             "total_before": round(s["total_before"], 2),
#             "total_after": round(s["total_after"], 2),
#             "absolute_impact": round(impact, 2),
#             "variance_percent": round(variance_percent, 2),
#             "items_changed": s["items_changed"],
#         })

#     data.sort(key=lambda x: abs(x["absolute_impact"]), reverse=True)

#     columns = [
#         {"label": "Supplier", "fieldname": "supplier", "fieldtype": "Link", "options": "Supplier", "width": 220},
#         {"label": "Total Before", "fieldname": "total_before", "fieldtype": "Currency", "width": 140},
#         {"label": "Total After", "fieldname": "total_after", "fieldtype": "Currency", "width": 140},
#         {"label": "Absolute Impact", "fieldname": "absolute_impact", "fieldtype": "Currency", "width": 140},
#         {"label": "Variance (%)", "fieldname": "variance_percent", "fieldtype": "Percent", "width": 120},
#         {"label": "Items Changed", "fieldname": "items_changed", "fieldtype": "Int", "width": 120},
#     ]

#     return columns, data

