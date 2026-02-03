
import frappe
from frappe.utils import getdate, formatdate
from collections import defaultdict

def execute(filters=None):
    filters = filters or {}
    data = get_data(filters)
    columns = get_columns(filters)
    chart = get_chart_data(filters, data)
    summary = get_report_summary(data)
    return columns, data, None, chart, summary


# --------------------------------------------
# 📊 GET DATA
# --------------------------------------------
def get_data(filters):
    conditions = []
    values = {}

    if filters.get("from_date") and filters.get("to_date"):
        conditions.append("po.transaction_date BETWEEN %(from_date)s AND %(to_date)s")
        values.update({
            "from_date": filters.get("from_date"),
            "to_date": filters.get("to_date")
        })

    if filters.get("month"):
        conditions.append("MONTH(po.schedule_date) = %(month)s")
        values["month"] = filters.get("month")

    if filters.get("owner"):
        conditions.append("po.owner = %(owner)s")
        values["owner"] = filters.get("owner")

    if filters.get("supplier"):
        conditions.append("po.supplier = %(supplier)s")
        values["supplier"] = filters.get("supplier")

    where_clause = " AND ".join(conditions) if conditions else "1=1"

    # Tentukan grouping tergantung advanced metrics
    if filters.get("show_advanced_metrics"):
        group_by = "po.owner, po.supplier, MONTH(po.schedule_date)"
        select_supplier = "po.supplier,"
    else:
        group_by = "po.owner, MONTH(po.schedule_date)"
        select_supplier = "NULL AS supplier,"

    query = f"""
        SELECT 
            po.owner,
            u.full_name AS owner_name,
            {select_supplier}
            MONTH(po.schedule_date) AS month,
            DATE_FORMAT(po.schedule_date, '%%b %%Y') AS month_label,
            SUM(CASE WHEN po.status = 'Draft' THEN po.base_grand_total ELSE 0 END) AS draft,
            SUM(CASE WHEN po.status = 'To Bill' THEN po.base_grand_total ELSE 0 END) AS to_bill,
            SUM(CASE WHEN po.status = 'To Receive' THEN po.base_grand_total ELSE 0 END) AS to_receive,
            SUM(CASE WHEN po.status = 'To Receive and Bill' THEN po.base_grand_total ELSE 0 END) AS to_receive_and_bill,
            SUM(CASE WHEN po.status = 'Completed' THEN po.base_grand_total ELSE 0 END) AS completed,
            SUM(po.base_grand_total) AS total
        FROM `tabPurchase Order` po
        LEFT JOIN `tabUser` u ON po.owner = u.name
        WHERE {where_clause} 
        GROUP BY {group_by}
        ORDER BY po.owner, po.supplier, MONTH(po.schedule_date)
    """

    data = frappe.db.sql(query, values, as_dict=True)

    # Tambahkan link owner
    for d in data:
        d["total"] = sum([
            d.get("draft") or 0,
            d.get("to_bill") or 0,
            d.get("to_receive") or 0,
            d.get("to_receive_and_bill") or 0,
            d.get("completed") or 0
        ])

        link_params = f"owner={d['owner']}"
        if filters.get("show_advanced_metrics") and d.get("supplier"):
            link_params += f"&supplier={d['supplier']}"
        d["owner_link"] = f"/app/purchase-order?{link_params}"

        # Hitung % completion jika advanced
        if filters.get("show_advanced_metrics"):
            total = d.get("total") or 0
            completed = d.get("completed") or 0
            d["percent_completion"] = round((completed / total) * 100, 2) if total else 0

    return data


