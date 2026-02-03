
# import frappe
# from frappe.utils import getdate

# def execute(filters=None):
#     if not filters:
#         filters = {}

#     columns = get_columns(filters)
#     data = get_data(filters)

#     return columns, data


# def get_columns(filters=None):
#     if filters and filters.get("po_vs_pr_only"):
#         return [
#             {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 120},
#             {"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 200},
#             {"label": "Supplier", "fieldname": "supplier", "fieldtype": "Link", "options": "Supplier", "width": 150},
#             {"label": "PIC", "fieldname": "created_by", "fieldtype": "Data", "width": 150},

#             {"label": "PO Date", "fieldname": "po_date", "fieldtype": "Date", "width": 100},
#             {"label": "Required Date", "fieldname": "po_scheduled_date", "fieldtype": "Date", "width": 100},
#             {"label": "Ordered Qty", "fieldname": "ordered_qty", "fieldtype": "Float", "width": 100},
#             {"label": "Ordered Value", "fieldname": "ordered_value", "fieldtype": "Currency", "width": 120},

#             {"label": "PR Date", "fieldname": "pr_date", "fieldtype": "Date", "width": 100},
#             {"label": "Received Qty", "fieldname": "received_qty", "fieldtype": "Float", "width": 100},
#             {"label": "Rejected Qty", "fieldname": "rejected_qty", "fieldtype": "Float", "width": 100},
#             {"label": "Received Value", "fieldname": "received_value", "fieldtype": "Currency", "width": 120},
#             {"label": "Received %", "fieldname": "received_pct", "fieldtype": "Percent", "width": 80},
#             {"label": "Lead PO → PR (days)", "fieldname": "lead_po_pr", "fieldtype": "Int", "width": 110},

#             {"label": "PO Doc", "fieldname": "purchase_order", "fieldtype": "Link", "options": "Purchase Order", "width": 140},
#             {"label": "PR Doc", "fieldname": "purchase_receipt", "fieldtype": "Link", "options": "Purchase Receipt", "width": 140},
#         ]

#     elif filters and filters.get("show_leadtime_view"):
#         # Compact Leadtime View
#         return [
#             {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 120},
#             {"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 200},
#             {"label": "Supplier", "fieldname": "supplier", "fieldtype": "Link", "options": "Supplier", "width": 150},
#             {"label": "Material Request", "fieldname": "material_request", "fieldtype": "Link", "options": "Material Request", "width": 140},

#             # MR Demand
#             {"label": "Demand Qty", "fieldname": "demand_qty", "fieldtype": "Float", "width": 90},
#             {"label": "Demand Value", "fieldname": "demand_value", "fieldtype": "Currency", "width": 110},

#             # DPO
#             {"label": "DPO Qty", "fieldname": "draft_qty", "fieldtype": "Float", "width": 90},
#             {"label": "DPO Value", "fieldname": "draft_value", "fieldtype": "Currency", "width": 110},

#             # PO
#             {"label": "Ordered Qty", "fieldname": "ordered_qty", "fieldtype": "Float", "width": 90},
#             {"label": "Ordered Value", "fieldname": "ordered_value", "fieldtype": "Currency", "width": 110},
#             {"label": "Ordered %", "fieldname": "ordered_pct", "fieldtype": "Percent", "width": 80},

#             # PR
#             {"label": "Received Qty", "fieldname": "received_qty", "fieldtype": "Float", "width": 90},
#             {"label": "Received Value", "fieldname": "received_value", "fieldtype": "Currency", "width": 110},
#             {"label": "Received %", "fieldname": "received_pct", "fieldtype": "Percent", "width": 80},

#             # Leadtimes
#             {"label": "MR → DPO (days)", "fieldname": "lead_mr_dpo", "fieldtype": "Int", "width": 110},
#             {"label": "DPO → PO (days)", "fieldname": "lead_dpo_po", "fieldtype": "Int", "width": 110},
#             {"label": "PO → PR (days)", "fieldname": "lead_po_pr", "fieldtype": "Int", "width": 110},
#         ]
#     else:
#         # Default Full View
#         return [
#             {"label": "MR Date", "fieldname": "mr_date", "fieldtype": "Date", "width": 90},
#             {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 120},
#             {"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 200},
#             {"label": "Opening Stock", "fieldname": "closed_qty", "fieldtype": "Float", "width": 90},

#             {"label": "Demand Qty (MR)", "fieldname": "demand_qty", "fieldtype": "Float", "width": 100},
#             {"label": "Demand Value (MR)", "fieldname": "demand_value", "fieldtype": "Currency", "width": 130},

#             {"label": "DPO Date", "fieldname": "dpo_date", "fieldtype": "Datetime", "width": 140},
#             {"label": "DPO Qty", "fieldname": "draft_qty", "fieldtype": "Float", "width": 100},
#             {"label": "DPO Value", "fieldname": "draft_value", "fieldtype": "Currency", "width": 130},

#             {"label": "PO Date", "fieldname": "po_date", "fieldtype": "Datetime", "width": 140},
#             {"label": "Ordered Qty", "fieldname": "ordered_qty", "fieldtype": "Float", "width": 100},
#             {"label": "Ordered Value", "fieldname": "ordered_value", "fieldtype": "Currency", "width": 130},
#             {"label": "Ordered %", "fieldname": "ordered_pct", "fieldtype": "Percent", "width": 90},

