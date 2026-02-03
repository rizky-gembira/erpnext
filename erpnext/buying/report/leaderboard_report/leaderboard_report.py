
import frappe


def execute(filters=None):
    if not filters:
        filters = {}
        
    if filters.get("show_supplier_share"):
        return get_supplier_share_contribution(filters)

    if filters.get("show_pareto_mode"):
        return get_supplier_pareto_analysis(filters)   

    if filters.get("show_high_dependency"):
        return get_supplier_dependency(filters)

    if filters.get("show_top_item"):
        return get_item_view(filters)

    return get_supplier_leaderboard(filters)


# ======================================================
# SHARED CONDITION BUILDER
# ======================================================
def get_conditions(filters):
    conditions = []
    values = {}

    if filters.get("from_date"):
        conditions.append("pr.posting_date >= %(from_date)s")
        values["from_date"] = filters.get("from_date")
 

    if filters.get("to_date"):
        conditions.append("pr.posting_date <= %(to_date)s")
        values["to_date"] = filters.get("to_date")

    if filters.get("supplier"):
        conditions.append("pr.supplier = %(supplier)s")
        values["supplier"] = filters.get("supplier")

    condition_sql = ""
    if conditions:
        condition_sql = " AND " + " AND ".join(conditions)

    return condition_sql, values


# ======================================================
# MODE 1 : SUPPLIER LEADERBOARD
# ======================================================
def get_supplier_leaderboard(filters):

    columns = [
        {"label": "Supplier", "fieldname": "supplier", "fieldtype": "Link", "options": "Supplier", "width": 220},
        {"label": "Total SKU", "fieldname": "total_sku", "fieldtype": "Int", "width": 130},
        {"label": "Total Purchase Receipt", "fieldname": "total_pr", "fieldtype": "Int", "width": 170},
        {"label": "Total Purchase Amount", "fieldname": "total_amount", "fieldtype": "Currency", "width": 170}
    ]

    condition_sql, values = get_conditions(filters)

    data = frappe.db.sql(
        f"""
        SELECT
            pr.supplier,
            SUM(pri.amount) AS total_amount,
            COUNT(DISTINCT pri.item_code) AS total_sku,
            COUNT(DISTINCT pr.name) AS total_pr
        FROM `tabPurchase Receipt` pr
        INNER JOIN `tabPurchase Receipt Item` pri
            ON pri.parent = pr.name
        WHERE pr.docstatus = 1
            {condition_sql}
        GROUP BY pr.supplier
        ORDER BY total_amount DESC
        """,
        values,
        as_dict=True
    )

    return columns, data


