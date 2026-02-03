import frappe

def execute(filters=None):
    if not filters:
        filters = {}

    columns = [
        {
            "label": "Supplier",
            "fieldname": "supplier",
            "fieldtype": "Link",
            "options": "Supplier",
            "width": 220
        },
        {
            "label": "Total Purchase Amount",
            "fieldname": "total_amount",
            "fieldtype": "Currency",
            "width": 170
        },
        {
            "label": "Total SKU",
            "fieldname": "total_sku",
            "fieldtype": "Int",
            "width": 130
        },
        {
            "label": "Total Purchase Receipt",
            "fieldname": "total_pr",
            "fieldtype": "Int",
            "width": 170
        }
    ]

    conditions = []
    values = {}

    # Filter tanggal
    if filters.get("from_date"):
        conditions.append("pr.posting_date >= %(from_date)s")
        values["from_date"] = filters.get("from_date")

    if filters.get("to_date"):
        conditions.append("pr.posting_date <= %(to_date)s")
        values["to_date"] = filters.get("to_date")

    # Filter supplier (opsional)
    if filters.get("supplier"):
        conditions.append("pr.supplier = %(supplier)s")
        values["supplier"] = filters.get("supplier")

    condition_sql = ""
    if conditions:
        condition_sql = " AND " + " AND ".join(conditions)

    data = frappe.db.sql(
        f"""
        SELECT
            pr.supplier,
            SUM(pri.amount) AS total_amount,
            COUNT(DISTINCT pri.item_code) AS total_sku,
            COUNT(DISTINCT pr.name) AS total_pr
        FROM
            `tabPurchase Receipt` pr
        INNER JOIN
            `tabPurchase Receipt Item` pri
            ON pri.parent = pr.name
        WHERE
            pr.docstatus = 1
            {condition_sql}
        GROUP BY
            pr.supplier
        ORDER BY
            total_amount DESC
        """,
        values,
        as_dict=True
    )

    return columns, data