#             {"label": "PR Date", "fieldname": "pr_date", "fieldtype": "Datetime", "width": 140},
#             {"label": "Received Qty", "fieldname": "received_qty", "fieldtype": "Float", "width": 100},
#             {"label": "Rejected Qty", "fieldname": "rejected_qty", "fieldtype": "Float", "width": 100},
#             {"label": "Received Value", "fieldname": "received_value", "fieldtype": "Currency", "width": 130},
#             {"label": "Received %", "fieldname": "received_pct", "fieldtype": "Percent", "width": 90},

#             {"label": "MR → DPO (days)", "fieldname": "lead_mr_dpo", "fieldtype": "Int", "width": 110},
#             {"label": "DPO → PO (days)", "fieldname": "lead_dpo_po", "fieldtype": "Int", "width": 110},
#             {"label": "PO → PR (days)", "fieldname": "lead_po_pr", "fieldtype": "Int", "width": 110},

#             {"label": "Supplier", "fieldname": "supplier", "fieldtype": "Link", "options": "Supplier", "width": 150},
#             {"label": "MR Doc", "fieldname": "material_request", "fieldtype": "Link", "options": "Material Request", "width": 140},
#             {"label": "DPO Doc", "fieldname": "draft_po_example", "fieldtype": "Link", "options": "Draft Purchase Order", "width": 140},
#             {"label": "PO Doc", "fieldname": "purchase_order", "fieldtype": "Link", "options": "Purchase Order", "width": 140},
#             {"label": "PR Doc", "fieldname": "purchase_receipt", "fieldtype": "Link", "options": "Purchase Receipt", "width": 140},
#         ]
    
# def get_data(filters):

#     if filters.get("intelligence_mode") and filters["intelligence_mode"] != "Off":
#         data = apply_intelligence_mode(data, filters)

#     # Jika filter aktif → fokus hanya PO dan PR
#     if filters.get("po_vs_pr_only"):
#         return get_po_pr_only_data(filters)
#     # build WHERE
#     where = ["mr.material_request_type = 'Purchase'"]
#     values = {}

#     if filters.get("from_date") and filters.get("to_date"):
#         where.append("mr.transaction_date BETWEEN %(from_date)s AND %(to_date)s")
#         values["from_date"] = filters["from_date"]
#         values["to_date"] = filters["to_date"]

#     if filters.get("supplier"):
#         where.append("po.supplier = %(supplier)s")
#         values["supplier"] = filters["supplier"]

#     if filters.get("item_code"):
#         where.append("mri.item_code = %(item_code)s")
#         values["item_code"] = filters["item_code"]

#     where_clause = " AND ".join(where)
#     if where_clause:
#         where_clause = "WHERE " + where_clause

#     # aggregated query per Material Request Item
#     # note: use COALESCE/SUM and MIN(creation) to get sums + first date example
#     query = f"""
#         SELECT
#             mr.transaction_date AS mr_date,
#             mri.item_code,
#             mri.item_name,
#             mri.actual_qty AS closed_qty,

#             -- MR demand
#             mri.qty AS demand_qty,
#             COALESCE(mri.amount, (mri.qty * COALESCE(mri.rate, 0))) AS demand_value,

#             -- DPO (sum qty, sum amount, earliest DPO creation & example DPO name)
#             COALESCE(SUM(dpoi.qty), 0) AS draft_qty,
#             COALESCE(SUM(COALESCE(dpoi.amount, dpoi.qty * COALESCE(dpoi.rate, 0))), 0) AS draft_value,
#             MIN(dpo.creation) AS dpo_date,
#             MIN(dpo.name) AS draft_po_example,

#             -- PO (sum qty, sum amount, earliest PO creation & example PO)
#             COALESCE(SUM(poi.qty), 0) AS ordered_qty,
#             COALESCE(SUM(COALESCE(poi.amount, poi.qty * COALESCE(poi.rate, 0))), 0) AS ordered_value,
#             MIN(po.transaction_date) AS po_date,
#             MIN(po.name) AS purchase_order,

#             -- PR (sum received/rejected, earliest PR creation & example PR, value from pri.rate fallback poi.rate)
#             COALESCE(SUM(pri.received_qty), 0) AS received_qty,
#             COALESCE(SUM(pri.rejected_qty), 0) AS rejected_qty,
#             COALESCE(SUM(pri.received_qty * COALESCE(pri.rate, poi.rate, 0)), 0) AS received_value,
#             MIN(pr.posting_date) AS pr_date,
#             MIN(pr.name) AS purchase_receipt,

#             mr.name AS material_request,
#             MIN(po.supplier) AS supplier

#         FROM `tabMaterial Request` mr
#         LEFT JOIN `tabMaterial Request Item` mri ON mri.parent = mr.name

#         LEFT JOIN `tabDraft Purchase Order Item` dpoi
#             ON dpoi.purchase_request_item = mri.name
#         LEFT JOIN `tabDraft Purchase Order` dpo
#             ON dpo.name = dpoi.parent and dpo.docstatus = 1

#         LEFT JOIN `tabPurchase Order Item` poi
#             ON poi.material_request_item = mri.name
#         LEFT JOIN `tabPurchase Order` po
#             ON po.name = poi.parent and po.docstatus = 1

#         LEFT JOIN `tabPurchase Receipt Item` pri
#             ON pri.purchase_order_item = poi.name
#         LEFT JOIN `tabPurchase Receipt` pr
#             ON pr.name = pri.parent and pr.docstatus = 1

#         {where_clause}
# 		aND mri.docstatus = 1
#         GROUP BY mri.name, mr.name, mri.item_code, mri.item_name, mri.actual_qty, mri.qty, mri.amount
#     """

#     rows = frappe.db.sql(query, values, as_dict=True)

