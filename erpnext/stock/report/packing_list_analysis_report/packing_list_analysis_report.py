# import frappe
# from frappe.utils import add_months, getdate, flt

# def execute(filters=None):
#     if not filters:
#         filters = {}

#     columns = get_columns()
#     data = get_data(filters)

#     return columns, data


# def get_columns():
#     return [
#         {"label": "Packing List", "fieldname": "packing_list", "fieldtype": "Link", "options": "Packing List", "width": 150},
#         {"label": "Supplier", "fieldname": "supplier", "fieldtype": "Link", "options": "Supplier", "width": 150},
#         {"label": "Tanggal", "fieldname": "posting_date", "fieldtype": "Date", "width": 100},
#         {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 120},
#         {"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 180},
#         {"label": "Qty", "fieldname": "qty", "fieldtype": "Float", "width": 80},
#         {"label": "UOM", "fieldname": "uom", "fieldtype": "Link", "options": "UOM", "width": 80},
#         {"label": "Harga Beli Asli", "fieldname": "harga_beli_asli", "fieldtype": "Currency", "width": 130},
#         {"label": "Harga Beli + PPN", "fieldname": "harga_beli_ppn", "fieldtype": "Currency", "width": 130},
#         {"label": "Harga Beli + Ongkir (Opsi 1)", "fieldname": "harga_beli_ongkir_opsi1", "fieldtype": "Currency", "width": 160},
#         {"label": "Harga Beli + Ongkir (Opsi 2)", "fieldname": "harga_beli_ongkir_opsi2", "fieldtype": "Currency", "width": 160},
#         {"label": "Harga Jual Lama", "fieldname": "harga_jual_lama", "fieldtype": "Currency", "width": 130},
#         {"label": "Harga Jual Baru", "fieldname": "harga_jual_baru", "fieldtype": "Currency", "width": 130},
#         {"label": "Selisih", "fieldname": "selisih", "fieldtype": "Currency", "width": 120},
#         {"label": "Status", "fieldname": "status", "fieldtype": "Data", "width": 100}
#     ]


# def get_data(filters):
#     # Ambil data Packing List & child table details
#     pl_items = frappe.db.sql("""
#         SELECT
#             pl.name AS packing_list,
#             d.supplier,
#             pl.tanggal AS posting_date,
#             pl.biaya_kirim,
#             d.item_code,
#             d.item_name,
#             d.isi AS qty,
#             d.uom_isi AS uom,
#             d.rate AS harga_beli_asli,
#             d.total AS total_beli,
#             d.tax_included
#         FROM
#             `tabPacking List` pl
#         INNER JOIN
#             `tabPacking List Details` d ON d.parent = pl.name
#         WHERE
#             pl.docstatus = 1
#             {conditions}
#         ORDER BY
#             pl.tanggal DESC
#     """.format(
#         conditions=get_conditions(filters)
#     ), filters, as_dict=True)

#     data = []

#     for row in pl_items:
#         # Harga beli + PPN (kalau tax_included False, tambahkan 11%)
#         harga_beli_ppn = row.harga_beli_asli
#         if not row.tax_included:
#             harga_beli_ppn *= 1.11

#         # Ongkir Opsi 1: proporsional berdasarkan total beli
#         total_beli_semua = sum(r.total_beli for r in pl_items if r.packing_list == row.packing_list)
#         ongkir_opsi1 = (row.total_beli / total_beli_semua * row.biaya_kirim) if total_beli_semua else 0
#         harga_beli_ongkir_opsi1 = harga_beli_ppn + (ongkir_opsi1 / row.qty if row.qty else 0)

#         # Ongkir Opsi 2: rata per unit
#         total_qty_semua = sum(r.qty for r in pl_items if r.packing_list == row.packing_list)
#         ongkir_opsi2 = (row.biaya_kirim / total_qty_semua) if total_qty_semua else 0
#         harga_beli_ongkir_opsi2 = harga_beli_ppn + ongkir_opsi2

        # # Ambil harga jual lama & baru (1 bulan sebelum & sesudah tanggal PR)
        # harga_jual_lama = get_selling_price(row.item_code, add_months(getdate(row.posting_date), -1))
        # harga_jual_baru = get_selling_price(row.item_code, add_months(getdate(row.posting_date), 1))

        # # Status perubahan harga
        # status = "Belum diubah"
        # if harga_jual_baru and harga_jual_lama and flt(harga_jual_baru) != flt(harga_jual_lama):
        #     status = "Sudah diubah"

