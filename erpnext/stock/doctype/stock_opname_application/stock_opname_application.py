# Copyright (c) 2025, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt

import frappe

from frappe.model.document import Document
from frappe.utils import getdate
from frappe.utils import flt
from frappe import _dict
from erpnext.stock.utils import get_stock_balance, get_stock_value_on
from collections import defaultdict

class StockOpnameApplication(Document):
    def on_submit(self):
        frappe.msgprint("Running on_submit for Stock Opname Application")
        for item in self.items:
            doc = frappe.get_doc({
                "doctype": "Stock Snapshot",
                "posting_date": self.invest,
                "warehouse": self.warehouse,
                "item_code": item.item_code,
                "item_name": item.item_name,
                "qty_fisik": item.fisik_qty,
                "qty_sistem": item.sistem_qty,
                "qty_selisih": item.selisih_qty,
                "is_reconciled": 1
            })
            doc.insert(ignore_permissions=True)
            doc.submit()



from frappe import _

@frappe.whitelist()
def get_bin_and_item_data_api(warehouse):
    bins = frappe.db.get_all("Bin", 
                            filters={"warehouse": warehouse, "actual_qty": (">", 0)}, 
                            fields=["item_code", "actual_qty", "valuation_rate"])
    items = frappe.db.get_all("Item", 
                             filters={"item_code": ("in", [b['item_code'] for b in bins])},
                             fields=["item_code", "last_purchase_rate"])
    return {"bins": bins, "items": items}

@frappe.whitelist()
def get_stock_balance_and_valuation(warehouse, posting_date, item_codes_json):
    import json
    item_codes = json.loads(item_codes_json) if item_codes_json else []

    result = {}

    for item_code in item_codes:
        qty = flt(get_stock_balance(item_code, warehouse, posting_date))
        value = flt(get_stock_value_on(warehouse, posting_date, item_code))
        valuation_rate = value / qty if qty else 0.0

        result[item_code] = {
            "qty": qty,
            "valuation_rate": valuation_rate
        }

    return result

# Tambahan Ikky

@frappe.whitelist()
def get_power_so_controls(warehouse=None):
    filters = {
        "docstatus": 1,
        "disabled": 0  # always include only enabled records
    }
    if warehouse:
        filters["warehouse"] = warehouse

    return frappe.get_all(
        "Power SO Control",
        filters=filters,
        fields=["name", "warehouse", "modified"],
        order_by="modified desc"
    )

@frappe.whitelist()
def get_power_so_details(selected_docs):
    if isinstance(selected_docs, str):
        import json
        selected_docs = json.loads(selected_docs)

    rows = frappe.get_all(
        "Power SO Control Detail",
        filters={"parent": ["in", selected_docs]},
        fields=["item_code", "counted_qty", "user", "rack_code"]
    )

    merged_qty = defaultdict(float)
    merged_notes = defaultdict(list)

    for row in rows:
        qty = row.counted_qty or 0
        merged_qty[row.item_code] += qty

        # 🔥 Trim spasi pada user dan rack_code
        user = (row.user or "").strip()
        rack_code = (row.rack_code or "").strip()

        note = f"[{user}, {rack_code}, {qty}]"
        merged_notes[row.item_code].append(note)

    result = []
    for item_code, qty in merged_qty.items():
        result.append({
            "item_code": item_code,
            "counted_qty": qty,
            "keterangan": ", ".join(merged_notes[item_code])
        })

    return result

# Tutup Ikky

# @frappe.whitelist()
# def get_recent_transactions_bulk(item_codes, warehouse, invest_date):
#     import json
#     from frappe.utils import getdate

#     item_codes = json.loads(item_codes)  # karena kirim list string via js

#     invest_date = getdate(invest_date)

