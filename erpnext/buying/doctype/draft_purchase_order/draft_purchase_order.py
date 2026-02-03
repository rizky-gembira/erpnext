import frappe
from frappe.model.document import Document

@frappe.whitelist()
def get_items_from_pr(purchase_request, supplier):
    """
    Ambil item dari Material Request berdasarkan supplier default.
    Qty dihitung sisa (MR.qty - total qty yg sudah diambil ke DPO).
    """
    items = frappe.db.sql("""
        SELECT
            pri.item_code,
            pri.item_name,
            (pri.qty - IFNULL(SUM(dpoi.qty), 0)) AS qty,
            pri.stock_uom AS uom,
            pri.schedule_date,
            COALESCE(pri.rate, 0) AS rate,
            COALESCE(pri.amount, 0) AS amount,
            i.custom_original_item_name,
            i.min_order_qty AS moq,
            i.purchase_uom AS moq_uom,
            pri.parent AS purchase_request,
            pri.name   AS purchase_request_item
        FROM `tabMaterial Request Item` pri
        LEFT JOIN `tabMaterial Request` pr
            ON pr.name = pri.parent
        LEFT JOIN `tabDraft Purchase Order Item` dpoi
            ON dpoi.purchase_request = pri.parent
           AND dpoi.purchase_request_item = pri.name
        LEFT JOIN `tabItem` i
            ON i.name = pri.item_code
        LEFT JOIN `tabItem Default` id
            ON id.parent = pri.item_code
           AND id.default_supplier = %(supplier)s
        WHERE pr.name = %(purchase_request)s
          AND pr.material_request_type = 'Purchase'
          AND id.default_supplier = %(supplier)s
        GROUP BY pri.name
    """, {"purchase_request": purchase_request, "supplier": supplier}, as_dict=True)

    return [row for row in items if row.qty > 0]


class DraftPurchaseOrder(Document):
    def validate(self):
        self.calculate_totals()
        self.update_mr_status()

    def calculate_totals(self):
        total_qty = 0
        net_total = 0

        # Hitung total dari items
        for d in self.items:
            d.amount = (d.qty or 0) * (d.rate or 0)
            total_qty += d.qty or 0
            net_total += d.amount or 0

        self.total_qty = total_qty
        self.net_total = net_total

        # Hitung pajak dari child table taxes
        total_taxes = 0
        for tax in self.taxes:
            if tax.charge_type == "On Net Total":
                total_taxes += (net_total * (tax.rate or 0) / 100)
            elif tax.charge_type == "Actual":
                total_taxes += tax.tax_amount or 0

        self.grand_total = net_total + total_taxes

        # Biar lebih rapi, ikuti precision ERPNext
        self.round_floats_in(self, ["net_total", "grand_total"])

    def update_mr_status(self):
        """Update field mr_status di DPO sesuai progress Material Request"""
        mr_list = {d.purchase_request for d in self.items if d.purchase_request}

        if not mr_list:
            self.mr_status = "Pending"
            return

        fully_ordered = True
        partially_ordered = False

        for mr in mr_list:
            mr_doc = frappe.get_doc("Material Request", mr)
            for item in mr_doc.items:
                ordered_qty = frappe.db.sql("""
                    SELECT SUM(poi.qty)
                    FROM `tabPurchase Order Item` poi
                    WHERE poi.material_request_item = %s
                      AND poi.docstatus = 1
                """, item.name)[0][0] or 0

                if ordered_qty == 0:
                    fully_ordered = False
                elif ordered_qty < item.qty:
                    fully_ordered = False
                    partially_ordered = True

        if fully_ordered:
            self.mr_status = "Fully Ordered"
        elif partially_ordered:
            self.mr_status = "Partially Ordered"
        else:
            self.mr_status = "Linked"



@frappe.whitelist()
def make_purchase_order(source_name):
    from frappe.model.mapper import get_mapped_doc

    def set_missing_values(source, target):
        target.draft_po_ref = source.name

    po = get_mapped_doc(
        "Draft Purchase Order",
        source_name,
        {
            "Draft Purchase Order": {
                "doctype": "Purchase Order",
                "field_map": {
                    "supplier": "supplier",
                    "transaction_date": "transaction_date",
                    "required_date": "schedule_date"
                }
            },
            "Draft Purchase Order Item": {
                "doctype": "Purchase Order Item",
                "field_map": {
                    "purchase_request": "material_request",
                    "purchase_request_item": "material_request_item"
                }
            }
        },
        target_doc=None,
        postprocess=set_missing_values
    )

    # do NOT insert here — let it open as NEW
    return po


@frappe.whitelist()
def update_moq(items):
    """
    Update min_order_qty dan purchase_uom pada Doctype Item
    berdasarkan nilai moq & moq_uom di child table Draft Purchase Order Item
    """
    import json

    if isinstance(items, str):
        items = json.loads(items)

    for row in items:
        if not row.get("item_code"):
            continue

        # Update Item
        frappe.db.set_value("Item", row["item_code"], {
            "min_order_qty": row.get("moq") or 0,
            "purchase_uom": row.get("moq_uom") or None
        })

    frappe.db.commit()
    return True






# def make_purchase_order(source_name):
#     from frappe.model.mapper import get_mapped_doc

#     def set_missing_values(source, target):
#         target.draft_po_ref = source.name

#     po = get_mapped_doc(
#         "Draft Purchase Order",
#         source_name,
#         {
#             "Draft Purchase Order": {
#                 "doctype": "Purchase Order",
#                 "field_map": {
#                     "supplier": "supplier",
#                     "transaction_date": "transaction_date",
#                     "required_date": "schedule_date"
#                 }
#             },
#             "Draft Purchase Order Item": {
#                 "doctype": "Purchase Order Item",
#                 "field_map": {
#                     "purchase_request": "material_request",
#                     "purchase_request_item": "material_request_item"
#                 }
#             }
#         },
#         target_doc=None,
#         postprocess=set_missing_values
#     )
#     po.insert()
#     return po