#         data.append({
#             "packing_list": row.packing_list,
#             "supplier": row.supplier,
#             "posting_date": row.posting_date,
#             "item_code": row.item_code,
#             "item_name": row.item_name,
#             "qty": row.qty,
#             "uom": row.uom,
#             "harga_beli_asli": row.harga_beli_asli,
#             "harga_beli_ppn": harga_beli_ppn,
#             "harga_beli_ongkir_opsi1": harga_beli_ongkir_opsi1,
#             "harga_beli_ongkir_opsi2": harga_beli_ongkir_opsi2,
#             "harga_jual_lama": harga_jual_lama,
#             "harga_jual_baru": harga_jual_baru,
#             "selisih": (harga_jual_baru - harga_jual_lama) if harga_jual_baru and harga_jual_lama else 0,
#             "status": status
#         })

#     return data


# def get_conditions(filters):
#     conditions = ""
#     if filters.get("supplier"):
#         conditions += " AND pl.supplier = %(supplier)s"
#     if filters.get("from_date"):
#         conditions += " AND pl.posting_date >= %(from_date)s"
#     if filters.get("to_date"):
#         conditions += " AND pl.posting_date <= %(to_date)s"
#     return conditions


# def get_selling_price(item_code, target_date):
#     """Ambil harga jual pada tanggal tertentu (terdekat sebelum tanggal tsb)"""
#     price = frappe.db.sql("""
#         SELECT price_list_rate
#         FROM `tabItem Price`
#         WHERE item_code = %s
#           AND selling = 1
#           AND price_list_rate IS NOT NULL
#           AND valid_from <= %s
#         ORDER BY valid_from DESC
#         LIMIT 1
#     """, (item_code, target_date))
#     return flt(price[0][0]) if price else 0
# import frappe
# from frappe.utils import flt

# def execute(filters=None):
#     if not filters:
#         filters = {}

#     columns = get_columns()
#     data = get_data(filters)

#     return columns, data


# def get_columns():
#     return [
#         {"label": "Packing List", "fieldname": "packing_list", "fieldtype": "Link", "options": "Packing List", "width": 150},
#         {"label": "Supplier", "fieldname": "supplier", "fieldtype": "Link", "options": "Supplier", "width": 150},
#         {"label": "Tanggal", "fieldname": "posting_date", "fieldtype": "Date", "width": 100},
#         {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 120},
#         {"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 180},
#         {"label": "Qty", "fieldname": "qty", "fieldtype": "Float", "width": 80},
#         {"label": "UOM", "fieldname": "uom", "fieldtype": "Link", "options": "UOM", "width": 80},
#         {"label": "Kubikasi", "fieldname": "kubikasi", "fieldtype": "Float", "width": 100},
#         {"label": "Harga Beli Asli", "fieldname": "harga_beli_asli", "fieldtype": "Currency", "width": 130},
#         {"label": "Harga Beli + PPN", "fieldname": "harga_beli_ppn", "fieldtype": "Currency", "width": 130},
#         {"label": "Harga Beli + Ongkir (Opsi 1)", "fieldname": "harga_beli_ongkir_opsi1", "fieldtype": "Currency", "width": 160},
#         {"label": "Harga Beli + Ongkir (Opsi 2)", "fieldname": "harga_beli_ongkir_opsi2", "fieldtype": "Currency", "width": 160}
#     ]


# def get_data(filters):
#     pl_items = frappe.db.sql("""
#         SELECT
#             pl.name AS packing_list,
#             d.supplier,
#             pl.tanggal AS posting_date,
#             pl.biaya_kirim,
#             d.item_code,
#             d.item_name,
#             d.isi AS qty,
#             d.uom_isi AS uom,
#             d.kubikasi,
#             CASE 
#                 WHEN d.tax_included = 1 THEN d.rate / 1.11
#                 ELSE d.rate
#             END AS harga_beli_asli,
#             d.total AS total_beli,
#             d.tax_included
#         FROM
#             `tabPacking List` pl
#         INNER JOIN
#             `tabPacking List Details` d ON d.parent = pl.name
#         WHERE
#             pl.docstatus = 1
#             {conditions}
#         ORDER BY
#             pl.tanggal DESC
#     """.format(
#         conditions=get_conditions(filters)
#     ), filters, as_dict=True)

