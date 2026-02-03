# Copyright (c) 2025, Frappe Technologies Pvt. Ltd. and contributors
# For license information, please see license.txt

# import frappe

import frappe
from frappe.utils import flt

@frappe.whitelist()
def get_data_for_stock_entry(packing_receipt):
    pr = frappe.get_doc("Packing Receipt", packing_receipt)
    items = []
    for d in pr.details:
        qty = flt(d.received_qty)
        if qty <= 0:
            continue
        items.append({
            "item_code": d.item_code,
			"item_name": d.item_name,
            "qty": qty,
            "uom": d.uom
        })
    return {"items": items}




from frappe.model.document import Document

class PackingReceipt(Document):
	pass
