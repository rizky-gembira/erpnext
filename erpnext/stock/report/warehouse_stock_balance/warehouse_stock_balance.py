from typing import Any, TypedDict
import frappe
from frappe import _
from frappe.query_builder.functions import Sum


class StockBalanceFilter(TypedDict):
	company: str | None
	group_by_area: int | None
	show_disabled_warehouses: int | None
	from_date: str | None
	to_date: str | None


WAREHOUSE_MAP = {
	"GUDANG DC IPILO - PTGGS": "GTO",
	"GUDANG SURABAYA - PTGGS": "SBY",
	"GUDANG DC MANADO - PTGGS": "MDO",
	"GUDANG DC MAKASSAR - PTGGS": "MKS",
	"TOKO GGS - PTGGS": "GGS",
	"TOKO GRA - PTGGS": "GRA",
	"TOKO GHW - PTGGS": "GHW",
	"TOKO GHL - PTGGS": "GHL",
	"TOKO GHM - PTGGS": "GHM",
	"TOKO GHTM - PTGGS": "GHTM",
	"TOKO GHTI - PTGGS": "GHTI",
	"TOKO GHI - PTGGS": "GHI",
	"TOKO GHDS - PTGGS": "GHDS",
	"TOKO GHKR - PTGGS": "GHKR",
	"TOKO GHPD - PTGGS": "GHPD",
	"TOKO GHTU - PTGGS": "GHTU",
	"TOKO GHSR - PTGGS": "GHSR",
	"TOKO GHGI - PTGGS": "GHGI",
	"TOKO GHAN - PTGGS": "GHAN",
}


# =========================================================
# MAIN EXECUTION
# =========================================================
def execute(filters=None):
	filters = frappe._dict(filters or {})

	columns = get_columns(filters)
	data = get_data(filters)
	chart = get_chart_data(filters, data)

	return columns, data, None, chart


# =========================================================
# BIN BALANCES (ONLY PARENT)
# =========================================================
def get_bin_balances(filters):
	from frappe.query_builder import DocType

	Bin = DocType("Bin")
	Warehouse = DocType("Warehouse")

	query = (
		frappe.qb.from_(Bin)
		.inner_join(Warehouse)
		.on(Bin.warehouse == Warehouse.name)
		.select(
			Warehouse.name.as_("warehouse"),
			Warehouse.custom_area.as_("area"),
			Sum(Bin.stock_value).as_("stock_value")
		)
		.where(Warehouse.is_group == 0)
	)

	if filters.get("company"):
		query = query.where(Warehouse.company == filters.company)

	query = query.groupby(Warehouse.name)
	data = query.run(as_dict=True)

	return {d["warehouse"]: d for d in data}


def get_warehouses(filters):
	conditions = {"is_group": 1}
	if filters.get("company"):
		conditions["company"] = filters.company
	if not filters.get("show_disabled_warehouses"):
		conditions["disabled"] = 0

	return frappe.get_all(
		"Warehouse",
		fields=["name", "parent_warehouse", "is_group", "disabled", "custom_area"],
		filters=conditions,
		order_by="lft",
	)


def get_all_child_warehouses(parent_name):
	all_wh = frappe.get_all("Warehouse", fields=["name", "parent_warehouse"])
	children = []

	def collect_children(parent):
		for wh in all_wh:
			if wh.parent_warehouse == parent:
				children.append(wh.name)
				collect_children(wh.name)

	collect_children(parent_name)
	return children