#     data = []
#     for row in pl_items:
#         # Harga beli + PPN
#         harga_beli_ppn = row.harga_beli_asli
#         if not row.tax_included:
#             harga_beli_ppn *= 1.11

#         # Ongkir Opsi 1 (proporsional berdasarkan total beli)
#         total_beli_semua = sum(r.total_beli for r in pl_items if r.packing_list == row.packing_list)
#         ongkir_opsi1 = (row.total_beli / total_beli_semua * row.biaya_kirim) if total_beli_semua else 0
#         harga_beli_ongkir_opsi1 = harga_beli_ppn + (ongkir_opsi1 / row.qty if row.qty else 0)

#         # Ongkir Opsi 2 (rata per unit)
#         total_qty_semua = sum(r.qty for r in pl_items if r.packing_list == row.packing_list)
#         ongkir_opsi2 = (row.biaya_kirim / total_qty_semua) if total_qty_semua else 0
#         harga_beli_ongkir_opsi2 = harga_beli_ppn + ongkir_opsi2

#         data.append({
#             "packing_list": row.packing_list,
#             "supplier": row.supplier,
#             "posting_date": row.posting_date,
#             "item_code": row.item_code,
#             "item_name": row.item_name,
#             "qty": row.qty,
#             "uom": row.uom,
#             "kubikasi": row.kubikasi,
#             "harga_beli_asli": row.harga_beli_asli,
#             "harga_beli_ppn": harga_beli_ppn,
#             "harga_beli_ongkir_opsi1": harga_beli_ongkir_opsi1,
#             "harga_beli_ongkir_opsi2": harga_beli_ongkir_opsi2
#         })

#     return data


# def get_conditions(filters):
#     conditions = ""
#     if filters.get("nomor_packing_list"):
#         conditions += " AND pl.name = %(nomor_packing_list)s"
#     if filters.get("supplier"):
#         # supplier ada di child table `d`
#         conditions += " AND d.supplier = %(supplier)s"
#     if filters.get("expedisi"):
#         conditions += " AND pl.expedisi = %(expedisi)s"
#     if filters.get("kapal"):
#         conditions += " AND pl.kapal = %(kapal)s"
#     if filters.get("from_date"):
#         conditions += " AND pl.tanggal >= %(from_date)s"
#     if filters.get("to_date"):
#         conditions += " AND pl.tanggal <= %(to_date)s"
#     return conditions


# import frappe
# from frappe.utils import flt

# def execute(filters=None):
#     if not filters:
#         filters = {}

#     columns = get_columns()
#     data = get_data(filters)

#     return columns, data


# def get_columns():
#     return [
#         {"label": "Packing List", "fieldname": "packing_list", "fieldtype": "Link", "options": "Packing List", "width": 150},
#         {"label": "Supplier", "fieldname": "supplier", "fieldtype": "Link", "options": "Supplier", "width": 150},
#         {"label": "Tanggal", "fieldname": "posting_date", "fieldtype": "Date", "width": 100},
#         {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 120},
#         {"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 180},
#         {"label": "Qty", "fieldname": "qty", "fieldtype": "Float", "width": 80},
#         {"label": "UOM", "fieldname": "uom", "fieldtype": "Link", "options": "UOM", "width": 80},
#         {"label": "Kubikasi", "fieldname": "kubikasi", "fieldtype": "Float", "width": 100},
#         {"label": "Harga Beli + PPN", "fieldname": "harga_beli_ppn", "fieldtype": "Currency", "width": 130},
#         {"label": "Harga Beli + Ongkir (Opsi 1)", "fieldname": "harga_beli_ongkir_opsi1", "fieldtype": "Currency", "width": 160},
#         {"label": "Harga Beli + Ongkir (Opsi 2)", "fieldname": "harga_beli_ongkir_opsi2", "fieldtype": "Currency", "width": 160},
#         {"label": "Status Harga Jual", "fieldname": "status_harga_jual", "fieldtype": "Data", "width": 150}
#     ]


