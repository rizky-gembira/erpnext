# import frappe
# from frappe import _

# def execute(filters=None):
#     from_date = filters.get("from_date")
#     to_date = filters.get("to_date")

#     conditions = ""
#     if from_date:
#         conditions += f" AND mr.transaction_date >= '{from_date}'"
#     if to_date:
#         conditions += f" AND mr.transaction_date <= '{to_date}'"

#     columns = [
#         {"label": _("Asal"), "fieldname": "asal", "fieldtype": "Data", "width": 180},
#         {"label": _("Tujuan"), "fieldname": "tujuan", "fieldtype": "Data", "width": 180},
#         {"label": _("Total"), "fieldname": "total_order", "fieldtype": "Int", "width": 120},
#         {"label": _("Auto Rep"), "fieldname": "auto_rep", "fieldtype": "Int", "width": 100},
#         {"label": _("Pending"), "fieldname": "pending", "fieldtype": "Int", "width": 150},
#         {"label": _("Stopped"), "fieldname": "stopped", "fieldtype": "Int", "width": 150},
#         {"label": _("Delivered (Auto Rep)"), "fieldname": "auto_rep_sudah", "fieldtype": "Int", "width": 150},
#         {"label": _("Remainder (Auto Rep)"), "fieldname": "auto_rep_belum", "fieldtype": "Int", "width": 150},
#         {"label": _("Manual"), "fieldname": "manual", "fieldtype": "Int", "width": 100},
#         {"label": _("Delivered (Manual)"), "fieldname": "manual_sudah", "fieldtype": "Int", "width": 150},
#         {"label": _("Remainder (Manual)"), "fieldname": "manual_belum", "fieldtype": "Int", "width": 150},
#     ]

#     data = frappe.db.sql(f"""
#         SELECT 
#             mr.custom_asal AS asal,
#             mr.custom_tujuan AS tujuan,
#             COUNT(mr.name) AS total_order,
#             SUM(CASE WHEN mr.name LIKE 'AUTO-REP-%' THEN 1 ELSE 0 END) AS auto_rep,
#             SUM(CASE WHEN mr.name LIKE 'AUTO-REP-%' AND mr.status = 'Pending' THEN 1 ELSE 0 END) AS pending,
#             SUM(CASE WHEN mr.name LIKE 'AUTO-REP-%' AND mr.status = 'Stopped' THEN 1 ELSE 0 END) AS stopped,                              
#             SUM(CASE WHEN mr.name LIKE 'AUTO-REP-%' AND mr.transfer_status = 'Completed' THEN 1 ELSE 0 END) AS auto_rep_sudah,
#             SUM(CASE WHEN mr.name LIKE 'AUTO-REP-%' AND mr.transfer_status != 'Completed' THEN 1 ELSE 0 END) AS auto_rep_belum,
#             SUM(CASE WHEN mr.name LIKE 'REQINV-%' THEN 1 ELSE 0 END) AS manual,
#             SUM(CASE WHEN mr.name LIKE 'REQINV-%' AND mr.transfer_status = 'Completed' THEN 1 ELSE 0 END) AS manual_sudah,
#             SUM(CASE WHEN mr.name LIKE 'REQINV-%' AND mr.transfer_status != 'Completed' THEN 1 ELSE 0 END) AS manual_belum
#         FROM `tabMaterial Request` mr
#         WHERE mr.docstatus = 1
#         AND mr.custom_asal IS NOT NULL
#         AND mr.custom_asal like "DC%"                 
#         AND mr.material_request_type = 'Material Transfer'
#         {conditions}
#         GROUP BY mr.custom_asal, mr.custom_tujuan
#         ORDER BY mr.custom_asal, mr.custom_tujuan
#     """, as_dict=True)

#     # Summary calculation
#     total_order = sum(row.total_order for row in data)
#     total_auto_rep = sum(row.auto_rep for row in data)
#     total_manual = sum(row.manual for row in data)
#     total_sudah = sum(row.auto_rep_sudah + row.manual_sudah for row in data)
#     total_belum = sum(row.auto_rep_belum + row.manual_belum for row in data)
#     total_pending = sum(row.pending for row in data)
#     total_stopped = sum(row.stopped for row in data)

#     persentase_terpenuhi = round((total_sudah / total_order) * 100, 2) if total_order else 0

#     report_summary = [
#         {"label": _("Total Order"), "value": total_order, "indicator": "blue"},
#         {"label": _("Auto Rep"), "value": total_auto_rep, "indicator": "orange"},
#         {"label": _("Manual"), "value": total_manual, "indicator": "green"},
#         {"label": _("Delivered"), "value": total_sudah, "indicator": "green"},
#         {"label": _("Belum Dikirim"), "value": total_belum, "indicator": "red"},
#         {"label": _("Pending"), "value": total_pending, "indicator": "yellow"},
#         {"label": _("Stopped"), "value": total_stopped, "indicator": "red"},
#         {"label": _("Persentase Terkirim"), "value": f"{persentase_terpenuhi}%", "indicator": "blue"},
#     ]