#     # query untuk Sales Invoice Item + Sales Invoice (posting_date di parent)
#     sales = frappe.db.sql("""
#         SELECT 'Sales Invoice' as reference_doctype, si.name as reference_name, si.posting_date, sii.warehouse, sii.qty, 'Penjualan' as type, sii.item_code, sii.item_name
#         FROM `tabSales Invoice Item` sii
#         JOIN `tabSales Invoice` si ON si.name = sii.parent
#         WHERE sii.item_code IN %(items)s
#           AND sii.warehouse = %(warehouse)s
#           AND si.posting_date >= %(date)s
#           AND si.docstatus = 1
#     """, {
#         "items": tuple(item_codes),
#         "warehouse": warehouse,
#         "date": invest_date
#     }, as_dict=True)

#     # query Material Request Item + Material Request (transaction_date di parent)
#     requests = frappe.db.sql("""
#         SELECT 'Material Request' as reference_doctype, mr.name as reference_name, mr.transaction_date as posting_date, mri.warehouse, mri.qty, 'Transfer' as type, mri.item_code, mri.item_name
#         FROM `tabMaterial Request Item` mri
#         JOIN `tabMaterial Request` mr ON mr.name = mri.parent
#         WHERE mri.item_code IN %(items)s
#           AND mri.warehouse = %(warehouse)s
#           AND mr.transaction_date >= %(date)s
#           AND mr.docstatus = 1
#           AND mr.status != 'Stopped'
#     """, {
#         "items": tuple(item_codes),
#         "warehouse": warehouse,
#         "date": invest_date
#     }, as_dict=True)

#     # query Stock Entry Detail + Stock Entry (posting_date di parent)
#     stock_moves_in = frappe.db.sql("""
#         SELECT 'Stock Entry' as reference_doctype, se.name as reference_name, se.posting_date, sed.t_warehouse as warehouse, sed.qty, 'Transfer' as type, sed.item_code, sed.item_name
#         FROM `tabStock Entry Detail` sed
#         JOIN `tabStock Entry` se ON se.name = sed.parent
#         WHERE sed.item_code IN %(items)s
#           AND sed.t_warehouse = %(warehouse)s
#           AND se.posting_date >= %(date)s
#           AND se.purpose = 'Material Transfer'
#     """, {
#         "items": tuple(item_codes),
#         "warehouse": warehouse,
#         "date": invest_date
#     }, as_dict=True)

#     stock_moves_out = frappe.db.sql("""
#         SELECT 'Stock Entry' as reference_doctype, se.name as reference_name, se.posting_date, sed.s_warehouse as warehouse, -sed.qty as qty, 'Transfer' as type, sed.item_code, sed.item_name
#         FROM `tabStock Entry Detail` sed
#         JOIN `tabStock Entry` se ON se.name = sed.parent
#         WHERE sed.item_code IN %(items)s
#           AND sed.s_warehouse = %(warehouse)s
#           AND se.posting_date >= %(date)s
#           AND se.purpose = 'Material Transfer'
#     """, {
#         "items": tuple(item_codes),
#         "warehouse": warehouse,
#         "date": invest_date
#     }, as_dict=True)

#     # Gabungkan semua hasil
#     all_results = sales + requests + stock_moves_in + stock_moves_out

#     # Bisa tambahkan sort by posting_date jika ingin
#     all_results.sort(key=lambda x: x.posting_date)

#     return all_results

