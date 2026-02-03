import json
from math import ceil
from datetime import datetime

import frappe
from frappe import _
from frappe.utils import add_days, cint, flt, nowdate

import erpnext


# Tambahkan mapping warehouse berdasarkan hari
warehouse_day_mapping = {
	'Monday': ['STOCK GRA - PTGGS', 'STOCK GHW - PTGGS', 'STOCK GGS - PTGGS', 'STOCK GHTU - PTGGS', 'STOCK GHKR - PTGGS', 'STOCK GHAN - PTGGS'],
	'Tuesday': ['STOCK GRA - PTGGS', 'STOCK GHM - PTGGS', 'STOCK GGS - PTGGS', 'STOCK GHSR - PTGGS'],
	'Wednesday': ['STOCK GHTM - PTGGS', 'STOCK GHL - PTGGS', 'STOCK GHPD - PTGGS', 'STOCK GHGI - PTGGS'],
	'Thursday': ['STOCK GGS - PTGGS', 'STOCK GRA - PTGGS', 'STOCK GHTI - PTGGS', 'STOCK GHTU - PTGGS', 'STOCK GHKR - PTGGS', 'STOCK GHAN - PTGGS'],
	'Friday': ['STOCK GGS - PTGGS', 'STOCK GRA - PTGGS'],
	'Saturday': ['STOCK GHW - PTGGS', 'STOCK GHL - PTGGS', 'STOCK GHTM - PTGGS', 'STOCK GHPD - PTGGS', 'STOCK GHGI - PTGGS'],
	'Sunday': ['STOCK GGS - PTGGS', 'STOCK GRA - PTGGS'],  # Menambahkan hari Minggu jika perlu
}

def reorder_item():
	"""Reorder item if stock reaches reorder level"""
	# if initial setup not completed, return
	if not (frappe.db.a_row_exists("Company") and frappe.db.a_row_exists("Fiscal Year")):
		return

	if cint(frappe.db.get_value("Stock Settings", None, "auto_indent")):
		return _reorder_item()


def _reorder_item():
	material_requests = {"Purchase": {}, "Transfer": {}, "Material Issue": {}, "Manufacture": {}}
	warehouse_company = frappe._dict(
		frappe.db.sql(
			"""select name, company from `tabWarehouse`
		where disabled=0"""
		)
	)
	default_company = (
		erpnext.get_default_company() or frappe.db.sql("""select name from tabCompany limit 1""")[0][0]
	)

	# Ambil hari ini
	today = datetime.today().strftime('%A')  # Mengambil nama hari dalam format string (e.g., 'Monday')

	# Pilih gudang sesuai dengan hari
	warehouses_for_today = warehouse_day_mapping.get(today, [])

	items_to_consider = frappe.db.sql_list(
		"""select name from `tabItem` item
		where is_stock_item=1 and has_variants=0
			and disabled=0
			and (end_of_life is null or end_of_life='0000-00-00' or end_of_life > %(today)s)
			and (exists (select name from `tabItem Reorder` ir where ir.parent=item.name)
				or (variant_of is not null and variant_of != ''
				and exists (select name from `tabItem Reorder` ir where ir.parent=item.variant_of))
			)""",
		{"today": nowdate()},
	)

	if not items_to_consider:
		return

	item_warehouse_projected_qty = get_item_warehouse_projected_qty(items_to_consider)

	def add_to_material_request(
		item_code, warehouse, reorder_level, reorder_qty, material_request_type, warehouse_group=None
	):
		if warehouse not in warehouse_company:
			# a disabled warehouse
			return

		reorder_level = flt(reorder_level)
		reorder_qty = flt(reorder_qty)

		# projected_qty will be 0 if Bin does not exist
		if warehouse_group:
			projected_qty = flt(item_warehouse_projected_qty.get(item_code, {}).get(warehouse_group))
		else:
			projected_qty = flt(item_warehouse_projected_qty.get(item_code, {}).get(warehouse))
		
		# Ambil source_warehouse dari Item Default (pastikan field yang sesuai, misal: default_source_warehouse)
		# Jika field di Item Default hanya bernama "default_warehouse" dan memang itu merupakan source, maka gunakan itu.
		source_warehouse = frappe.db.get_value("Item Default", {"parent": item_code}, "default_warehouse")
		# Jika tidak ada source_warehouse yang didefinisikan, kamu bisa memutuskan untuk tidak memproses item ini,
		# atau fallback ke warehouse yang digunakan di reorder rule. Misalnya:
		if not source_warehouse:
			source_warehouse = warehouse

		# Ambil actual_qty dari Bin berdasarkan source_warehouse
		actual_qty = 0
		bin_doc = frappe.get_all(
			"Bin",
			filters={"item_code": item_code, "warehouse": source_warehouse},
			fields=["actual_qty"],
			limit=1,
		)
		if bin_doc:
			actual_qty = flt(bin_doc[0].actual_qty)	

		# Logika: reorder trigger tetap berdasarkan projected_qty,
		# namun hanya tambahkan item ke Material Request jika actual_qty di source_warehouse > 0.
		if (reorder_level or reorder_qty) and projected_qty <= reorder_level and actual_qty > 0:
			deficiency = reorder_level - projected_qty
			if deficiency > reorder_qty:
				reorder_qty = deficiency

			company = warehouse_company.get(warehouse) or default_company

			# material_requests[material_request_type].setdefault(company, []).append(
			# 	{"item_code": item_code, "warehouse": warehouse, "reorder_qty": reorder_qty}
			# )
			#######Fix From Warehouse
			material_requests[material_request_type].setdefault(company, []).append(
				{
					"item_code": item_code,
					"warehouse": warehouse,          # target toko
					"reorder_qty": reorder_qty,
					# "from_warehouse": source_warehouse,  # DC ASAL (FINAL)
				}
			)


	# Loop pemrosesan item tetap sama...
	for item_code in items_to_consider:
		item = frappe.get_doc("Item", item_code)

		if item.variant_of and not item.get("reorder_levels"):
			item.update_template_tables()

		if item.get("reorder_levels"):
			for d in item.get("reorder_levels"):
				# Periksa apakah gudang untuk hari ini ada dalam mapping dan tambahkan permintaan material
				if d.warehouse in warehouses_for_today:
					add_to_material_request(
						item_code,
						d.warehouse,
						d.warehouse_reorder_level,
						d.warehouse_reorder_qty,
						d.material_request_type,
						warehouse_group=d.warehouse_group,
					)

	if material_requests:
		return create_material_request(material_requests)