# def get_data(filters):
#     pl_items = frappe.db.sql("""
#         SELECT
#             pl.name AS packing_list,
#             d.supplier,
#             pl.tanggal AS posting_date,
#             pl.biaya_kirim,
#             d.item_code,
#             d.item_name,
#             d.isi AS qty,
#             d.uom_isi AS uom,
#             d.kubikasi,
#             CASE 
#                 WHEN d.tax_included = 1 THEN d.rate / 1.11
#                 ELSE d.rate
#             END AS harga_beli_asli,
#             d.total AS total_beli,
#             d.tax_included
#         FROM
#             `tabPacking List` pl
#         INNER JOIN
#             `tabPacking List Details` d ON d.parent = pl.name
#         WHERE
#             pl.docstatus = 1
#             {conditions}
#         ORDER BY
#             pl.tanggal DESC
#     """.format(
#         conditions=get_conditions(filters)
#     ), filters, as_dict=True)

#     data = []
#     for row in pl_items:
#         # Harga beli + PPN
#         harga_beli_ppn = row.harga_beli_asli
#         if not row.tax_included:
#             harga_beli_ppn *= 1.11

#         # Ongkir Opsi 1 (proporsional berdasarkan total beli)
#         total_beli_semua = sum(r.total_beli for r in pl_items if r.packing_list == row.packing_list)
#         ongkir_opsi1 = (row.total_beli / total_beli_semua * row.biaya_kirim) if total_beli_semua else 0
#         harga_beli_ongkir_opsi1 = harga_beli_ppn + (ongkir_opsi1 / row.qty if row.qty else 0)

#         # Ongkir Opsi 2 (rata per unit)
#         total_qty_semua = sum(r.qty for r in pl_items if r.packing_list == row.packing_list)
#         ongkir_opsi2 = (row.biaya_kirim / total_qty_semua) if total_qty_semua else 0
#         harga_beli_ongkir_opsi2 = harga_beli_ppn + ongkir_opsi2

#         # Status perubahan harga jual
#         last_price_change = frappe.db.get_value(
#             "Item Price",
#             {"item_code": row.item_code, "selling": 1},
#             "modified"
#         )
#         status_harga_jual = "Belum Ubah"
#         if last_price_change and last_price_change.date() > row.posting_date:
# 			row.keterangan = "Belum ubah harga jual"


#         data.append({
#             "packing_list": row.packing_list,
#             "supplier": row.supplier,
#             "posting_date": row.posting_date,
#             "item_code": row.item_code,
#             "item_name": row.item_name,
#             "qty": row.qty,
#             "uom": row.uom,
#             "kubikasi": row.kubikasi,
#             "harga_beli_ppn": harga_beli_ppn,
#             "harga_beli_ongkir_opsi1": harga_beli_ongkir_opsi1,
#             "harga_beli_ongkir_opsi2": harga_beli_ongkir_opsi2,
#             "status_harga_jual": status_harga_jual
#         })

#     return data


# def get_conditions(filters):
#     conditions = ""
#     if filters.get("nomor_packing_list"):
#         conditions += " AND pl.name = %(nomor_packing_list)s"
#     if filters.get("supplier"):
#         conditions += " AND d.supplier = %(supplier)s"
#     if filters.get("expedisi"):
#         conditions += " AND pl.expedisi = %(expedisi)s"
#     if filters.get("kapal"):
#         conditions += " AND pl.kapal = %(kapal)s"
#     if filters.get("from_date"):
#         conditions += " AND pl.tanggal >= %(from_date)s"
#     if filters.get("to_date"):
#         conditions += " AND pl.tanggal <= %(to_date)s"
#     return conditions


import frappe
from frappe.utils import flt, getdate

def execute(filters=None):
    if not filters:
        filters = {}

    columns = get_columns()
    data = get_data(filters)

    return columns, data