# =========================================================
# DATA BUILDER
# =========================================================
def get_data(filters):
	group_by_area = filters.get("group_by_area")
	balances = get_bin_balances(filters)
	parent_warehouses = get_warehouses(filters)

	target_areas = ["MANADO", "GORONTALO", "MAKASSAR", "SURABAYA"]

	if group_by_area:
		# 🔹 Mode ringkasan area
		area_summary = {area: 0 for area in target_areas}

		all_wh = frappe.get_all("Warehouse", fields=["name", "parent_warehouse", "custom_area"])

		for wh in all_wh:
			if wh.name == "All Warehouse":
				continue  # ❌ skip total parent

			area = (wh.custom_area or "").upper().strip()
			if area in target_areas:
				area_summary[area] += balances.get(wh.name, {}).get("stock_value", 0)

		data = []
		for area in target_areas:
			data.append({
				"custom_area": area,
				"stock_value": area_summary.get(area, 0),
			})
		return data

	# 🔹 Mode parent warehouse saja
	data = []
	for wh in parent_warehouses:
		if wh.name == "All Warehouse":
			continue  # ❌ skip total parent

		child_names = get_all_child_warehouses(wh.name)
		total_value = sum(balances.get(c, {}).get("stock_value", 0) for c in child_names)
		total_value += balances.get(wh.name, {}).get("stock_value", 0) or 0

		if total_value <= 0:
			continue

		data.append({
			"name": wh.name,
			"short_name": WAREHOUSE_MAP.get(wh.name, wh.name),
			"stock_value": total_value,
			"custom_area": wh.custom_area,
		})

	return data

# =========================================================
# STOCK TREND (PER TANGGAL)
# =========================================================
def get_sle_trend(filters):
	if not filters.get("from_date") or not filters.get("to_date"):
		return []

	sle = frappe.qb.DocType("Stock Ledger Entry")
	query = (
		frappe.qb.from_(sle)
		.select(sle.posting_date, Sum(sle.stock_value_difference).as_("daily_change"))
		.where(
			(sle.posting_date >= filters.from_date)
			& (sle.posting_date <= filters.to_date)
			& (sle.docstatus < 2)
			& (sle.is_cancelled == 0)
		)
		.groupby(sle.posting_date)
		.orderby(sle.posting_date)
	)

	if filters.company:
		query = query.where(sle.company == filters.company)

	return query.run(as_dict=True)


# =========================================================
# CHART GENERATOR
# =========================================================
def format_currency_full(value):
	"""Format angka jadi currency penuh tanpa desimal."""
	try:
		return f"{int(round(value)):,.0f}"
	except Exception:
		return value


def get_chart_data(filters, data):
	if not data:
		return None

	group_by_area = filters.get("group_by_area")

	# Filter ulang untuk pastikan "All Warehouse" tidak ikut ke chart
	data = [d for d in data if d.get("short_name") != "All Warehouse" and d.get("custom_area") != "All Warehouse"]

	if group_by_area:
		bar_labels = [d["custom_area"] for d in data]
	else:
		bar_labels = [d["short_name"] for d in data]

	bar_values = [float(d["stock_value"] or 0) for d in data]

	# Trend (line)
	trend_data = get_sle_trend(filters)
	line_labels = [d["posting_date"].strftime("%Y-%m-%d") for d in trend_data]
	line_values = [float(d["daily_change"] or 0) for d in trend_data]

	labels = bar_labels if bar_labels else line_labels

	def clean_values(values):
		return [int(round(v)) for v in values]

	return {
		"data": {
			"labels": labels,
			"datasets": [
				{
					"name": "Current Stock (Parent/Area)",
					"values": clean_values(bar_values),
				},
				{
					"name": "Stock Movement Trend",
					"values": clean_values(line_values),
					"chartType": "line",
				},
			],
		},
		"type": "bar",
		"height": 340,
		"colors": ["#4472C4", "#ED7D31"],
	}
# =========================================================
# COLUMNS
# =========================================================
def get_columns(filters):
	if filters.get("group_by_area"):
		return [
			{"label": _("Area"), "fieldname": "custom_area", "fieldtype": "Data", "width": 200},
			{"label": _("Stock Value"), "fieldname": "stock_value", "fieldtype": "Currency", "width": 180},
		]
	else:
		return [
			{"label": _("Warehouse"), "fieldname": "short_name", "fieldtype": "Data", "width": 100},
			{"label": _("Full Name"), "fieldname": "name", "fieldtype": "Link", "options": "Warehouse", "width": 250},
			{"label": _("Stock Value (Including Children)"), "fieldname": "stock_value", "fieldtype": "Currency", "width": 150},
			# {"label": _("Area"), "fieldname": "custom_area", "fieldtype": "Data", "width": 150},
		]