def get_item_warehouse_projected_qty(items_to_consider):
    item_warehouse_projected_qty = {}

    # Ambil semua data bin sekaligus
    bins = frappe.db.sql(
        """
        SELECT item_code, warehouse, projected_qty
        FROM tabBin
        WHERE item_code IN ({})
        AND IFNULL(warehouse, '') != ''
        """.format(", ".join(["%s"] * len(items_to_consider))),
        items_to_consider,
        as_dict=True,
    )

    # Ambil semua parent_warehouse dalam 1 query
    warehouse_parents = dict(
        frappe.db.sql("SELECT name, parent_warehouse FROM tabWarehouse WHERE disabled = 0")
    )

    for b in bins:
        item_code = b.item_code
        warehouse = b.warehouse
        projected_qty = flt(b.projected_qty)

        item_warehouse_projected_qty.setdefault(item_code, {})[warehouse] = projected_qty

        # Traverse ke atas menggunakan dictionary (bukan get_doc)
        parent = warehouse_parents.get(warehouse)
        while parent:
            item_warehouse_projected_qty[item_code][parent] = (
                item_warehouse_projected_qty[item_code].get(parent, 0) + projected_qty
            )
            parent = warehouse_parents.get(parent)

    return item_warehouse_projected_qty


def create_material_request(material_requests):
	mr_list = []
	exceptions_list = []

	def _log_exception(mr):
		if frappe.local.message_log:
			exceptions_list.extend(frappe.local.message_log)
			frappe.local.message_log = []
		else:
			exceptions_list.append(frappe.get_traceback())

		mr.log_error("Unable to create material request")

	for request_type in material_requests:
		for company in material_requests[request_type]:
			try:
				items = material_requests[request_type][company]
				if not items:
					continue

				# =====================================================
				# GROUP BY (TARGET WAREHOUSE, FROM WAREHOUSE)
				# =====================================================
				items_by_route = {}

				for d in items:
					d = frappe._dict(d)

					target_warehouse = d.warehouse
					custom_area = frappe.db.get_value(
						"Warehouse", target_warehouse, "custom_area"
					)

					# Tentukan SOURCE DC FINAL
					if custom_area == "GORONTALO":
						from_warehouse = frappe.db.get_value(
							"Item Default",
							{"parent": d.item_code},
							"default_warehouse",
						)
					elif custom_area == "MANADO":
						from_warehouse = "DC MANADO GUDANG 1 - PTGGS"
					elif custom_area == "MAKASSAR":
						from_warehouse = "DC MAKASSAR GUDANG 1 - PTGGS"
					else:
						from_warehouse = None

					# Safety: jangan transfer ke gudang sendiri
					# if target_warehouse == from_warehouse:
					# 	from_warehouse = ""

					# key = (target_warehouse, from_warehouse)
					# items_by_route.setdefault(key, []).append(d)
					if not from_warehouse:
						continue

					if frappe.utils.cstr(from_warehouse) == frappe.utils.cstr(target_warehouse):
						continue

					key = (target_warehouse, from_warehouse)
					items_by_route.setdefault(key, []).append(d)

				# =====================================================
				# CREATE MR PER ROUTE
				# =====================================================
				for (target_warehouse, from_warehouse), warehouse_items in items_by_route.items():
					mr = frappe.new_doc("Material Request")
					mr.update(
						{
							"company": company,
							"transaction_date": nowdate(),
							"material_request_type": "Material Transfer"
							if request_type == "Transfer"
							else request_type,
						}
					)

					# ============================
					# CUSTOM TITLE (PRODUCTION)
					# ============================
					from_wh = from_warehouse or "-"
					to_wh = target_warehouse

					mr.title = (
						f"AR | {from_wh} → {to_wh} | {nowdate()}"
					)

					for d in warehouse_items:
						item = frappe.get_doc("Item", d.item_code)
						uom = item.stock_uom
						conversion_factor = 1

						if request_type == "Purchase":
							uom = item.purchase_uom or item.stock_uom
							if uom != item.stock_uom:
								conversion_factor = (
									frappe.db.get_value(
										"UOM Conversion Detail",
										{"parent": item.name, "uom": uom},
										"conversion_factor",
									)
									or 1
								)

						qty = d.reorder_qty / conversion_factor
						if frappe.db.get_value("UOM", uom, "must_be_whole_number"):
							qty = ceil(qty)

						mr.append(
							"items",
							{
								"item_code": d.item_code,
								"schedule_date": add_days(
									nowdate(), cint(item.lead_time_days)
								),
								"qty": qty,
								"uom": uom,
								"stock_uom": item.stock_uom,
								"warehouse": target_warehouse,
								"from_warehouse": from_warehouse,
								"description": item.description,
								"item_group": item.item_group,
								"brand": item.brand,
							},
						)

					mr.schedule_date = max(
						[d.schedule_date for d in mr.items] or [nowdate()]
					)
					mr.flags.ignore_mandatory = True
					mr.insert()
					mr.submit()
					mr_list.append(mr)

			except Exception:
				_log_exception(mr)

	return mr_list



