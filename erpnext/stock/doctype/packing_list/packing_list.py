import frappe
from frappe.model.document import Document

class PackingList(Document):
	pass

@frappe.whitelist()
def ambil_item_dari_purchase_receipt(supplier):
    data = frappe.db.sql("""
        SELECT 
            pri.parent AS purchase_receipt,
            pri.name AS purchase_receipt_item,
            pri.item_code,
            pri.item_name,
            pri.qty,
            pri.uom,
            pri.amount,
            -- Cek apakah ada pajak di PR ini
            EXISTS(
                SELECT 1 FROM `tabPurchase Taxes and Charges`
                WHERE parent = pri.parent AND tax_amount > 0
            ) AS has_tax
        FROM `tabPurchase Receipt Item` pri
        JOIN `tabPurchase Receipt` pr ON pr.name = pri.parent
        WHERE pr.supplier = %s
        ORDER BY pr.posting_date DESC
    """, supplier, as_dict=1)

    return data

import frappe

@frappe.whitelist()
def get_packing_list_for_receipt(packing_list_name):
    pl = frappe.get_doc("Packing List", packing_list_name)
    details = []
    for d in pl.details:
        # ambil rate dan total (amount) dari child Packing List Details
        details.append({
            "supplier": d.supplier,
            "item_code": d.item_code,
            "item_name": d.item_name,
            "expected_qty": d.isi,
            "uom": d.uom_isi,
            "rate": d.rate,  # asumsi field rate di Packing List Details adalah harga per uni
            "amount": d.total,  # asumsi field total di Packing List Details adalah nilai barang (sudah termasuk pajak jika applicable)
            "purchase_receipt": d.purchase_receipt,
            "purchase_receipt_item": d.purchase_receipt_item,
            "packing_list": pl.name,
            "packing_list_details": d.name,
            "expected_packing_qty": d.qty,  # ini adalah jumlah yang diharapkan untuk packing
            "pack_uom": d.uom
        })
    return {
        "details": details,
        "total_expected_packing": sum([d.qty for d in pl.details if d.qty])
    }


