import frappe
import os
from openpyxl import Workbook
from openpyxl.utils import get_column_letter

WAREHOUSES = [
	"STOCK GHW - PTGGS",
	"STOCK GGS - PTGGS",
	"STOCK GRA - PTGGS",
	"STOCK GHTM - PTGGS",
	"STOCK GHL - PTGGS",
	"STOCK GHDS - PTGGS",
	"STOCK GHI - PTGGS",
	"STOCK GHM - PTGGS",
	"STOCK GHTI - PTGGS",
	"STOCK GHPD - PTGGS",
	"STOCK GHKR - PTGGS",
	"STOCK GHTU - PTGGS",
	"STOCK GHSR - PTGGS",
	"STOCK GHGI - PTGGS",
	"STOCK GHAN - PTGGS",
]


@frappe.whitelist()
def get_empty_stock():
	result = []

	for wh in WAREHOUSES:
		items = frappe.db.sql("""
			SELECT
				b.item_code,
				i.item_name
			FROM `tabBin` b
			INNER JOIN `tabItem` i ON i.name = b.item_code
			WHERE
				b.warehouse = %s
				AND IFNULL(b.actual_qty, 0) = 0
				AND i.disabled = 0
			ORDER BY b.item_code
		""", wh, as_dict=True)

		result.append({
			"warehouse": wh,
			"total": len(items),
			"items": items
		})

	return result


@frappe.whitelist()
def export_empty_stock_excel(warehouse):
	items = frappe.db.sql("""
		SELECT
			b.item_code,
			i.item_name
		FROM `tabBin` b
		INNER JOIN `tabItem` i ON i.name = b.item_code
		WHERE
			b.warehouse = %s
			AND IFNULL(b.actual_qty, 0) = 0
			AND i.disabled = 0
		ORDER BY b.item_code
	""", warehouse, as_dict=True)

	wb = Workbook()
	ws = wb.active
	ws.title = "Empty Stock"

	ws.append(["Warehouse", warehouse])
	ws.append([])
	ws.append(["Item Code", "Item Name"])

	for row in items:
		ws.append([row.item_code, row.item_name])

	filename = f"Empty_Stock_{frappe.scrub(warehouse)}.xlsx"
	filepath = os.path.join(frappe.get_site_path("public", "files"), filename)
	wb.save(filepath)

	return f"/files/{filename}"


@frappe.whitelist()
def export_all_empty_stock_excel():
	wb = Workbook()
	first_sheet = True

	for wh in WAREHOUSES:
		items = frappe.db.sql("""
			SELECT
				b.item_code,
				i.item_name
			FROM `tabBin` b
			INNER JOIN `tabItem` i ON i.name = b.item_code
			WHERE
				b.warehouse = %s
				AND IFNULL(b.actual_qty, 0) = 0
				AND i.disabled = 0
			ORDER BY b.item_code
		""", wh, as_dict=True)

		if first_sheet:
			ws = wb.active
			first_sheet = False
		else:
			ws = wb.create_sheet()

		ws.title = wh[:31]  # batas Excel

		ws.append(["Warehouse", wh])
		ws.append([])
		ws.append(["Item Code", "Item Name"])

		for row in items:
			ws.append([row.item_code, row.item_name])

		# auto width (rapih)
		for col in range(1, 3):
			ws.column_dimensions[get_column_letter(col)].width = 28

	filename = "Empty_Stock_ALL_Warehouses.xlsx"
	filepath = os.path.join(frappe.get_site_path("public", "files"), filename)
	wb.save(filepath)

	return f"/files/{filename}"