def send_email_notification(mr_list):
	"""Notify user about auto creation of indent"""

	email_list = frappe.db.sql_list(
		"""select distinct r.parent
		from `tabHas Role` r, tabUser p
		where p.name = r.parent and p.enabled = 1 and p.docstatus < 2
		and r.role in ('Purchase Manager','Stock Manager')
		and p.name not in ('Administrator', 'All', 'Guest')"""
	)

	msg = frappe.render_template("templates/emails/reorder_item.html", {"mr_list": mr_list})

	frappe.sendmail(recipients=email_list, subject=_("Auto Material Requests Generated"), message=msg)


def notify_errors(exceptions_list):
	subject = _("[Important] [ERPNext] Auto Reorder Errors")
	content = (
		_("Dear System Manager,")
		+ "<br>"
		+ _(
			"An error occured for certain Items while creating Material Requests based on Re-order level. Please rectify these issues :"
		)
		+ "<br>"
	)

	for exception in exceptions_list:
		try:
			exception = json.loads(exception)
			error_message = """<div class='small text-muted'>{0}</div><br>""".format(
				_(exception.get("message"))
			)
			content += error_message
		except Exception:
			pass

	content += _("Regards,") + "<br>" + _("Administrator")

	from frappe.email import sendmail_to_system_managers

	sendmail_to_system_managers(subject, content)