@frappe.whitelist()
def get_recent_transactions_bulk(item_codes, warehouse, invest_date):
    import json
    from frappe.utils import getdate

    item_codes = json.loads(item_codes)
    invest_date = getdate(invest_date)

    # Sales Invoice
    sales = frappe.db.sql("""
        SELECT 'Sales Invoice' as reference_doctype, si.name as reference_name,
               si.posting_date, sii.warehouse, sii.qty,
               'Penjualan' as type, sii.item_code, sii.item_name
        FROM `tabSales Invoice Item` sii
        JOIN `tabSales Invoice` si ON si.name = sii.parent
        WHERE sii.item_code IN %(items)s
          AND sii.warehouse = %(warehouse)s
          AND si.posting_date >= %(date)s
          AND si.docstatus = 1
    """, {
        "items": tuple(item_codes),
        "warehouse": warehouse,
        "date": invest_date
    }, as_dict=True)

    # Purchase Receipt
    receipts = frappe.db.sql("""
        SELECT 'Purchase Receipt' as reference_doctype, pr.name as reference_name,
               pr.posting_date, pri.warehouse, pri.qty,
               'Penerimaan' as type, pri.item_code, pri.item_name
        FROM `tabPurchase Receipt Item` pri
        JOIN `tabPurchase Receipt` pr ON pr.name = pri.parent
        WHERE pri.item_code IN %(items)s
          AND pri.warehouse = %(warehouse)s
          AND pr.posting_date >= %(date)s
          AND pr.docstatus = 1
    """, {
        "items": tuple(item_codes),
        "warehouse": warehouse,
        "date": invest_date
    }, as_dict=True)

    # Stock Entry - Transfer In
    stock_moves_in = frappe.db.sql("""
        SELECT 'Stock Entry' as reference_doctype, se.name as reference_name,
               se.posting_date, sed.t_warehouse as warehouse, sed.qty,
               'Transfer Masuk' as type, sed.item_code, sed.item_name
        FROM `tabStock Entry Detail` sed
        JOIN `tabStock Entry` se ON se.name = sed.parent
        WHERE sed.item_code IN %(items)s
          AND sed.t_warehouse = %(warehouse)s
          AND se.posting_date >= %(date)s
          AND se.docstatus = 1
          AND se.purpose = 'Material Transfer'
    """, {
        "items": tuple(item_codes),
        "warehouse": warehouse,
        "date": invest_date
    }, as_dict=True)

    # Stock Entry - Transfer Out
    stock_moves_out = frappe.db.sql("""
        SELECT 'Stock Entry' as reference_doctype, se.name as reference_name,
               se.posting_date, sed.s_warehouse as warehouse, -sed.qty as qty,
               'Transfer Keluar' as type, sed.item_code, sed.item_name
        FROM `tabStock Entry Detail` sed
        JOIN `tabStock Entry` se ON se.name = sed.parent
        WHERE sed.item_code IN %(items)s
          AND sed.s_warehouse = %(warehouse)s
          AND se.posting_date >= %(date)s
          AND se.docstatus = 1
          AND se.purpose = 'Material Transfer'
    """, {
        "items": tuple(item_codes),
        "warehouse": warehouse,
        "date": invest_date
    }, as_dict=True)

    # Gabungkan & urutkan
    all_results = sales + receipts + stock_moves_in + stock_moves_out
    all_results.sort(key=lambda x: x.posting_date)

    return all_results