#     return columns, data, None, None, report_summary
import frappe
from frappe import _

def execute(filters=None):
	filters = filters or {}

	from_date = filters.get("from_date")
	to_date = filters.get("to_date")

	conditions = ""
	if from_date:
		conditions += f" AND mr.transaction_date >= '{from_date}'"
	if to_date:
		conditions += f" AND mr.transaction_date <= '{to_date}'"

	columns = [
		{"label": _("Asal"), "fieldname": "asal", "fieldtype": "Data", "width": 220},
		{"label": _("Tujuan"), "fieldname": "tujuan", "fieldtype": "Data", "width": 220},
		{"label": _("Total"), "fieldname": "total_order", "fieldtype": "Int", "width": 100},
		{"label": _("Auto Rep"), "fieldname": "auto_rep", "fieldtype": "Int", "width": 100},
		{"label": _("Pending"), "fieldname": "pending", "fieldtype": "Int", "width": 100},
		{"label": _("Stopped"), "fieldname": "stopped", "fieldtype": "Int", "width": 100},
		{"label": _("Delivered (Auto Rep)"), "fieldname": "auto_rep_sudah", "fieldtype": "Int", "width": 160},
		{"label": _("Remainder (Auto Rep)"), "fieldname": "auto_rep_belum", "fieldtype": "Int", "width": 160},
		{"label": _("Manual"), "fieldname": "manual", "fieldtype": "Int", "width": 100},
		{"label": _("Delivered (Manual)"), "fieldname": "manual_sudah", "fieldtype": "Int", "width": 160},
		{"label": _("Remainder (Manual)"), "fieldname": "manual_belum", "fieldtype": "Int", "width": 160},
	]

	data = frappe.db.sql(f"""
		SELECT
			mri.from_warehouse AS asal,
			mri.warehouse AS tujuan,

			COUNT(DISTINCT mr.name) AS total_order,

			COUNT(DISTINCT CASE
				WHEN mr.owner = 'Administrator' THEN mr.name
			END) AS auto_rep,

			COUNT(DISTINCT CASE
				WHEN mr.owner = 'Administrator' AND mr.status = 'Pending' THEN mr.name
			END) AS pending,

			COUNT(DISTINCT CASE
				WHEN mr.owner = 'Administrator' AND mr.status = 'Stopped' THEN mr.name
			END) AS stopped,

			COUNT(DISTINCT CASE
				WHEN mr.owner = 'Administrator' AND mr.transfer_status = 'Completed' THEN mr.name
			END) AS auto_rep_sudah,

			COUNT(DISTINCT CASE
				WHEN mr.owner = 'Administrator' AND mr.transfer_status != 'Completed' THEN mr.name
			END) AS auto_rep_belum,

			COUNT(DISTINCT CASE
				WHEN mr.owner != 'Administrator' THEN mr.name
			END) AS manual,

			COUNT(DISTINCT CASE
				WHEN mr.owner != 'Administrator' AND mr.transfer_status = 'Completed' THEN mr.name
			END) AS manual_sudah,

			COUNT(DISTINCT CASE
				WHEN mr.owner != 'Administrator' AND mr.transfer_status != 'Completed' THEN mr.name
			END) AS manual_belum

		FROM `tabMaterial Request` mr
		JOIN `tabMaterial Request Item` mri
			ON mri.parent = mr.name

		WHERE mr.docstatus = 1
		AND mr.material_request_type = 'Material Transfer'
		AND mri.from_warehouse IS NOT NULL
		AND mri.from_warehouse LIKE 'DC%%'
		{conditions}

		GROUP BY mri.from_warehouse, mri.warehouse
		ORDER BY mri.from_warehouse, mri.warehouse
	""", as_dict=True)

	# ======================
	# SUMMARY
	# ======================
	total_order = sum(d.total_order for d in data)
	total_auto_rep = sum(d.auto_rep for d in data)
	total_manual = sum(d.manual for d in data)
	total_sudah = sum(d.auto_rep_sudah + d.manual_sudah for d in data)
	total_belum = sum(d.auto_rep_belum + d.manual_belum for d in data)
	total_pending = sum(d.pending for d in data)
	total_stopped = sum(d.stopped for d in data)

	persentase_terpenuhi = (
		round((total_sudah / total_order) * 100, 2) if total_order else 0
	)

	report_summary = [
		{"label": _("Total Order"), "value": total_order, "indicator": "blue"},
		{"label": _("Auto Replenish"), "value": total_auto_rep, "indicator": "orange"},
		{"label": _("Manual"), "value": total_manual, "indicator": "green"},
		{"label": _("Delivered"), "value": total_sudah, "indicator": "green"},
		{"label": _("Belum Dikirim"), "value": total_belum, "indicator": "red"},
		{"label": _("Pending"), "value": total_pending, "indicator": "yellow"},
		{"label": _("Stopped"), "value": total_stopped, "indicator": "red"},
		{"label": _("Persentase Terkirim"), "value": f"{persentase_terpenuhi}%", "indicator": "blue"},
	]

	return columns, data, None, None, report_summary