#     # post-process: compute percentages & lead times
#     data = []
#     for r in rows:
#         demand = float(r.get("demand_qty") or 0)
#         draft = float(r.get("draft_qty") or 0)
#         ordered = float(r.get("ordered_qty") or 0)
#         received = float(r.get("received_qty") or 0)

#         # percentages (guard divide-by-zero)
#         ordered_pct = round((ordered / demand * 100) if demand else 0, 2)
#         received_pct = round((received / ordered * 100) if ordered else 0, 2)

#         # lead times (days) using earliest dates captured above
#         lead_mr_dpo = safe_date_diff(r.get("dpo_date"), r.get("mr_date"))
#         lead_dpo_po = safe_date_diff(r.get("po_date"), r.get("dpo_date"))
#         lead_po_pr = safe_date_diff(r.get("pr_date"), r.get("po_date"))

#         # fill fields
#         r["ordered_pct"] = ordered_pct
#         r["received_pct"] = received_pct
#         r["lead_mr_dpo"] = lead_mr_dpo
#         r["lead_dpo_po"] = lead_dpo_po
#         r["lead_po_pr"] = lead_po_pr

#         # ensure numeric values for amounts
#         r["demand_value"] = float(r.get("demand_value") or 0)
#         r["draft_value"] = float(r.get("draft_value") or 0)
#         r["ordered_value"] = float(r.get("ordered_value") or 0)
#         r["received_value"] = float(r.get("received_value") or 0)

#         # mismatch flag (helpful for debugging / client-side)
#         mismatch = None
#         if demand != draft:
#             mismatch = "Demand vs DPO"
#         elif draft != ordered:
#             mismatch = "DPO vs PO"
#         elif ordered != received:
#             mismatch = "PO vs PR"
#         r["mismatch_flag"] = mismatch

#         data.append(r)

#     # server-side mismatch filter (if the user selected it)
#     mismatch_filter = filters.get("mismatch_filter")
#     if mismatch_filter:
#         if mismatch_filter == "Demand vs DPO":
#             data = [d for d in data if (d.get("demand_qty") or 0) != (d.get("draft_qty") or 0)]
#         elif mismatch_filter == "DPO vs PO":
#             data = [d for d in data if (d.get("draft_qty") or 0) != (d.get("ordered_qty") or 0)]
#         elif mismatch_filter == "PO vs PR":
#             data = [d for d in data if (d.get("ordered_qty") or 0) != (d.get("received_qty") or 0)]
#         elif mismatch_filter == "All":
#             data = [d for d in data if (
#                 (d.get("demand_qty") or 0) != (d.get("draft_qty") or 0) or
#                 (d.get("draft_qty") or 0) != (d.get("ordered_qty") or 0) or
#                 (d.get("ordered_qty") or 0) != (d.get("received_qty") or 0)
#             )]

#     return data


# def safe_date_diff(date1, date2):
#     """Return difference in days date1 - date2 if both present, else None"""
#     if not date1 or not date2:
#         return None
#     try:
#         return (getdate(date1) - getdate(date2)).days
#     except Exception:
#         return None


# def get_po_pr_only_data(filters):
#     where = ["po.docstatus = 1"]
#     values = {}

#     if filters.get("from_date") and filters.get("to_date"):
#         where.append("po.transaction_date BETWEEN %(from_date)s AND %(to_date)s")
#         values["from_date"] = filters["from_date"]
#         values["to_date"] = filters["to_date"]

#     if filters.get("supplier"):
#         where.append("po.supplier = %(supplier)s")
#         values["supplier"] = filters["supplier"]

#     if filters.get("item_code"):
#         where.append("poi.item_code = %(item_code)s")
#         values["item_code"] = filters["item_code"]

#     where_clause = "WHERE " + " AND ".join(where)

#     query = f"""
#         SELECT
#             poi.item_code,
#             poi.item_name,
#             po.supplier,
#             po.transaction_date AS po_date,
#             po.name AS purchase_order,
#             po.schedule_date as po_scheduled_date,
#             u.full_name as created_by,

#             COALESCE(SUM(poi.qty), 0) AS ordered_qty,
#             COALESCE(SUM(poi.amount), 0) AS ordered_value,

#             COALESCE(SUM(pri.received_qty), 0) AS received_qty,
#             COALESCE(SUM(pri.rejected_qty), 0) AS rejected_qty,
#             COALESCE(SUM(pri.received_qty * COALESCE(pri.rate, poi.rate, 0)), 0) AS received_value,
#             MIN(pr.posting_date) AS pr_date,
#             MIN(pr.name) AS purchase_receipt

#         FROM `tabPurchase Order` po
#         LEFT JOIN `tabPurchase Order Item` poi ON poi.parent = po.name
#         LEFT JOIN `tabPurchase Receipt Item` pri ON pri.purchase_order_item = poi.name
#         LEFT JOIN `tabPurchase Receipt` pr ON pr.name = pri.parent AND pr.docstatus = 1
#         left join `tabUser` u on u.email = po.owner

#         {where_clause}
#         GROUP BY poi.item_code, poi.item_name, po.supplier, po.transaction_date, po.name
#     """

#     rows = frappe.db.sql(query, values, as_dict=True)

#     data = []
#     for r in rows:
#         ordered = float(r.get("ordered_qty") or 0)
#         received = float(r.get("received_qty") or 0)
#         ordered_value = float(r.get("ordered_value") or 0)
#         received_value = float(r.get("received_value") or 0)

#         # persentase dan lead time
#         r["ordered_pct"] = 100.0  # karena kita mulai dari PO
#         r["received_pct"] = round((received / ordered * 100) if ordered else 0, 2)
#         r["lead_po_pr"] = safe_date_diff(r.get("pr_date"), r.get("po_date"))