@frappe.whitelist()
def get_selisih_tracking(docname, tracking_mode="root_only"):
    from frappe.utils import getdate, flt
    doc = frappe.get_doc("Stock Opname Application", docname)
    from_date = getdate(doc.from_date)
    to_date = getdate(doc.to_date)
    warehouse = doc.warehouse

    # Cari tanggal snapshot terakhir sebelum from_date
    snapshot_date_data = frappe.db.sql("""
        SELECT posting_date FROM `tabStock Snapshot`
        WHERE warehouse = %s AND posting_date <= %s
        ORDER BY posting_date DESC LIMIT 1
    """, (warehouse, from_date), as_dict=True)
    tracking_from_date = snapshot_date_data[0].posting_date if snapshot_date_data else from_date

    # Tukar jika range tidak valid
    if tracking_from_date > to_date:
        tracking_from_date, to_date = to_date, tracking_from_date

    # Kosongkan data sebelumnya
    doc.set("selisih_tracking", [])

    # Ambil hanya item yang perlu investigasi
    item_map = {
        row.item_code: row.fisik_qty
        for row in doc.items
        if row.item_code and row.perlu_investigasi == 1
    }

    for item_code, opname_qty in item_map.items():
        # Ambil semua transaksi SLE dalam rentang waktu
        sle = frappe.db.sql("""
            SELECT posting_date, actual_qty, qty_after_transaction, voucher_type, voucher_no
            FROM `tabStock Ledger Entry`
            WHERE item_code = %s AND warehouse = %s AND posting_date BETWEEN %s AND %s AND docstatus = 1
              AND voucher_type IN ('Stock Entry', 'Purchase Receipt', 'Sales Invoice')
              AND voucher_no IN (
                  SELECT name FROM `tabStock Entry` WHERE docstatus = 1
                  UNION
                  SELECT name FROM `tabPurchase Receipt` WHERE docstatus = 1
                  UNION
                  SELECT name FROM `tabSales Invoice` WHERE docstatus = 1
              )
            ORDER BY posting_date ASC
        """, (item_code, warehouse, tracking_from_date, to_date), as_dict=True)

        if not sle:
            frappe.msgprint(f"Tidak ditemukan SLE untuk item {item_code}")
            continue

        # Ambil data snapshot terakhir
        stock_akhir_data = frappe.db.sql("""
            SELECT qty_fisik FROM `tabStock Snapshot`
            WHERE item_code = %s AND warehouse = %s AND posting_date <= %s
            ORDER BY posting_date DESC LIMIT 1
        """, (item_code, warehouse, tracking_from_date), as_dict=True)
        stock_akhir = flt(stock_akhir_data[0].qty_fisik) if stock_akhir_data else 0
        item_name = frappe.db.get_value("Item", item_code, "item_name")

        expected_qty = stock_akhir
        root_found = False

        for entry in sle:
            expected_qty_sebelumnya = expected_qty
            expected_qty += flt(entry.actual_qty)

            mismatch = expected_qty != opname_qty
            is_root_cause = 0
            note = ""

            if mismatch:
                # Deteksi root cause berdasarkan snapshot
                if not root_found and expected_qty_sebelumnya == stock_akhir:
                    is_root_cause = 1
                    note = "Perubahan pertama (Root Cause)"
                    root_found = True
                elif tracking_mode == "full":
                    note = "Selisih berlanjut"

                if is_root_cause or tracking_mode == "full":
                    total_in = flt(entry.actual_qty) if flt(entry.actual_qty) > 0 else 0
                    total_out = abs(flt(entry.actual_qty)) if flt(entry.actual_qty) < 0 else 0

                    doc.append("selisih_tracking", {
                        "posting_date": entry.posting_date,
                        "item_code": item_code,
                        "item_name": item_name,
                        "voucher_type": entry.voucher_type,
                        "voucher_no": entry.voucher_no,
                        "stock_akhir": stock_akhir,
                        "actual_qty": expected_qty,
                        "total_in": total_in,
                        "total_out": total_out,
                        "custom_opname_qty": opname_qty,
                        "custom_delta_qty": expected_qty - opname_qty,
                        "note": note,
                        "is_root_cause": is_root_cause
                    })

    doc.save(ignore_permissions=True)
    frappe.msgprint("Tracking selesai. Cek hasil di tabel.")
    return [row.as_dict() for row in doc.selisih_tracking]

# @frappe.whitelist()
# def get_selisih_tracking(docname, tracking_mode="root_only"):
#     from frappe.utils import getdate, flt
#     doc = frappe.get_doc("Stock Opname Application", docname)
#     from_date = getdate(doc.from_date)
#     to_date = getdate(doc.to_date)
#     warehouse = doc.warehouse

#     snapshot_date_data = frappe.db.sql("""
#         SELECT posting_date FROM `tabStock Snapshot`
#         WHERE warehouse = %s AND posting_date <= %s
#         ORDER BY posting_date DESC LIMIT 1
#     """, (warehouse, from_date), as_dict=True)
#     tracking_from_date = snapshot_date_data[0].posting_date if snapshot_date_data else from_date

#     if tracking_from_date > to_date:
#         tracking_from_date, to_date = to_date, tracking_from_date

#     doc.set("selisih_tracking", [])

#     # Filter hanya item yang perlu investigasi
#     item_map = {
#         d.item_code: d.fisik_qty
#         for d in doc.items
#         if d.item_code and d.perlu_investigasi == 1
#     }