# --------------------------------------------
# 🧱 GET COLUMNS
# --------------------------------------------
def get_columns(filters):
    columns = [
        {"label": "User", "fieldname": "owner_name", "fieldtype": "Data", "width": 180},
        {"label": "Month (Required By)", "fieldname": "month_label", "fieldtype": "Data", "width": 150},
        {"label": "Draft", "fieldname": "draft", "fieldtype": "Currency", "width": 130},
        {"label": "To Receive", "fieldname": "to_receive", "fieldtype": "Currency", "width": 130},
        {"label": "To Bill", "fieldname": "to_bill", "fieldtype": "Currency", "width": 130},
        {"label": "To Receive & Bill", "fieldname": "to_receive_and_bill", "fieldtype": "Currency", "width": 160},
        {"label": "Completed", "fieldname": "completed", "fieldtype": "Currency", "width": 130},
        {"label": "Total", "fieldname": "total", "fieldtype": "Currency", "width": 140},
    ]

    # Advanced metrics aktif → tambahkan kolom supplier dan % completion
    if filters.get("show_advanced_metrics"):
        columns.insert(2, {
            "label": "Supplier",
            "fieldname": "supplier",
            "fieldtype": "Link",
            "options": "Supplier",
            "width": 180
        })
        columns.append({
            "label": "% Completion",
            "fieldname": "percent_completion",
            "fieldtype": "Percent",
            "width": 120
        })

    return columns


# --------------------------------------------
# 📈 CHART
# --------------------------------------------
from collections import defaultdict
from datetime import datetime

def get_chart_data(filters, data):
    if not data:
        return None

    # --- 1️⃣ Agregasi data per bulan ---
    monthly_summary = defaultdict(lambda: {"completed": 0, "to_bill": 0, "to_receive_and_bill": 0})

    for d in data:
        month = d["month_label"]
        monthly_summary[month]["completed"] += d.get("completed") or 0
        monthly_summary[month]["to_bill"] += d.get("to_bill") or 0
        monthly_summary[month]["to_receive_and_bill"] += d.get("to_receive_and_bill") or 0

    # --- 2️⃣ Urutkan berdasarkan urutan waktu ---
    def parse_month_label(label):
        # Format label: "Oct 2025" atau "Nov 2025"
        return datetime.strptime(label, "%b %Y")

    labels = sorted(monthly_summary.keys(), key=parse_month_label)

    # --- 3️⃣ Geser urutan agar dimulai dari bulan saat ini ---
    current_month = datetime.today().strftime("%b %Y")
    if current_month in labels:
        current_index = labels.index(current_month)
        labels = labels[current_index:] + labels[:current_index]

    # --- 4️⃣ Ambil nilai sesuai label ---
    completed = [monthly_summary[m]["completed"] for m in labels]
    to_bill = [monthly_summary[m]["to_bill"] for m in labels]
    to_receive_and_bill = [monthly_summary[m]["to_receive_and_bill"] for m in labels]

    # --- 5️⃣ Return format chart untuk ERPNext ---
    return {
        "data": {
            "labels": labels,
            "datasets": [
                {"name": "Completed", "values": completed},
                {"name": "To Bill", "values": to_bill},
                {"name": "To Receive & Bill", "values": to_receive_and_bill},
            ],
        },
        "type": "bar",
        "colors": ["#36a2eb", "#ff6384", "#ffcd56"],
        "axisOptions": {"shortenYAxisNumbers": 1},
    }

# --------------------------------------------
# 🧮 SUMMARY
# --------------------------------------------
def get_report_summary(data):
    if not data:
        return []

    total = sum(d.get("total") or 0 for d in data)
    draft = sum(d.get("draft") or 0 for d in data)
    to_receive = sum(d.get("to_receive") or 0 for d in data)
    completed = sum(d.get("completed") or 0 for d in data)
    to_receive_and_bill = sum(d.get("to_receive_and_bill") or 0 for d in data)

    percent_done = round((completed / total) * 100, 2) if total else 0

    return [
		{"value": total, "label": "Total Purchase Value", "datatype": "Currency", "indicator": "blue"},
        {"value": draft, "label": "Draft", "datatype": "Currency", "indicator": "orange"},
        {"value": to_receive, "label": "To Receive", "datatype": "Currency", "indicator": "red"},
        {"value": to_receive_and_bill, "label": "To Receive & Bill", "datatype": "Currency", "indicator": "yellow"},
        {"value": completed, "label": "Completed", "datatype": "Currency", "indicator": "green"},
        {"value": percent_done, "label": "% Completed", "datatype": "Percent", "indicator": "green"},
    ]