#         # supaya kolom konsisten dengan report utama
#         r["demand_qty"] = None
#         r["draft_qty"] = None
#         r["demand_value"] = None
#         r["draft_value"] = None
#         r["lead_mr_dpo"] = None
#         r["lead_dpo_po"] = None

#         data.append(r)

#     return data


import frappe
from frappe.utils import getdate

# def execute(filters=None):
#     if not filters:
#         filters = {}

#     columns = get_columns(filters)
#     data = get_data(filters)

#     return columns, data

def execute(filters=None):
    if not filters:
        filters = {}

    columns = get_columns(filters)
    data = get_data(filters)
    report_summary = get_report_summary(data, filters)

    return columns, data, None, None, report_summary



def get_columns(filters=None):
    if filters and filters.get("po_vs_pr_only"):
        return [
            {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 120},
            {"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 200},
            {"label": "Min Order Qty", "fieldname": "min_order_qty", "fieldtype": "Float", "width": 120},   # NEW
            {"label": "Supplier", "fieldname": "supplier", "fieldtype": "Link", "options": "Supplier", "width": 150},
            {"label": "PIC", "fieldname": "created_by", "fieldtype": "Data", "width": 150},

            {"label": "PO Date", "fieldname": "po_date", "fieldtype": "Date", "width": 100},
            {"label": "Required Date", "fieldname": "po_scheduled_date", "fieldtype": "Date", "width": 100},
            {"label": "Ordered Qty", "fieldname": "ordered_qty", "fieldtype": "Float", "width": 100},
            {"label": "Ordered Value", "fieldname": "ordered_value", "fieldtype": "Currency", "width": 120},

            {"label": "PR Date", "fieldname": "pr_date", "fieldtype": "Date", "width": 100},
            {"label": "Received Qty", "fieldname": "received_qty", "fieldtype": "Float", "width": 100},
            {"label": "Rejected Qty", "fieldname": "rejected_qty", "fieldtype": "Float", "width": 100},
            {"label": "Received Value", "fieldname": "received_value", "fieldtype": "Currency", "width": 120},
            {"label": "Received %", "fieldname": "received_pct", "fieldtype": "Percent", "width": 80},
            {"label": "Lead PO → PR (days)", "fieldname": "lead_po_pr", "fieldtype": "Int", "width": 110},

            {"label": "PO Doc", "fieldname": "purchase_order", "fieldtype": "Link", "options": "Purchase Order", "width": 140},
            {"label": "PR Doc", "fieldname": "purchase_receipt", "fieldtype": "Link", "options": "Purchase Receipt", "width": 140},
        ]

    elif filters and filters.get("show_leadtime_view"):
        return [
            {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 120},
            {"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 200},
            {"label": "Min Order Qty", "fieldname": "min_order_qty", "fieldtype": "Float", "width": 120},   # NEW
            {"label": "Supplier", "fieldname": "supplier", "fieldtype": "Link", "options": "Supplier", "width": 150},
            {"label": "Material Request", "fieldname": "material_request", "fieldtype": "Link", "options": "Material Request", "width": 140},

            {"label": "Demand Qty", "fieldname": "demand_qty", "fieldtype": "Float", "width": 90},
            {"label": "Demand Value", "fieldname": "demand_value", "fieldtype": "Currency", "width": 110},

            {"label": "DPO Qty", "fieldname": "draft_qty", "fieldtype": "Float", "width": 90},
            {"label": "DPO Value", "fieldname": "draft_value", "fieldtype": "Currency", "width": 110},

            {"label": "Ordered Qty", "fieldname": "ordered_qty", "fieldtype": "Float", "width": 90},
            {"label": "Ordered Value", "fieldname": "ordered_value", "fieldtype": "Currency", "width": 110},
            {"label": "Ordered %", "fieldname": "ordered_pct", "fieldtype": "Percent", "width": 80},

            {"label": "Received Qty", "fieldname": "received_qty", "fieldtype": "Float", "width": 90},
            {"label": "Received Value", "fieldname": "received_value", "fieldtype": "Currency", "width": 110},
            {"label": "Received %", "fieldname": "received_pct", "fieldtype": "Percent", "width": 80},

            {"label": "MR → DPO (days)", "fieldname": "lead_mr_dpo", "fieldtype": "Int", "width": 110},
            {"label": "DPO → PO (days)", "fieldname": "lead_dpo_po", "fieldtype": "Int", "width": 110},
            {"label": "PO → PR (days)", "fieldname": "lead_po_pr", "fieldtype": "Int", "width": 110},
        ]

    else:
        return [
            {"label": "MR Date", "fieldname": "mr_date", "fieldtype": "Date", "width": 90},
            {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item", "width": 120},
            {"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data", "width": 200},
            {"label": "Min Order Qty", "fieldname": "min_order_qty", "fieldtype": "Float", "width": 120},   # NEW
            {"label": "Opening Stock", "fieldname": "closed_qty", "fieldtype": "Float", "width": 90},

            {"label": "Demand Qty (MR)", "fieldname": "demand_qty", "fieldtype": "Float", "width": 100},
            {"label": "Demand Value (MR)", "fieldname": "demand_value", "fieldtype": "Currency", "width": 130},

            {"label": "DPO Date", "fieldname": "dpo_date", "fieldtype": "Datetime", "width": 140},
            {"label": "DPO Qty", "fieldname": "draft_qty", "fieldtype": "Float", "width": 100},
            {"label": "DPO Value", "fieldname": "draft_value", "fieldtype": "Currency", "width": 130},

            {"label": "PO Date", "fieldname": "po_date", "fieldtype": "Datetime", "width": 140},
            {"label": "Ordered Qty", "fieldname": "ordered_qty", "fieldtype": "Float", "width": 100},
            {"label": "Ordered Value", "fieldname": "ordered_value", "fieldtype": "Currency", "width": 130},
            {"label": "Ordered %", "fieldname": "ordered_pct", "fieldtype": "Percent", "width": 90},

            {"label": "PR Date", "fieldname": "pr_date", "fieldtype": "Datetime", "width": 140},
            {"label": "Received Qty", "fieldname": "received_qty", "fieldtype": "Float", "width": 100},
            {"label": "Rejected Qty", "fieldname": "rejected_qty", "fieldtype": "Float", "width": 100},
            {"label": "Received Value", "fieldname": "received_value", "fieldtype": "Currency", "width": 130},
            {"label": "Received %", "fieldname": "received_pct", "fieldtype": "Percent", "width": 90},

            {"label": "MR → DPO (days)", "fieldname": "lead_mr_dpo", "fieldtype": "Int", "width": 110},
            {"label": "DPO → PO (days)", "fieldname": "lead_dpo_po", "fieldtype": "Int", "width": 110},
            {"label": "PO → PR (days)", "fieldname": "lead_po_pr", "fieldtype": "Int", "width": 110},

            {"label": "Supplier", "fieldname": "supplier", "fieldtype": "Link", "options": "Supplier", "width": 150},
            {"label": "MR Doc", "fieldname": "material_request", "fieldtype": "Link", "options": "Material Request", "width": 140},
            {"label": "DPO Doc", "fieldname": "draft_po_example", "fieldtype": "Link", "options": "Draft Purchase Order", "width": 140},
            {"label": "PO Doc", "fieldname": "purchase_order", "fieldtype": "Link", "options": "Purchase Order", "width": 140},
            {"label": "PR Doc", "fieldname": "purchase_receipt", "fieldtype": "Link", "options": "Purchase Receipt", "width": 140},
        ]

# def get_data(filters):

#     if filters.get("po_vs_pr_only"):
#         return get_po_pr_only_data(filters)

#     where_mr = ["mr.material_request_type = 'Purchase'", "mri.docstatus = 1"]
#     values = {}

#     if filters.get("from_date") and filters.get("to_date"):
#         where_mr.append("mr.transaction_date BETWEEN %(from_date)s AND %(to_date)s")
#         values["from_date"] = filters["from_date"]
#         values["to_date"] = filters["to_date"]

#     if filters.get("item_code"):
#         where_mr.append("mri.item_code = %(item_code)s")
#         values["item_code"] = filters["item_code"]

#     where_mr_clause = "WHERE " + " AND ".join(where_mr)

#     query = f"""
#         SELECT
#             mr_base.mr_date,
#             mr_base.item_code,
#             mr_base.item_name,
#             mr_base.min_order_qty,
#             mr_base.closed_qty,

#             mr_base.demand_qty,
#             mr_base.demand_value,

#             COALESCE(dpo.draft_qty, 0) AS draft_qty,
#             COALESCE(dpo.draft_value, 0) AS draft_value,
#             dpo.dpo_date,
#             dpo.draft_po_example,

#             COALESCE(po.ordered_qty, 0) AS ordered_qty,
#             COALESCE(po.ordered_value, 0) AS ordered_value,
#             po.po_date,
#             po.purchase_order,

#             COALESCE(pr.received_qty, 0) AS received_qty,
#             COALESCE(pr.rejected_qty, 0) AS rejected_qty,
#             COALESCE(pr.received_value, 0) AS received_value,
#             pr.pr_date,
#             pr.purchase_receipt,

#             mr_base.material_request,
#             po.supplier

#         FROM (
#             /* ================= MR BASE ================= */
#             SELECT
#                 mri.name AS mr_item,
#                 mr.transaction_date AS mr_date,
#                 mri.item_code,
#                 mri.item_name,
#                 item.min_order_qty,
#                 mri.actual_qty AS closed_qty,
#                 mri.qty AS demand_qty,
#                 COALESCE(mri.amount, mri.qty * mri.rate) AS demand_value,
#                 mr.name AS material_request
#             FROM `tabMaterial Request` mr
#             JOIN `tabMaterial Request Item` mri
#                 ON mri.parent = mr.name
#             LEFT JOIN `tabItem` item
#                 ON item.name = mri.item_code
#             {where_mr_clause}
#             GROUP BY mri.name
#         ) mr_base

#         /* ================= DRAFT PO ================= */
#         LEFT JOIN (
#             SELECT
#                 dpoi.purchase_request_item AS mr_item,
#                 SUM(dpoi.qty) AS draft_qty,
#                 SUM(COALESCE(dpoi.amount, dpoi.qty * dpoi.rate)) AS draft_value,
#                 MIN(dpo.creation) AS dpo_date,
#                 MIN(dpo.name) AS draft_po_example
#             FROM `tabDraft Purchase Order Item` dpoi
#             JOIN `tabDraft Purchase Order` dpo
#                 ON dpo.name = dpoi.parent
#                 AND dpo.docstatus = 1
#             GROUP BY dpoi.purchase_request_item
#         ) dpo ON dpo.mr_item = mr_base.mr_item

#         /* ================= PO (FIXED - OPSI A FINAL) ================= */
#         LEFT JOIN (
#             SELECT
#                 poi.material_request_item AS mr_item,
#                 SUM(poi.qty) AS ordered_qty,
#                 SUM(COALESCE(poi.amount, poi.qty * poi.rate)) AS ordered_value,
#                 MIN(po.transaction_date) AS po_date,
#                 MIN(po.name) AS purchase_order,
#                 MIN(po.supplier) AS supplier
#             FROM `tabPurchase Order Item` poi
#             JOIN `tabPurchase Order` po
#                 ON po.name = poi.parent
#                 AND po.docstatus = 1
#                 AND po.draft_po_ref IS NOT NULL
#             GROUP BY poi.material_request_item
#         ) po ON po.mr_item = mr_base.mr_item


#         /* ================= PR ================= */
#         LEFT JOIN (
#             SELECT
#                 poi.material_request_item AS mr_item,
#                 SUM(pri.received_qty) AS received_qty,
#                 SUM(pri.rejected_qty) AS rejected_qty,
#                 SUM(pri.received_qty * pri.rate) AS received_value,
#                 MIN(pr.posting_date) AS pr_date,
#                 MIN(pr.name) AS purchase_receipt
#             FROM `tabPurchase Receipt Item` pri
#             JOIN `tabPurchase Order Item` poi
#                 ON poi.name = pri.purchase_order_item
#             JOIN `tabPurchase Receipt` pr
#                 ON pr.name = pri.parent
#                 AND pr.docstatus = 1
#             GROUP BY poi.material_request_item
#         ) pr ON pr.mr_item = mr_base.mr_item
#     """

#     rows = frappe.db.sql(query, values, as_dict=True)

#     data = []
#     for r in rows:
#         demand = float(r.get("demand_qty") or 0)
#         ordered = float(r.get("ordered_qty") or 0)
#         received = float(r.get("received_qty") or 0)

#         r["ordered_pct"] = round((ordered / demand * 100) if demand else 0, 2)
#         r["received_pct"] = round((received / ordered * 100) if ordered else 0, 2)

#         r["lead_mr_dpo"] = safe_date_diff(r.get("dpo_date"), r.get("mr_date"))
#         r["lead_dpo_po"] = safe_date_diff(r.get("po_date"), r.get("dpo_date"))
#         r["lead_po_pr"] = safe_date_diff(r.get("pr_date"), r.get("po_date"))

#         data.append(r)

#     return data

def get_data(filters):

    if filters.get("po_vs_pr_only"):
        return get_po_pr_only_data(filters)

    where_mr = ["mr.material_request_type = 'Purchase'", "mri.docstatus = 1"]
    values = {}

    if filters.get("from_date") and filters.get("to_date"):
        where_mr.append("mr.transaction_date BETWEEN %(from_date)s AND %(to_date)s")
        values["from_date"] = filters["from_date"]
        values["to_date"] = filters["to_date"]

    if filters.get("item_code"):
        where_mr.append("mri.item_code = %(item_code)s")
        values["item_code"] = filters["item_code"]

    where_mr_clause = "WHERE " + " AND ".join(where_mr)

    query = f"""
        SELECT
            mr_base.mr_date,
            mr_base.item_code,
            mr_base.item_name,
            mr_base.min_order_qty,
            mr_base.closed_qty,

            mr_base.demand_qty,
            mr_base.demand_value,

            COALESCE(dpo.draft_qty, 0) AS draft_qty,
            COALESCE(dpo.draft_value, 0) AS draft_value,
            dpo.dpo_date,
            dpo.draft_po_example,

            COALESCE(po.ordered_qty, 0) AS ordered_qty,
            COALESCE(po.ordered_value, 0) AS ordered_value,
            po.po_date,
            po.purchase_order,

            COALESCE(pr.received_qty, 0) AS received_qty,
            COALESCE(pr.rejected_qty, 0) AS rejected_qty,
            COALESCE(pr.received_value, 0) AS received_value,
            pr.pr_date,
            pr.purchase_receipt,

            mr_base.material_request,
            po.supplier

        FROM (
            /* ================= MR BASE ================= */
            SELECT
                mri.name AS mr_item,
                mr.transaction_date AS mr_date,
                mri.item_code,
                mri.item_name,
                item.min_order_qty,
                mri.actual_qty AS closed_qty,
                mri.qty AS demand_qty,
                COALESCE(mri.amount, mri.qty * mri.rate) AS demand_value,
                mr.name AS material_request
            FROM `tabMaterial Request` mr
            JOIN `tabMaterial Request Item` mri
                ON mri.parent = mr.name
            LEFT JOIN `tabItem` item
                ON item.name = mri.item_code
            {where_mr_clause}
            Group BY mri.name
        ) mr_base

        /* ================= DPO ================= */
        LEFT JOIN (
            SELECT
                dpoi.purchase_request_item AS mr_item,
                SUM(dpoi.qty) AS draft_qty,
                SUM(COALESCE(dpoi.amount, dpoi.qty * dpoi.rate)) AS draft_value,
                MIN(dpo.creation) AS dpo_date,
                MIN(dpo.name) AS draft_po_example
            FROM `tabDraft Purchase Order Item` dpoi
            JOIN `tabDraft Purchase Order` dpo
                ON dpo.name = dpoi.parent
                AND dpo.docstatus = 1
            GROUP BY dpoi.purchase_request_item
        ) dpo ON dpo.mr_item = mr_base.mr_item 

        /* ================= PO ================= */
        LEFT JOIN (
            SELECT
                poi.material_request_item AS mr_item,
                SUM(poi.qty) AS ordered_qty,
                SUM(COALESCE(poi.amount, poi.qty * poi.rate)) AS ordered_value,
                MIN(po.transaction_date) AS po_date,
                MIN(po.name) AS purchase_order,
                MIN(po.supplier) AS supplier
            FROM `tabPurchase Order Item` poi
            JOIN `tabPurchase Order` po
                ON po.name = poi.parent
                AND po.docstatus = 1
            GROUP BY poi.material_request_item
        ) po ON po.mr_item = mr_base.mr_item

        /* ================= PR ================= */
        LEFT JOIN (
            SELECT
                poi.material_request_item AS mr_item,
                SUM(pri.received_qty) AS received_qty,
                SUM(pri.rejected_qty) AS rejected_qty,
                SUM(pri.received_qty * pri.rate) AS received_value,
                MIN(pr.posting_date) AS pr_date,
                MIN(pr.name) AS purchase_receipt
            FROM `tabPurchase Receipt Item` pri
            JOIN `tabPurchase Order Item` poi
                ON poi.name = pri.purchase_order_item
            JOIN `tabPurchase Receipt` pr
                ON pr.name = pri.parent
                AND pr.docstatus = 1
            GROUP BY poi.material_request_item
        ) pr ON pr.mr_item = mr_base.mr_item
    """

    rows = frappe.db.sql(query, values, as_dict=True)

    data = []
    for r in rows:
        demand = float(r.get("demand_qty") or 0)
        ordered = float(r.get("ordered_qty") or 0)
        received = float(r.get("received_qty") or 0)

        r["ordered_pct"] = round((ordered / demand * 100) if demand else 0, 2)
        r["received_pct"] = round((received / ordered * 100) if ordered else 0, 2)

        r["lead_mr_dpo"] = safe_date_diff(r.get("dpo_date"), r.get("mr_date"))
        r["lead_dpo_po"] = safe_date_diff(r.get("po_date"), r.get("dpo_date"))
        r["lead_po_pr"] = safe_date_diff(r.get("pr_date"), r.get("po_date"))

        data.append(r)

    return data


def safe_date_diff(date1, date2):
    if not date1 or not date2:
        return None
    try:
        return (getdate(date1) - getdate(date2)).days
    except Exception:
        return None


def get_po_pr_only_data(filters):

    where = ["po.docstatus = 1"]
    values = {}

    if filters.get("from_date") and filters.get("to_date"):
        where.append("po.transaction_date BETWEEN %(from_date)s AND %(to_date)s")
        values["from_date"] = filters["from_date"]
        values["to_date"] = filters["to_date"]

    if filters.get("supplier"):
        where.append("po.supplier = %(supplier)s")
        values["supplier"] = filters["supplier"]

    if filters.get("item_code"):
        where.append("poi.item_code = %(item_code)s")
        values["item_code"] = filters["item_code"]

    where_clause = "WHERE " + " AND ".join(where)
    
    query = f"""
        SELECT
            poi.item_code,
            poi.item_name,
            item.min_order_qty AS min_order_qty,
            po.supplier,
            po.transaction_date AS po_date,
            po.name AS purchase_order,
            po.schedule_date AS po_scheduled_date,
            u.full_name AS created_by,

            MAX(poi.qty) AS ordered_qty,
            MAX(COALESCE(poi.amount, poi.qty * COALESCE(poi.rate, 0))) AS ordered_value,


            COALESCE(SUM(pri.received_qty), 0) AS received_qty,
            COALESCE(SUM(pri.rejected_qty), 0) AS rejected_qty,
            COALESCE(
                SUM(pri.received_qty * COALESCE(pri.rate, poi.rate, 0)),
                0
            ) AS received_value,

            MIN(pr.posting_date) AS pr_date,
            MIN(pr.name) AS purchase_receipt

        FROM `tabPurchase Order` po
        LEFT JOIN `tabPurchase Order Item` poi
            ON poi.parent = po.name

        LEFT JOIN `tabItem` item
            ON item.name = poi.item_code

        LEFT JOIN `tabPurchase Receipt Item` pri
            ON pri.purchase_order_item = poi.name

        LEFT JOIN `tabPurchase Receipt` pr
            ON pr.name = pri.parent
            AND pr.docstatus = 1

        LEFT JOIN `tabUser` u
            ON u.email = po.owner

        {where_clause}
        AND po.docstatus = 1
        GROUP BY poi.item_code, po.name
    """



    rows = frappe.db.sql(query, values, as_dict=True)

    data = []
    for r in rows:
        ordered = float(r.get("ordered_qty") or 0)
        received = float(r.get("received_qty") or 0)

        r["ordered_pct"] = 100.0
        r["received_pct"] = round((received / ordered * 100) if ordered else 0, 2)
        r["lead_po_pr"] = safe_date_diff(r.get("pr_date"), r.get("po_date"))

        r["demand_qty"] = None
        r["draft_qty"] = None
        r["demand_value"] = None
        r["draft_value"] = None
        r["lead_mr_dpo"] = None
        r["lead_dpo_po"] = None

        data.append(r)

    return data

def get_report_summary(data, filters):

    if not data:
        return []

    # ---------- helper ----------
    def safe_sum(field):
        return int(sum(float(d.get(field) or 0) for d in data))

    def safe_avg(field):
        vals = [d.get(field) for d in data if d.get(field) is not None]
        return int(round(sum(vals) / len(vals))) if vals else 0

    def sku_count(condition_fn):
        return len(set(
            d.get("item_code")
            for d in data
            if d.get("item_code") and condition_fn(d)
        ))

    def pct_indicator(pct):
        if pct >= 95:
            return "green"
        elif pct >= 80:
            return "orange"
        return "red"

    # ---------- VALUE ----------
    demand_value = safe_sum("demand_value")
    dpo_value = safe_sum("draft_value")
    po_value = safe_sum("ordered_value")
    pr_value = safe_sum("received_value")

    # ---------- QTY ----------
    demand_qty = safe_sum("demand_qty")
    ordered_qty = safe_sum("ordered_qty")
    received_qty = safe_sum("received_qty")

    # ---------- SKU ----------
    demand_sku = sku_count(lambda d: (d.get("demand_qty") or 0) > 0)
    dpo_sku = sku_count(lambda d: (d.get("draft_qty") or 0) > 0)
    po_sku = sku_count(lambda d: (d.get("ordered_qty") or 0) > 0)
    pr_sku = sku_count(lambda d: (d.get("received_qty") or 0) > 0)

    # ---------- PERFORMANCE ----------
    ordered_pct = int(round((ordered_qty / demand_qty * 100))) if demand_qty else 0
    received_pct = int(round((received_qty / ordered_qty * 100))) if ordered_qty else 0

    summary = []

    # =================================================
    # BLOCK A — VALUE SUMMARY
    # =================================================
    summary.extend([
        {"label": "Demand Value", "value": demand_value, "indicator": "blue"},
        {"label": "DPO Value", "value": dpo_value, "indicator": "blue"},
        {"label": "PO Value", "value": po_value, "indicator": "blue"},
        {"label": "PR Value", "value": pr_value, "indicator": "blue"},
    ])

    # =================================================
    # BLOCK B — SKU SUMMARY
    # =================================================
    summary.extend([
        {"label": "Demand SKU", "value": demand_sku, "indicator": "blue"},
        {"label": "DPO SKU", "value": dpo_sku, "indicator": "blue"},
        {"label": "PO SKU", "value": po_sku, "indicator": "blue"},
        {"label": "PR SKU", "value": pr_sku, "indicator": "blue"},
    ])

    # =================================================
    # BLOCK C — PERFORMANCE & LEADTIME
    # =================================================
    summary.extend([
        {
            "label": "Ordered Fulfillment %",
            "value": ordered_pct,
            "indicator": pct_indicator(ordered_pct)
        },
        {
            "label": "Received Fulfillment %",
            "value": received_pct,
            "indicator": pct_indicator(received_pct)
        },
        {
            "label": "Avg MR → DPO (days)",
            "value": safe_avg("lead_mr_dpo"),
            "indicator": "blue"
        },
        {
            "label": "Avg DPO → PO (days)",
            "value": safe_avg("lead_dpo_po"),
            "indicator": "blue"
        },
        {
            "label": "Avg PO → PR (days)",
            "value": safe_avg("lead_po_pr"),
            "indicator": "blue"
        }
    ])

    return summary

# def get_report_summary(data, filters):

#     if not data:
#         return []

#     def safe_sum(field):
#         return sum(float(d.get(field) or 0) for d in data)

#     def safe_avg(field):
#         vals = [d.get(field) for d in data if d.get(field) is not None]
#         return round(sum(vals) / len(vals), 2) if vals else 0

#     total_demand = safe_sum("demand_qty")
#     total_ordered = safe_sum("ordered_qty")
#     total_received = safe_sum("received_qty")

#     total_sku = len(set(d.get("item_code") for d in data if d.get("item_code")))

#     ordered_pct = round((total_ordered / total_demand * 100), 2) if total_demand else 0
#     received_pct = round((total_received / total_ordered * 100), 2) if total_ordered else 0

#     def pct_indicator(pct):
#         if pct >= 95:
#             return "green"
#         elif pct >= 80:
#             return "orange"
#         return "red"

#     summary = []

#     # ================= PO vs PR ONLY =================
#     if filters.get("po_vs_pr_only"):

#         outstanding_qty = total_ordered - total_received

#         summary.extend([
#             {
#                 "label": "Total Ordered Qty",
#                 "value": total_ordered,
#                 "indicator": "blue"
#             },
#             {
#                 "label": "Total Received Qty",
#                 "value": total_received,
#                 "indicator": "blue"
#             },
#             {
#                 "label": "Outstanding Qty",
#                 "value": outstanding_qty,
#                 "indicator": "red" if outstanding_qty > 0 else "green"
#             },
#             {
#                 "label": "Received Fulfillment %",
#                 "value": received_pct,
#                 "indicator": pct_indicator(received_pct)
#             },
#             {
#                 "label": "Avg PO → PR (days)",
#                 "value": safe_avg("lead_po_pr"),
#                 "indicator": "blue"
#             }
#         ])

#         return summary

#     # ================= NORMAL / LEADTIME VIEW =================

#     summary.extend([
#         {
#             "label": "Total Demand Qty",
#             "value": total_demand,
#             "indicator": "blue"
#         },
#         {
#             "label": "Total Ordered Qty",
#             "value": total_ordered,
#             "indicator": "blue"
#         },
#         {
#             "label": "Total Received Qty",
#             "value": total_received,
#             "indicator": "blue"
#         },
#         {
#             "label": "Total SKU",
#             "value": total_sku,
#             "indicator": "blue"
#         },
#         {
#             "label": "Ordered Fulfillment %",
#             "value": ordered_pct,
#             "indicator": pct_indicator(ordered_pct)
#         },
#         {
#             "label": "Received Fulfillment %",
#             "value": received_pct,
#             "indicator": pct_indicator(received_pct)
#         },
#         {
#             "label": "Avg MR → DPO (days)",
#             "value": safe_avg("lead_mr_dpo"),
#             "indicator": "blue"
#         },
#         {
#             "label": "Avg DPO → PO (days)",
#             "value": safe_avg("lead_dpo_po"),
#             "indicator": "blue"
#         },
#         {
#             "label": "Avg PO → PR (days)",
#             "value": safe_avg("lead_po_pr"),
#             "indicator": "blue"
#         }
#     ])

#     return summary