#     for item_code, opname_qty in item_map.items():
#         sle = frappe.db.sql("""
#             SELECT posting_date, actual_qty, qty_after_transaction, voucher_type, voucher_no
#             FROM `tabStock Ledger Entry`
#             WHERE item_code = %s AND warehouse = %s AND posting_date BETWEEN %s AND %s AND docstatus = 1
#               AND voucher_type IN ('Stock Entry', 'Purchase Receipt', 'Sales Invoice')
#               AND voucher_no IN (
#                   SELECT name FROM `tabStock Entry` WHERE docstatus = 1
#                   UNION
#                   SELECT name FROM `tabPurchase Receipt` WHERE docstatus = 1
#                   UNION
#                   SELECT name FROM `tabSales Invoice` WHERE docstatus = 1
#               )
#             ORDER BY posting_date ASC
#         """, (item_code, warehouse, tracking_from_date, to_date), as_dict=True)

#         if not sle:
#             frappe.msgprint(f"Tidak ditemukan SLE untuk item {item_code}")
#             continue

#         stock_akhir_data = frappe.db.sql("""
#             SELECT qty_fisik FROM `tabStock Snapshot`
#             WHERE item_code = %s AND warehouse = %s AND posting_date <= %s
#             ORDER BY posting_date DESC LIMIT 1
#         """, (item_code, warehouse, tracking_from_date), as_dict=True)
#         stock_akhir = flt(stock_akhir_data[0].qty_fisik) if stock_akhir_data else 0
#         item_name = frappe.db.get_value("Item", item_code, "item_name")

#         expected_qty = stock_akhir
#         root_found = False

#         for entry in sle:
#             expected_qty += flt(entry.actual_qty)
#             mismatch = flt(entry.qty_after_transaction) != flt(opname_qty)

#             if mismatch:
#                 is_root_cause = 0
#                 note = ""

#                 if not root_found:
#                     is_root_cause = 1
#                     note = "Perubahan pertama (Root Cause)"
#                     root_found = True
#                 elif tracking_mode == "full":
#                     note = "Selisih berlanjut"

#                 if is_root_cause or tracking_mode == "full":
#                     total_in = flt(entry.actual_qty) if flt(entry.actual_qty) > 0 else 0
#                     total_out = abs(flt(entry.actual_qty)) if flt(entry.actual_qty) < 0 else 0

#                     doc.append("selisih_tracking", {
#                         "posting_date": entry.posting_date,
#                         "item_code": item_code,
#                         "item_name": item_name,
#                         "voucher_type": entry.voucher_type,
#                         "voucher_no": entry.voucher_no,
#                         "stock_akhir": stock_akhir,
#                         "actual_qty": entry.qty_after_transaction,
#                         "total_in": total_in,
#                         "total_out": total_out,
#                         "custom_opname_qty": opname_qty,
#                         "custom_delta_qty": flt(entry.qty_after_transaction) - flt(opname_qty),
#                         "note": note,
#                         "is_root_cause": is_root_cause
#                     })

#     doc.save(ignore_permissions=True)
#     frappe.msgprint("Tracking selesai. Cek hasil di tabel.")
#     return [row.as_dict() for row in doc.selisih_tracking]




#====================================WIP Tracking====================================
# @frappe.whitelist()
# def get_selisih_tracking(docname, tracking_mode="root_only"):
#     from frappe.utils import getdate, flt
#     doc = frappe.get_doc("Stock Opname Application", docname)
#     from_date = getdate(doc.from_date)
#     to_date = getdate(doc.to_date)
#     warehouse = doc.warehouse

#     # Ambil tanggal snapshot terakhir sebelum from_date
#     snapshot_date_data = frappe.db.sql("""
#         SELECT posting_date FROM `tabStock Snapshot`
#         WHERE warehouse = %s AND posting_date <= %s
#         ORDER BY posting_date DESC LIMIT 1
#     """, (warehouse, from_date), as_dict=True)
#     tracking_from_date = snapshot_date_data[0].posting_date if snapshot_date_data else from_date

#     # Jaga-jaga jika urutan tanggal tidak logis
#     if tracking_from_date > to_date:
#         tracking_from_date, to_date = to_date, tracking_from_date

#     # Bersihkan child table
#     doc.set("selisih_tracking", [])

#     # Filter item yang ada selisih
#     item_codes = list({
#         d.item_code for d in doc.items
#         if d.item_code and flt(d.fisik_qty) != flt(d.sistem_qty)
#     })