# ======================================================
# MODE 2 : ITEM VIEW
# ======================================================
def get_item_view(filters):

    columns = [
        {"label": "Supplier", "fieldname": "supplier", "fieldtype": "Link", "options": "Supplier", "width": 200},
        {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 160},
        {"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 220},
        {"label": "Total Qty", "fieldname": "total_qty", "fieldtype": "Float", "width": 120},
        {"label": "UOM", "fieldname": "uom", "fieldtype": "Data", "width": 90},
        {"label": "Total Item Value", "fieldname": "total_amount", "fieldtype": "Currency", "width": 160}
    ]

    condition_sql, values = get_conditions(filters)

    data = frappe.db.sql(
        f"""
        SELECT
            pr.supplier,
            pri.item_code,
            pri.item_name,
            SUM(pri.qty) AS total_qty,
            pri.uom,
            SUM(pri.amount) AS total_amount
        FROM `tabPurchase Receipt` pr
        INNER JOIN `tabPurchase Receipt Item` pri
            ON pri.parent = pr.name
        WHERE pr.docstatus = 1
            {condition_sql}
        GROUP BY pr.supplier, pri.item_code, pri.uom
        ORDER BY total_amount DESC
        """,
        values,
        as_dict=True
    )

    return columns, data

# ======================================================
# MODE 3 : SUPPLIER DEPENDENCY ANALYSIS
# ======================================================
def get_supplier_dependency(filters):

    columns = [
        {"label": "Supplier", "fieldname": "supplier", "fieldtype": "Link", "options": "Supplier", "width": 220},
        {"label": "Total SKU", "fieldname": "total_sku", "fieldtype": "Int", "width": 130},
        {"label": "Total PR", "fieldname": "total_pr", "fieldtype": "Int", "width": 120},
        {"label": "Total Purchase Amount", "fieldname": "total_amount", "fieldtype": "Currency", "width": 180},
        {"label": "Dependency Ratio", "fieldname": "dependency_ratio", "fieldtype": "Float", "width": 150},
        {"label": "Risk Level", "fieldname": "risk_level", "fieldtype": "Data", "width": 120}
    ]

    condition_sql, values = get_conditions(filters)

    raw = frappe.db.sql(
        f"""
        SELECT
            pr.supplier,
            COUNT(DISTINCT pri.item_code) AS total_sku,
            COUNT(DISTINCT pr.name) AS total_pr,
            SUM(pri.amount) AS total_amount
        FROM `tabPurchase Receipt` pr
        INNER JOIN `tabPurchase Receipt Item` pri
            ON pri.parent = pr.name
        WHERE pr.docstatus = 1
            {condition_sql}
        GROUP BY pr.supplier
        """,
        values,
        as_dict=True
    )

    data = []

    for r in raw:
        total_sku = r["total_sku"] or 0
        total_pr = r["total_pr"] or 0
        total_amount = r["total_amount"] or 0

        ratio = round(total_sku / total_pr, 2) if total_pr else 0

        if ratio >= 4:
            risk = "High"
        elif ratio >= 2:
            risk = "Medium"
        else:
            risk = "Low"

        # FILTER BY RISK LEVEL (OPTIONAL)
        if filters.get("risk_level") and filters.get("risk_level") != risk:
            continue

        data.append({
            "supplier": r["supplier"],
            "total_sku": total_sku,
            "total_pr": total_pr,
            "total_amount": total_amount,
            "dependency_ratio": ratio,
            "risk_level": risk
        })

    return columns, data



# ======================================================
# MODE 4 : SUPPLIER SHARE CONTRIBUTION
# ======================================================
def get_supplier_share_contribution(filters):

    columns = [
        {"label": "Supplier", "fieldname": "supplier", "fieldtype": "Link", "options": "Supplier", "width": 220},
        {"label": "Total Purchase Amount", "fieldname": "total_amount", "fieldtype": "Currency", "width": 180},
        {"label": "Purchase Share (%)", "fieldname": "purchase_share", "fieldtype": "Percent", "width": 160},
        {"label": "Share Risk Level", "fieldname": "share_risk", "fieldtype": "Data", "width": 160},
    ]

    condition_sql, values = get_conditions(filters)

    # Ambil total pembelian per supplier
    raw = frappe.db.sql(
        f"""
        SELECT
            pr.supplier,
            SUM(pri.amount) AS total_amount
        FROM `tabPurchase Receipt` pr
        INNER JOIN `tabPurchase Receipt Item` pri
            ON pri.parent = pr.name
        WHERE pr.docstatus = 1
            {condition_sql}
        GROUP BY pr.supplier
        """,
        values,
        as_dict=True
    )

    grand_total = sum(r["total_amount"] or 0 for r in raw) or 1
    data = []

    for r in raw:
        share = round((r["total_amount"] / grand_total) * 100, 2)

        if share >= 40:
            risk = "High Concentration"
        elif share >= 20:
            risk = "Medium"
        else:
            risk = "Healthy"

        data.append({
            "supplier": r["supplier"],
            "total_amount": r["total_amount"],
            "purchase_share": share,
            "share_risk": risk
        })

    # Urutkan dari share terbesar
    data.sort(key=lambda x: x["purchase_share"], reverse=True)

    return columns, data

# ======================================================
# MODE 5 : SUPPLIER PARETO ANALYSIS (80/20)
# ======================================================
def get_supplier_pareto_analysis(filters):

    columns = [
        {"label": "Supplier", "fieldname": "supplier", "fieldtype": "Link", "options": "Supplier", "width": 220},
        {"label": "Total Purchase Amount", "fieldname": "total_amount", "fieldtype": "Currency", "width": 180},
        {"label": "Purchase Share (%)", "fieldname": "purchase_share", "fieldtype": "Percent", "width": 150},
        {"label": "Cumulative Share (%)", "fieldname": "cumulative_share", "fieldtype": "Percent", "width": 170},
        {"label": "Pareto Group", "fieldname": "pareto_group", "fieldtype": "Data", "width": 140},
    ]

    condition_sql, values = get_conditions(filters)

    raw = frappe.db.sql(
        f"""
        SELECT
            pr.supplier,
            SUM(pri.amount) AS total_amount
        FROM `tabPurchase Receipt` pr
        INNER JOIN `tabPurchase Receipt Item` pri
            ON pri.parent = pr.name
        WHERE pr.docstatus = 1
            {condition_sql}
        GROUP BY pr.supplier
        ORDER BY total_amount DESC
        """,
        values,
        as_dict=True
    )

    grand_total = sum(r["total_amount"] or 0 for r in raw) or 1

    data = []
    cumulative = 0

    for r in raw:
        amount = r["total_amount"] or 0
        share = round((amount / grand_total) * 100, 2)
        cumulative += share

        pareto_flag = "YES" if cumulative <= 80 else "NO"

        data.append({
            "supplier": r["supplier"],
            "total_amount": amount,
            "purchase_share": share,
            "cumulative_share": round(cumulative, 2),
            "pareto_group": pareto_flag
        })

    return columns, data


# # ======================================================
# # MODE 3 : SUPPLIER DEPENDENCY ANALYSIS
# # ======================================================
# def get_supplier_dependency(filters):

#     columns = [
#         {"label": "Supplier", "fieldname": "supplier", "fieldtype": "Link", "options": "Supplier", "width": 220},
#         {"label": "Total SKU", "fieldname": "total_sku", "fieldtype": "Int", "width": 130},
#         {"label": "Total PR", "fieldname": "total_pr", "fieldtype": "Int", "width": 120},
#         {"label": "Dependency Ratio", "fieldname": "dependency_ratio", "fieldtype": "Float", "width": 150},
#         {"label": "Risk Level", "fieldname": "risk_level", "fieldtype": "Data", "width": 120}
#     ]

#     condition_sql, values = get_conditions(filters)

#     raw = frappe.db.sql(
#         f"""
#         SELECT
#             pr.supplier,
#             COUNT(DISTINCT pri.item_code) AS total_sku,
#             COUNT(DISTINCT pr.name) AS total_pr
#         FROM `tabPurchase Receipt` pr
#         INNER JOIN `tabPurchase Receipt Item` pri
#             ON pri.parent = pr.name
#         WHERE pr.docstatus = 1
#             {condition_sql}
#         GROUP BY pr.supplier
#         """,
#         values,
#         as_dict=True
#     )

#     data = []

#     for r in raw:
#         total_sku = r["total_sku"] or 0
#         total_pr = r["total_pr"] or 0

#         ratio = round(total_sku / total_pr, 2) if total_pr else 0

#         if ratio >= 4:
#             risk = "High"
#         elif ratio >= 2:
#             risk = "Medium"
#         else:
#             risk = "Low"

#         # FILTER BY RISK LEVEL (OPTIONAL)
#         if filters.get("risk_level") and filters.get("risk_level") != risk:
#             continue

#         data.append({
#             "supplier": r["supplier"],
#             "total_sku": total_sku,
#             "total_pr": total_pr,
#             "dependency_ratio": ratio,
#             "risk_level": risk
#         })

#     return columns, data
