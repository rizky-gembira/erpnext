import frappe


def execute(filters=None):
    columns = get_columns()
    data = get_data(filters)
    return columns, data


def get_columns():
    return [
        {
            "label": "Material Request",
            "fieldname": "material_request",
            "fieldtype": "Link",
            "options": "Material Request",
            "width": 170
        },
        {
            "label": "Tanggal",
            "fieldname": "transaction_date",
            "fieldtype": "Date",
            "width": 100
        },
        {
            "label": "Status",
            "fieldname": "status",
            "fieldtype": "Data",
            "width": 100
        },
        {
            "label": "Item Code",
            "fieldname": "item_code",
            "fieldtype": "Link",
            "options": "Item",
            "width": 120
        },
        {
            "label": "Item Name",
            "fieldname": "item_name",
            "fieldtype": "Data",
            "width": 500
        },
        {
            "label": "Qty",
            "fieldname": "qty",
            "fieldtype": "Float",
            "width": 80
        },
        {
            "label": "Warehouse Asal",
            "fieldname": "custom_asal",
            "fieldtype": "Link",
            "options": "Warehouse",
            "width": 180
        },
        {
            "label": "Warehouse Tujuan",
            "fieldname": "custom_tujuan",
            "fieldtype": "Link",
            "options": "Warehouse",
            "width": 180
        }
    ]


def get_data(filters):
    conditions = []
    values = {}

    # AUTO Replenishment - Material Transfer - masih Draft
    conditions.append("mr.name LIKE 'AUTO%%'")
    conditions.append("mr.material_request_type = 'Material Transfer'")
    conditions.append("mr.status = 'Pending'")

    # Filter Warehouse Asal
    if filters and filters.get("custom_asal"):
        conditions.append("mr.custom_asal = %(custom_asal)s")
        values["custom_asal"] = filters["custom_asal"]

    # Filter Warehouse Tujuan
    if filters and filters.get("custom_tujuan"):
        conditions.append("mr.custom_tujuan = %(custom_tujuan)s")
        values["custom_tujuan"] = filters["custom_tujuan"]

    # Filter Item
    if filters and filters.get("item_code"):
        conditions.append("mri.item_code = %(item_code)s")
        values["item_code"] = filters["item_code"]

    where_clause = " AND ".join(conditions)

    query = f"""
        SELECT
            mr.name AS material_request,
            mr.transaction_date,
            mr.status,
            mri.item_code,
            mri.item_name,
            mri.qty,
            mr.custom_asal,
            mr.custom_tujuan
        FROM `tabMaterial Request` mr
        INNER JOIN `tabMaterial Request Item` mri
            ON mri.parent = mr.name
        WHERE {where_clause}
        ORDER BY mr.transaction_date DESC, mr.name DESC
    """

    return frappe.db.sql(query, values, as_dict=True)