#     for item_code in item_codes:
#         # Ambil SLE valid
#         sle = frappe.db.sql("""
#             SELECT posting_date, actual_qty, qty_after_transaction, voucher_type, voucher_no
#             FROM `tabStock Ledger Entry`
#             WHERE item_code = %s AND warehouse = %s AND posting_date BETWEEN %s AND %s AND docstatus = 1
#               AND voucher_type IN ('Stock Entry', 'Purchase Receipt', 'Sales Invoice')
#               AND voucher_no IN (
#                   SELECT name FROM `tabStock Entry` WHERE docstatus = 1
#                   UNION
#                   SELECT name FROM `tabPurchase Receipt` WHERE docstatus = 1
#                   UNION
#                   SELECT name FROM `tabSales Invoice` WHERE docstatus = 1
#               )
#             ORDER BY posting_date ASC
#         """, (item_code, warehouse, tracking_from_date, to_date), as_dict=True)

#         if not sle:
#             frappe.msgprint(f"Tidak ditemukan SLE untuk item {item_code}")
#             continue

#         # Ambil stock snapshot awal
#         stock_akhir_data = frappe.db.sql("""
#             SELECT qty_fisik FROM `tabStock Snapshot`
#             WHERE item_code = %s AND warehouse = %s AND posting_date <= %s
#             ORDER BY posting_date DESC LIMIT 1
#         """, (item_code, warehouse, tracking_from_date), as_dict=True)
#         stock_akhir = flt(stock_akhir_data[0].qty_fisik) if stock_akhir_data else 0
#         item_name = frappe.db.get_value("Item", item_code, "item_name")

#         expected_qty = stock_akhir
#         root_found = False

#         for entry in sle:
#             mismatch = flt(expected_qty) != flt(entry.qty_after_transaction)

#             if mismatch:
#                 is_root_cause = 0
#                 note = ""

#                 if not root_found:
#                     is_root_cause = 1
#                     note = "Perubahan pertama (Root Cause)"
#                     root_found = True
#                 elif tracking_mode == "full":
#                     note = "Selisih berlanjut"

#                 if is_root_cause or tracking_mode == "full":
#                     if tracking_mode == "full":
#                         # Gunakan per transaksi
#                         total_in = flt(entry.actual_qty) if flt(entry.actual_qty) > 0 else 0
#                         total_out = abs(flt(entry.actual_qty)) if flt(entry.actual_qty) < 0 else 0
#                     else:
#                         # Hitung total dari seluruh SLE
#                         total_in = sum(flt(e.actual_qty) for e in sle if flt(e.actual_qty) > 0)
#                         total_out = sum(abs(flt(e.actual_qty)) for e in sle if flt(e.actual_qty) < 0)

#                     doc.append("selisih_tracking", {
#                         "posting_date": entry.posting_date,
#                         "item_code": item_code,
#                         "item_name": item_name,
#                         "voucher_type": entry.voucher_type,
#                         "voucher_no": entry.voucher_no,
#                         "stock_akhir": stock_akhir,
#                         "actual_qty": entry.qty_after_transaction,
#                         "total_in": total_in,
#                         "total_out": total_out,
#                         "note": note,
#                         "is_root_cause": is_root_cause
#                     })

#             # Baru update expected_qty setelah dibandingkan
#             expected_qty += flt(entry.actual_qty)

#     doc.save(ignore_permissions=True)
#     frappe.msgprint("Tracking selesai. Cek hasil di tabel.")
#     return [row.as_dict() for row in doc.selisih_tracking]


#====================================WIP Tracking====================================

# @frappe.whitelist()
# def get_selisih_tracking(docname, tracking_mode="root_only"):
#     from frappe.utils import getdate, flt
#     doc = frappe.get_doc("Stock Opname Application", docname)
#     from_date = getdate(doc.from_date)
#     to_date = getdate(doc.to_date)
#     warehouse = doc.warehouse

#     # Ambil tanggal snapshot terakhir sebelum from_date
#     snapshot_date_data = frappe.db.sql("""
#         SELECT posting_date FROM `tabStock Snapshot`
#         WHERE warehouse = %s AND posting_date <= %s
#         ORDER BY posting_date DESC LIMIT 1
#     """, (warehouse, from_date), as_dict=True)
#     tracking_from_date = snapshot_date_data[0].posting_date if snapshot_date_data else from_date