def get_columns():
    return [
        {"label": "Packing List", "fieldname": "packing_list", "fieldtype": "Link", "options": "Packing List", "width": 150},
        {"label": "Supplier", "fieldname": "supplier", "fieldtype": "Link", "options": "Supplier", "width": 150},
        # {"label": "Tanggal", "fieldname": "posting_date", "fieldtype": "Date", "width": 100},
        {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 120},
        {"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 300},
        {"label": "Qty", "fieldname": "qty", "fieldtype": "Float", "width": 80},
        {"label": "UOM", "fieldname": "uom", "fieldtype": "Link", "options": "UOM", "width": 80},
        {"label": "Kubikasi", "fieldname": "kubikasi", "fieldtype": "Float", "width": 100},
        {"label": "Harga Beli + PPN", "fieldname": "harga_beli_ppn", "fieldtype": "Currency", "width": 130},
        {"label": "Harga Beli + Ongkir (Opsi 1)", "fieldname": "harga_beli_ongkir_opsi1", "fieldtype": "Currency", "width": 160},
        {"label": "Harga Beli + Ongkir (Opsi 2)", "fieldname": "harga_beli_ongkir_opsi2", "fieldtype": "Currency", "width": 160},
        {"label": "Status Harga Jual", "fieldname": "status_harga_jual", "fieldtype": "Data", "width": 150}
    ]


def get_data(filters):
    pl_items = frappe.db.sql("""
        SELECT
            pl.name AS packing_list,
            d.supplier,
            pl.tanggal AS posting_date,
            pl.biaya_kirim,
            d.item_code,
            d.item_name,
            d.isi AS qty,
            d.uom_isi AS uom,
            d.kubikasi,
            CASE 
                WHEN d.tax_included = 1 THEN d.rate / 1.11
                ELSE d.rate
            END AS harga_beli_asli,
            d.total AS total_beli,
            d.tax_included
        FROM
            `tabPacking List` pl
        INNER JOIN
            `tabPacking List Details` d ON d.parent = pl.name
        WHERE
            pl.docstatus = 1
            {conditions}
        ORDER BY
            pl.tanggal DESC
    """.format(
        conditions=get_conditions(filters)
    ), filters, as_dict=True)

    data = []
    for row in pl_items:
        # Harga beli + PPN
        harga_beli_ppn = row.harga_beli_asli
        if not row.tax_included:
            harga_beli_ppn *= 1.11

        # Ongkir Opsi 1 (proporsional berdasarkan total beli)
        total_beli_semua = sum(r.total_beli for r in pl_items if r.packing_list == row.packing_list)
        ongkir_opsi1 = (row.total_beli / total_beli_semua * row.biaya_kirim) if total_beli_semua else 0
        harga_beli_ongkir_opsi1 = harga_beli_ppn + (ongkir_opsi1 / row.qty if row.qty else 0)

        # Ongkir Opsi 2 (rata per unit)
        total_qty_semua = sum(r.qty for r in pl_items if r.packing_list == row.packing_list)
        ongkir_opsi2 = (row.biaya_kirim / total_qty_semua) if total_qty_semua else 0
        harga_beli_ongkir_opsi2 = harga_beli_ppn + ongkir_opsi2

        # Cek perubahan harga jual setelah tanggal packing list (semua price list)
        price_changes = frappe.get_all(
            "Item Price",
            filters={
                "item_code": row.item_code,
                "selling": 1,
                "modified": [">", row.posting_date]
            },
            fields=["name", "price_list", "modified"],
            order_by="modified asc"
        )

        if price_changes:
            status_harga_jual = f"Sudah ubah ({price_changes[0].price_list})"
        else:
            status_harga_jual = "Belum ubah"

        data.append({
            "packing_list": row.packing_list,
            "supplier": row.supplier,
            "posting_date": row.posting_date,
            "item_code": row.item_code,
            "item_name": row.item_name,
            "qty": row.qty,
            "uom": row.uom,
            "kubikasi": row.kubikasi,
            "harga_beli_ppn": harga_beli_ppn,
            "harga_beli_ongkir_opsi1": harga_beli_ongkir_opsi1,
            "harga_beli_ongkir_opsi2": harga_beli_ongkir_opsi2,
            "status_harga_jual": status_harga_jual
        })

    return data


def get_conditions(filters):
    conditions = ""
    if filters.get("nomor_packing_list"):
        conditions += " AND pl.name = %(nomor_packing_list)s"
    if filters.get("supplier"):
        conditions += " AND d.supplier = %(supplier)s"
    if filters.get("expedisi"):
        conditions += " AND pl.expedisi = %(expedisi)s"
    if filters.get("kapal"):
        conditions += " AND pl.kapal = %(kapal)s"
    if filters.get("from_date"):
        conditions += " AND pl.tanggal >= %(from_date)s"
    if filters.get("to_date"):
        conditions += " AND pl.tanggal <= %(to_date)s"
    return conditions