#     # Jaga-jaga jika urutan tanggal tidak logis
#     if tracking_from_date > to_date:
#         tracking_from_date, to_date = to_date, tracking_from_date

#     # Bersihkan child table
#     doc.set("selisih_tracking", [])

#     # Filter item yang ada selisih
#     item_codes = list({
#         d.item_code for d in doc.items
#         if d.item_code and flt(d.fisik_qty) != flt(d.sistem_qty)
#     })

#     for item_code in item_codes:
#         # Ambil SLE valid
#         sle = frappe.db.sql("""
#             SELECT posting_date, actual_qty, qty_after_transaction, voucher_type, voucher_no
#             FROM `tabStock Ledger Entry`
#             WHERE item_code = %s AND warehouse = %s AND posting_date BETWEEN %s AND %s AND docstatus = 1
#               AND voucher_type IN ('Stock Entry', 'Purchase Receipt', 'Sales Invoice')
#               AND voucher_no IN (
#                   SELECT name FROM `tabStock Entry` WHERE docstatus = 1
#                   UNION
#                   SELECT name FROM `tabPurchase Receipt` WHERE docstatus = 1
#                   UNION
#                   SELECT name FROM `tabSales Invoice` WHERE docstatus = 1
#               )
#             ORDER BY posting_date ASC
#         """, (item_code, warehouse, tracking_from_date, to_date), as_dict=True)

#         if not sle:
#             frappe.msgprint(f"Tidak ditemukan SLE untuk item {item_code}")
#             continue

#         # Ambil stock snapshot awal
#         stock_akhir_data = frappe.db.sql("""
#             SELECT qty_fisik FROM `tabStock Snapshot`
#             WHERE item_code = %s AND warehouse = %s AND posting_date <= %s
#             ORDER BY posting_date DESC LIMIT 1
#         """, (item_code, warehouse, tracking_from_date), as_dict=True)
#         stock_akhir = flt(stock_akhir_data[0].qty_fisik) if stock_akhir_data else 0
#         item_name = frappe.db.get_value("Item", item_code, "item_name")

#         expected_qty = stock_akhir
#         root_found = False

#         for entry in sle:
#             expected_qty += flt(entry.actual_qty)
#             mismatch = flt(expected_qty) != flt(entry.qty_after_transaction)

#             if mismatch:
#                 is_root_cause = 0
#                 note = ""

#                 if not root_found:
#                     is_root_cause = 1
#                     note = "Perubahan pertama (Root Cause)"
#                     root_found = True
#                 elif tracking_mode == "full":
#                     note = "Selisih berlanjut"

#                 if is_root_cause or tracking_mode == "full":
#                     if tracking_mode == "full":
#                         # Gunakan per transaksi
#                         total_in = flt(entry.actual_qty) if flt(entry.actual_qty) > 0 else 0
#                         total_out = abs(flt(entry.actual_qty)) if flt(entry.actual_qty) < 0 else 0
#                     else:
#                         # Hitung total dari seluruh SLE
#                         total_in = sum(flt(e.actual_qty) for e in sle if flt(e.actual_qty) > 0)
#                         total_out = sum(abs(flt(e.actual_qty)) for e in sle if flt(e.actual_qty) < 0)

#                     doc.append("selisih_tracking", {
#                         "posting_date": entry.posting_date,
#                         "item_code": item_code,
#                         "item_name": item_name,
#                         "voucher_type": entry.voucher_type,
#                         "voucher_no": entry.voucher_no,
#                         "stock_akhir": stock_akhir,
#                         "actual_qty": entry.qty_after_transaction,
#                         "total_in": total_in,
#                         "total_out": total_out,
#                         "note": note,
#                         "is_root_cause": is_root_cause
#                     })

#     doc.save(ignore_permissions=True)
#     frappe.msgprint("Tracking selesai. Cek hasil di tabel.")
#     return [row.as_dict() for row in doc.selisih_tracking]

