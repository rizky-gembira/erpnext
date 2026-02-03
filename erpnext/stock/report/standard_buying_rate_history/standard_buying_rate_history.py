import frappe
from frappe.utils import fmt_money, getdate, flt
import io
import re
from datetime import datetime
try:
    import openpyxl
    from openpyxl.utils import get_column_letter
except Exception:
    openpyxl = None

def is_belum_atau_baru(status):
    return ("Belum" in status) or ("Baru" in status)
def execute(filters=None):
    if not filters:
        filters = {}

    # Jika centang history_bulanan → pakai script bulanan
    if filters.get("history_bulanan"):
        return get_monthly_history(filters)

    elif filters.get("harga_jual"):
        allowed_users = ["ronny.nba@gmail.com", "ronny", "Administrator"]
        if frappe.session.user not in allowed_users:
            frappe.throw("Kepo!! Report ini hanya untuk level Dewa.")
        return get_harga_jual(filters)

    elif filters.get("tim_pricing"):
        allowed_users = ["ronny.nba@gmail.com", "ronny", "casandralodenz@gmail.com", "indriyanihiola@gmail.com", "Administrator"]
        if frappe.session.user not in allowed_users:
            frappe.throw("Kepo!! Report ini hanya untuk level Dewa.")
        
        

        # Ambil hasil tim_pricing
        columns, data = get_tim_pricing(filters)

        # Kalau juga centang harga_naik_belum_berubah → filter hasil
        # Kalau juga centang harga_naik_belum_berubah → filter hasil
        if filters.get("harga_naik_belum_berubah"):
            filtered_data = []
            for row in data:
                if (row.get("delta_beli_value_raw") or 0) > 0:  # harga beli naik
                    status_umum = row.get("status_umum") or ""
                    status_langganan = row.get("status_langganan") or ""
                    status_grosir = row.get("status_grosir") or ""

                    if is_belum_atau_baru(status_umum) and is_belum_atau_baru(status_langganan) and is_belum_atau_baru(status_grosir):
                        filtered_data.append(row)

            data = sorted(filtered_data, key=lambda r: r.get("delta_beli_percent_raw") or 0, reverse=True)
        

        return columns, data

    else:
        return get_detail_history(filters)

# ============================================================
# 1) Fungsi report detail (script existing kamu, tidak diubah)
# ============================================================
def get_detail_history(filters):
    columns = [
        {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item"},
        {"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data"},
        {"label": "UOM", "fieldname": "uom", "fieldtype": "Data"},
        
        {"label": "Harga Beli Sblm PPN", "fieldname": "harga_beli_saat_ini", "fieldtype": "Currency"},
        {"label": "Harga Beli + PPN 11%", "fieldname": "harga_beli_plus_ppn", "fieldtype": "Currency"},
        {"label": "Harga Beli Sebelumnya", "fieldname": "harga_beli_sebelumnya", "fieldtype": "Currency"},
        {"label": "Delta Beli (Value)", "fieldname": "delta_beli_value", "fieldtype": "Data"},
        {"label": "Delta Beli (%)", "fieldname": "delta_beli_percent", "fieldtype": "Data"},
        {"label": "Tgl Beli Terakhir", "fieldname": "tgl_beli_terakhir", "fieldtype": "Date"},


        # {"label": "Umum", "fieldname": "harga_jual_umum", "fieldtype": "Data"},
        # {"label": "Tgl Berubah", "fieldname": "tgl_jual_umum", "fieldtype": "Date"},
        {"label": "Harga Umum", "fieldname": "status_umum", "fieldtype": "Data"},

        # {"label": "Langganan", "fieldname": "harga_jual_langganan", "fieldtype": "Data"},
        # {"label": "Tgl Berubah", "fieldname": "tgl_jual_langganan", "fieldtype": "Date"},
        {"label": "Harga Langganan", "fieldname": "status_langganan", "fieldtype": "Data"},

        # {"label": "Grosir", "fieldname": "harga_jual_grosir", "fieldtype": "Data"},
        # {"label": "Tgl Berubah", "fieldname": "tgl_jual_grosir", "fieldtype": "Date"},
        {"label": "Harga Grosir", "fieldname": "status_grosir", "fieldtype": "Data"},
    ]

    data = []

    # filter tanggal untuk harga beli
    conditions = {"buying": 1}
    if filters.get("from_date") and filters.get("to_date"):
        conditions["valid_from"] = ["between", [filters["from_date"], filters["to_date"]]]
    elif filters.get("from_date"):
        conditions["valid_from"] = [">=", filters["from_date"]]
    elif filters.get("to_date"):
        conditions["valid_from"] = ["<=", filters["to_date"]]

    # ambil harga beli
    buy_prices = frappe.get_all(
        "Item Price",
        filters=conditions,
        fields=["name", "item_code", "item_name", "uom", "price_list_rate", "valid_from", "prev_rate"],
        order_by="item_code asc, valid_from desc"
    )

    # kelompokkan per item_code + uom
    grouped = {}
    for bp in buy_prices:
        key = (bp.item_code, bp.uom)
        grouped.setdefault(key, []).append(bp)

    # proses per group
    for key, prices in grouped.items():
        current = prices[0]
        previous = prices[1] if len(prices) > 1 else None

        # ============================
        # Harga beli sebelumnya
        # ============================
        harga_beli_sebelumnya = 0
        if getattr(current, "prev_rate", None) and current.prev_rate > 0:
            harga_beli_sebelumnya = current.prev_rate
        else:
            history = frappe.get_all(
                "Item Price History",
                filters={
                    "parent": current.name,
                    "valid_from": ["<", current.valid_from]
                },
                fields=["price_list_rate", "valid_from"],
                order_by="valid_from desc",
                limit=1
            )
            if history:
                harga_beli_sebelumnya = history[0].price_list_rate
            elif previous:
                harga_beli_sebelumnya = previous.price_list_rate

        # ============================
        # Hitung delta & format
        # ============================
        delta_value = current.price_list_rate - (harga_beli_sebelumnya or 0)
        delta_percent = None
        if harga_beli_sebelumnya:
            try:
                delta_percent = (delta_value / harga_beli_sebelumnya) * 100
            except Exception:
                delta_percent = None

        if delta_value > 0:
            delta_value_display = f'<span style="color: red; font-weight: 600;">▲ {fmt_money(delta_value, 2)}</span>'
            delta_percent_display = f'<span style="color: red; font-weight: 600;">▲ {delta_percent:.2f}%</span>' if delta_percent is not None else "–"
        elif delta_value < 0:
            delta_value_display = f'<span style="color: green; font-weight: 600;">▼ {fmt_money(abs(delta_value), 2)}</span>'
            delta_percent_display = f'<span style="color: green; font-weight: 600;">▼ {delta_percent:.2f}%</span>' if delta_percent is not None else "–"
        else:
            delta_value_display = "–"
            delta_percent_display = "–"

        # ============================
        # Row dasar
        # ============================
        row = {
            "item_code": current.item_code,
            "item_name": current.item_name,
            "uom": current.uom,
            "tgl_beli_terakhir": current.valid_from,
            "harga_beli_saat_ini": current.price_list_rate,
            "harga_beli_plus_ppn": (current.price_list_rate * 1.11) if current.price_list_rate else 0,
            "harga_beli_sebelumnya": harga_beli_sebelumnya,
            "delta_beli_value": delta_value_display,
            "delta_beli_percent": delta_percent_display,
        }

        # ============================
        # Harga jual
        # ============================
        for pl in ["Umum Gorontalo", "Langganan Gorontalo", "Grosir Gorontalo"]:
            selling_list = frappe.get_all(
                "Item Price",
                filters={
                    "item_code": current.item_code,
                    "price_list": pl,
                    "selling": 1
                },
                fields=["price_list_rate", "valid_from", "uom"],
                order_by="valid_from desc",
                limit=10
            )

            key_prefix = pl.split()[0].lower()
            row[f"harga_jual_{key_prefix}"] = None
            row[f"tgl_jual_{key_prefix}"] = None
            row[f"status_{key_prefix}"] = None

            if selling_list:
                same_uom = next((s for s in selling_list if s.uom == current.uom), None)
                if same_uom:
                    row[f"harga_jual_{key_prefix}"] = fmt_money(same_uom.price_list_rate, 2)
                    row[f"tgl_jual_{key_prefix}"] = same_uom.valid_from
                    if same_uom.valid_from and current.valid_from and getdate(same_uom.valid_from) >= getdate(current.valid_from):
                        row[f"status_{key_prefix}"] = "✅ Sudah ikut berubah"
                    else:
                        row[f"status_{key_prefix}"] = "❌ Belum berubah"
                else:
                    diff_after_buy = next(
                        (s for s in selling_list if s.valid_from and current.valid_from and getdate(s.valid_from) >= getdate(current.valid_from)),
                        None
                    )
                    if diff_after_buy:
                        row[f"harga_jual_{key_prefix}"] = f"{fmt_money(diff_after_buy.price_list_rate, 2)} ({diff_after_buy.uom})"
                        row[f"tgl_jual_{key_prefix}"] = diff_after_buy.valid_from
                        row[f"status_{key_prefix}"] = "Berubah Beda UOM"
                    else:
                        row[f"status_{key_prefix}"] = "❌ Belum berubah"
            else:
                row[f"harga_jual_{key_prefix}"] = None
                row[f"tgl_jual_{key_prefix}"] = None
                row[f"status_{key_prefix}"] = '<span style="color: blue; font-weight: 600;">Barang Baru</span>'
        


        data.append(row)

    return columns, data


def get_harga_jual(filters):
    columns = [
        {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item"},
        {"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data"},
        {"label": "UOM", "fieldname": "uom", "fieldtype": "Data"},
        
        {"label": "Harga Beli Saat Ini", "fieldname": "harga_beli_saat_ini", "fieldtype": "Currency"},
        {"label": "Harga Beli + PPN 11%", "fieldname": "harga_beli_plus_ppn", "fieldtype": "Currency"},
        {"label": "Harga Beli Sebelumnya", "fieldname": "harga_beli_sebelumnya", "fieldtype": "Currency"},
        {"label": "Delta Beli (Value)", "fieldname": "delta_beli_value", "fieldtype": "Data"},
        {"label": "Delta Beli (%)", "fieldname": "delta_beli_percent", "fieldtype": "Data"},
        {"label": "Tgl Beli Terakhir", "fieldname": "tgl_beli_terakhir", "fieldtype": "Date"},

        {"label": "Delta Grosir (Value)", "fieldname": "delta_grosir_value", "fieldtype": "Data"},
        {"label": "Delta Grosir (%)", "fieldname": "delta_grosir_percent", "fieldtype": "Data"},
        
        {"label": "Grosir", "fieldname": "harga_jual_grosir", "fieldtype": "Currency"},
        {"label": "Status", "fieldname": "status_grosir", "fieldtype": "Data"},
        {"label": "Tgl Berubah", "fieldname": "tgl_jual_grosir", "fieldtype": "Date"},

        {"label": "Umum", "fieldname": "harga_jual_umum", "fieldtype": "Currency"},
        # {"label": "Tgl Berubah", "fieldname": "tgl_jual_umum", "fieldtype": "Date"},
        {"label": "Status", "fieldname": "status_umum", "fieldtype": "Data"},

        {"label": "Langganan", "fieldname": "harga_jual_langganan", "fieldtype": "Currency"},
        # {"label": "Tgl Berubah", "fieldname": "tgl_jual_langganan", "fieldtype": "Date"},
        {"label": "Status", "fieldname": "status_langganan", "fieldtype": "Data"},

        

        
    ]

    data = []

    # filter tanggal untuk harga beli
    conditions = {"buying": 1}
    if filters.get("from_date") and filters.get("to_date"):
        conditions["valid_from"] = ["between", [filters["from_date"], filters["to_date"]]]
    elif filters.get("from_date"):
        conditions["valid_from"] = [">=", filters["from_date"]]
    elif filters.get("to_date"):
        conditions["valid_from"] = ["<=", filters["to_date"]]

    # ambil harga beli
    buy_prices = frappe.get_all(
        "Item Price",
        filters=conditions,
        fields=["name", "item_code", "item_name", "uom", "price_list_rate", "valid_from", "prev_rate"],
        order_by="item_code asc, valid_from desc"
    )

    # kelompokkan per item_code + uom
    grouped = {}
    for bp in buy_prices:
        key = (bp.item_code, bp.uom)
        grouped.setdefault(key, []).append(bp)

    # proses per group
    for key, prices in grouped.items():
        current = prices[0]
        previous = prices[1] if len(prices) > 1 else None

        # ============================
        # Harga beli sebelumnya
        # ============================
        harga_beli_sebelumnya = 0
        if getattr(current, "prev_rate", None) and current.prev_rate > 0:
            harga_beli_sebelumnya = current.prev_rate
        else:
            history = frappe.get_all(
                "Item Price History",
                filters={
                    "parent": current.name,
                    "valid_from": ["<", current.valid_from]
                },
                fields=["price_list_rate", "valid_from"],
                order_by="valid_from desc",
                limit=1
            )
            if history:
                harga_beli_sebelumnya = history[0].price_list_rate
            elif previous:
                harga_beli_sebelumnya = previous.price_list_rate

        # ============================
        # Hitung delta & format
        # ============================
        delta_value = current.price_list_rate - (harga_beli_sebelumnya or 0)
        delta_percent = None
        if harga_beli_sebelumnya:
            try:
                delta_percent = (delta_value / harga_beli_sebelumnya) * 100
            except Exception:
                delta_percent = None

        if delta_value > 0:
            delta_value_display = f'<span style="color: red; font-weight: 600;">▲ {fmt_money(delta_value, 2)}</span>'
            delta_percent_display = f'<span style="color: red; font-weight: 600;">▲ {delta_percent:.2f}%</span>' if delta_percent is not None else "–"
        elif delta_value < 0:
            delta_value_display = f'<span style="color: green; font-weight: 600;">▼ {fmt_money(abs(delta_value), 2)}</span>'
            delta_percent_display = f'<span style="color: green; font-weight: 600;">▼ {delta_percent:.2f}%</span>' if delta_percent is not None else "–"
        else:
            delta_value_display = "–"
            delta_percent_display = "–"

        # ============================
        # Row dasar
        # ============================
        row = {
            "item_code": current.item_code,
            "item_name": current.item_name,
            "uom": current.uom,
            "tgl_beli_terakhir": current.valid_from,
            "harga_beli_saat_ini": current.price_list_rate,
            "harga_beli_plus_ppn": (current.price_list_rate * 1.11) if current.price_list_rate else 0,
            "harga_beli_sebelumnya": harga_beli_sebelumnya,
            "delta_beli_value": delta_value_display,
            "delta_beli_percent": delta_percent_display,
        }

        # ============================
        # Harga jual
        # ============================
        for pl in ["Umum Gorontalo", "Langganan Gorontalo", "Grosir Gorontalo"]:
            selling_list = frappe.get_all(
                "Item Price",
                filters={
                    "item_code": current.item_code,
                    "price_list": pl,
                    "selling": 1
                },
                fields=["price_list_rate", "valid_from", "uom"],
                order_by="valid_from desc",
                limit=10
            )

            key_prefix = pl.split()[0].lower()
            row[f"harga_jual_{key_prefix}"] = None
            row[f"tgl_jual_{key_prefix}"] = None
            row[f"status_{key_prefix}"] = None

            if selling_list:
                same_uom = next((s for s in selling_list if s.uom == current.uom), None)
                if same_uom:
                    row[f"harga_jual_{key_prefix}"] = fmt_money(same_uom.price_list_rate, 2)
                    row[f"tgl_jual_{key_prefix}"] = same_uom.valid_from
                    if same_uom.valid_from and current.valid_from and getdate(same_uom.valid_from) >= getdate(current.valid_from):
                        row[f"status_{key_prefix}"] = "✅ Sudah ikut berubah"
                    else:
                        row[f"status_{key_prefix}"] = "❌ Belum berubah"
                else:
                    diff_after_buy = next(
                        (s for s in selling_list if s.valid_from and current.valid_from and getdate(s.valid_from) >= getdate(current.valid_from)),
                        None
                    )
                    if diff_after_buy:
                        row[f"harga_jual_{key_prefix}"] = f"{fmt_money(diff_after_buy.price_list_rate, 2)} ({diff_after_buy.uom})"
                        row[f"tgl_jual_{key_prefix}"] = diff_after_buy.valid_from
                        row[f"status_{key_prefix}"] = "Berubah Beda UOM"
                    else:
                        row[f"status_{key_prefix}"] = "❌ Belum berubah"
            else:
                row[f"harga_jual_{key_prefix}"] = None
                row[f"tgl_jual_{key_prefix}"] = None
                row[f"status_{key_prefix}"] = '<span style="color: blue; font-weight: 600;">Barang Baru</span>'

        # ============================
        # Delta Grosir terhadap harga beli
        # ============================
        harga_grosir = row.get("harga_jual_grosir")
        if harga_grosir and current.price_list_rate:
            try:
                harga_grosir_val = same_uom.price_list_rate  # langsung dari Item Price
                delta_grosir_value = harga_grosir_val - current.price_list_rate
                delta_grosir_percent = (delta_grosir_value / current.price_list_rate) * 100 if current.price_list_rate else 0

            except Exception:
                delta_grosir_value = 0
                delta_grosir_percent = 0
        else:
            delta_grosir_value = 0
            delta_grosir_percent = 0

        if delta_grosir_value > 0:
            delta_grosir_value_display = f'<span style="color: red; font-weight: 600;">▲ {fmt_money(delta_grosir_value, 2)}</span>'
            delta_grosir_percent_display = f'<span style="color: red; font-weight: 600;">▲ {delta_grosir_percent:.2f}%</span>'
        elif delta_grosir_value < 0:
            delta_grosir_value_display = f'<span style="color: green; font-weight: 600;">▼ {fmt_money(abs(delta_grosir_value), 2)}</span>'
            delta_grosir_percent_display = f'<span style="color: green; font-weight: 600;">▼ {delta_grosir_percent:.2f}%</span>'
        else:
            delta_grosir_value_display = "–"
            delta_grosir_percent_display = "–"

        row["delta_grosir_value"] = delta_grosir_value_display
        row["delta_grosir_percent"] = delta_grosir_percent_display        


        data.append(row)

    return columns, data


# ============================================================
# 2) Fungsi report bulanan (script bulanan kamu, tidak diubah)
# ============================================================
def get_monthly_history(filters):
    fiscal_year = filters.get("fiscal_year")
    item_code = filters.get("item_code")
    party = filters.get("party")
    show_selling_prices = filters.get("show_selling_prices", 0)

    values = {"yr": int(fiscal_year)}
    query = f"""
        WITH monthly AS (
            SELECT
                ip.item_code,
                ip.item_name,
                ip.price_list,
                COALESCE(ip.customer, ip.supplier) AS party,
                h.price_list_rate,
                h.valid_from,
                YEAR(h.valid_from) AS yr,
                MONTH(h.valid_from) AS m,
                ROW_NUMBER() OVER (
                    PARTITION BY ip.item_code, ip.price_list, COALESCE(ip.customer, ip.supplier), YEAR(h.valid_from), MONTH(h.valid_from)
                    ORDER BY h.valid_from DESC
                ) AS rn_month
            FROM `tabItem Price` ip
            INNER JOIN `tabItem Price History` h
                ON h.parent = ip.name
            WHERE 1=1
                AND YEAR(h.valid_from) = %(yr)s
                AND ip.price_list = 'Standard Buying'
                {f"AND ip.item_code = %(item_code)s" if item_code else ""}
                {f"AND (ip.customer = %(party)s OR ip.supplier = %(party)s)" if party else ""}
        ),
        monthly_last AS (
            SELECT item_code, item_name, price_list, party, price_list_rate, valid_from, yr, m
            FROM monthly
            WHERE rn_month = 1
        ),
        numbered AS (
            SELECT ml.*,
                ROW_NUMBER() OVER (PARTITION BY item_code, price_list, party ORDER BY yr DESC, m DESC) AS rn_all
            FROM monthly_last ml
        )
        SELECT
            item_code,
            item_name,
            price_list,
            party,
            MAX(CASE WHEN rn_all = 1 THEN price_list_rate END) AS current_rate,
            MAX(CASE WHEN rn_all = 2 THEN price_list_rate END) AS previous_rate,
            MAX(CASE WHEN m = 1 THEN price_list_rate END) AS jan,
            MAX(CASE WHEN m = 2 THEN price_list_rate END) AS feb,
            MAX(CASE WHEN m = 3 THEN price_list_rate END) AS mar,
            MAX(CASE WHEN m = 4 THEN price_list_rate END) AS apr,
            MAX(CASE WHEN m = 5 THEN price_list_rate END) AS may,
            MAX(CASE WHEN m = 6 THEN price_list_rate END) AS jun,
            MAX(CASE WHEN m = 7 THEN price_list_rate END) AS jul,
            MAX(CASE WHEN m = 8 THEN price_list_rate END) AS aug,
            MAX(CASE WHEN m = 9 THEN price_list_rate END) AS sep,
            MAX(CASE WHEN m = 10 THEN price_list_rate END) AS oct,
            MAX(CASE WHEN m = 11 THEN price_list_rate END) AS nov,
            MAX(CASE WHEN m = 12 THEN price_list_rate END) AS `dec_`,
            GROUP_CONCAT(
                CONCAT(DATE_FORMAT(valid_from, '%%Y-%%m-%%d'), ': ', FORMAT(price_list_rate, 2))
                ORDER BY yr DESC, m DESC
                SEPARATOR ' → '
            ) AS history_raw,
            MAX(CASE WHEN rn_all = 1 THEN valid_from END) AS last_updated
        FROM numbered
        GROUP BY item_code, item_name, price_list, party
        ORDER BY item_code, price_list, party
    """

    if item_code:
        values["item_code"] = item_code
    if party:
        values["party"] = party

    rows = frappe.db.sql(query, values, as_dict=True)
    data = []

    for r in rows:
        current = flt(r.get("current_rate") or 0)
        previous = flt(r.get("previous_rate") or 0)

        if not previous:
            prev_rate_row = frappe.db.sql("""
                SELECT prev_rate FROM `tabItem Price`
                WHERE item_code = %s AND price_list = 'Standard Buying'
                LIMIT 1
            """, r["item_code"], as_dict=True)
            if prev_rate_row and prev_rate_row[0].get("prev_rate") is not None:
                previous = flt(prev_rate_row[0]["prev_rate"])

        delta = current - previous
        delta_pct = None
        if previous:
            try:
                delta_pct = (delta / previous) * 100
            except ZeroDivisionError:
                delta_pct = None

        delta_value = f"{delta:+,.2f}"
        delta_percent = f"{delta_pct:+.1f}%" if delta_pct is not None else "-"

        last_updated = ""
        if r.get("last_updated"):
            lu = r["last_updated"]
            if hasattr(lu, "strftime"):
                last_updated = lu.strftime("%Y-%m-%d")
            else:
                last_updated = str(lu).split(" ")[0]

        info_harga_jual = "-" if show_selling_prices else "-"

        
        default_supplier_row = frappe.db.get_all(
            "Item Default",
            filters={"parent": r["item_code"]},
            fields=["default_supplier"],
            limit=1
        )
        default_supplier = default_supplier_row[0].get("default_supplier") if default_supplier_row else "-"


        data.append({
            "Item Code": r.get("item_code"),
            "Item Name": r.get("item_name"),
            "Price List": r.get("price_list"),
            "Party": r.get("party") or "-",
            "Supplier": default_supplier,
            "Current Rate": current,
            "Previous Rate": previous if previous else None,
            "Delta Value": delta_value,
            "Delta (%)": delta_percent,
            "Jan": flt(r.get("jan") or 0),
            "Feb": flt(r.get("feb") or 0),
            "Mar": flt(r.get("mar") or 0),
            "Apr": flt(r.get("apr") or 0),
            "May": flt(r.get("may") or 0),
            "Jun": flt(r.get("jun") or 0),
            "Jul": flt(r.get("jul") or 0),
            "Aug": flt(r.get("aug") or 0),
            "Sep": flt(r.get("sep") or 0),
            "Oct": flt(r.get("oct") or 0),
            "Nov": flt(r.get("nov") or 0),
            "Dec": flt(r.get("dec_") or 0),
            "History Snapshot": r.get("history_raw") or "-",
            "Last Updated": last_updated,
            "Info Harga Jual": info_harga_jual,
        })

    columns = [
        {"fieldname": "Item Code", "label": "Item Code", "fieldtype": "Data", "width": 120},
        {"fieldname": "Item Name", "label": "Item Name", "fieldtype": "Data", "width": 300},
        {"fieldname": "Price List", "label": "Price List", "fieldtype": "Data", "width": 120},
        {"fieldname": "Supplier", "label": "Supplier", "fieldtype": "Data", "width": 150},
        {"fieldname": "Current Rate", "label": "Current Rate", "fieldtype": "Currency", "width": 120},
        {"fieldname": "Previous Rate", "label": "Previous Rate", "fieldtype": "Currency", "width": 120},
        {"fieldname": "Delta Value", "label": "Delta Value", "fieldtype": "Data", "width": 120},
        {"fieldname": "Delta (%)", "label": "Delta (%)", "fieldtype": "Data", "width": 100},
        {"fieldname": "Jan", "label": "Jan", "fieldtype": "Currency", "width": 90},
        {"fieldname": "Feb", "label": "Feb", "fieldtype": "Currency", "width": 90},
        {"fieldname": "Mar", "label": "Mar", "fieldtype": "Currency", "width": 90},
        {"fieldname": "Apr", "label": "Apr", "fieldtype": "Currency", "width": 90},
        {"fieldname": "May", "label": "May", "fieldtype": "Currency", "width": 90},
        {"fieldname": "Jun", "label": "Jun", "fieldtype": "Currency", "width": 90},
        {"fieldname": "Jul", "label": "Jul", "fieldtype": "Currency", "width": 90},
        {"fieldname": "Aug", "label": "Aug", "fieldtype": "Currency", "width": 90},
        {"fieldname": "Sep", "label": "Sep", "fieldtype": "Currency", "width": 90},
        {"fieldname": "Oct", "label": "Oct", "fieldtype": "Currency", "width": 90},
        {"fieldname": "Nov", "label": "Nov", "fieldtype": "Currency", "width": 90},
        {"fieldname": "Dec", "label": "Dec", "fieldtype": "Currency", "width": 90},
        {"fieldname": "History Snapshot", "label": "History (bulanan)", "fieldtype": "Data", "width": 300},
        {"fieldname": "Last Updated", "label": "Last Updated", "fieldtype": "Date", "width": 140},
    ]

    return columns, data

import frappe
from frappe.utils import fmt_money, getdate

def get_tim_pricing(filters):
    columns = [
        {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item"},
        {"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data"},
        {"label": "UOM", "fieldname": "uom", "fieldtype": "Data"},
        {"label": "Tgl Beli Terakhir", "fieldname": "tgl_beli_terakhir", "fieldtype": "Date"},

        {"label": "Harga Beli Sebelumnya", "fieldname": "harga_beli_sebelumnya", "fieldtype": "Currency"},
        {"label": "Harga Beli Saat Ini", "fieldname": "harga_beli_saat_ini", "fieldtype": "Currency"},
        {"label": "Harga Beli + PPN 11%", "fieldname": "harga_beli_plus_ppn", "fieldtype": "Currency"},
        {"label": "Delta Beli (Value)", "fieldname": "delta_beli_value", "fieldtype": "Data"},
        {"label": "Delta Beli (%)", "fieldname": "delta_beli_percent", "fieldtype": "Data"},

        {"label": "Delta Grosir (Value)", "fieldname": "delta_grosir_value", "fieldtype": "Data"},
        {"label": "Delta Grosir (%)", "fieldname": "delta_grosir_percent", "fieldtype": "Data"},

        {"label": "Harga Grosir", "fieldname": "harga_jual_grosir", "fieldtype": "Data"},
        {"label": "Status", "fieldname": "status_grosir", "fieldtype": "Data"},

        {"label": "Umum", "fieldname": "harga_jual_umum", "fieldtype": "Data"},
        {"label": "Status", "fieldname": "status_umum", "fieldtype": "Data"},

        {"label": "Langganan", "fieldname": "harga_jual_langganan", "fieldtype": "Currency"},
        {"label": "Status", "fieldname": "status_langganan", "fieldtype": "Data"},

        {"label": "Tgl Berubah", "fieldname": "tgl_jual_grosir", "fieldtype": "Date"},
    ]

    data = []

    # Filter harga beli
    conditions = {"buying": 1}
    if filters.get("from_date") and filters.get("to_date"):
        conditions["valid_from"] = ["between", [filters["from_date"], filters["to_date"]]]
    elif filters.get("from_date"):
        conditions["valid_from"] = [">=", filters["from_date"]]
    elif filters.get("to_date"):
        conditions["valid_from"] = ["<=", filters["to_date"]]

    # Ambil harga beli
    buy_prices = frappe.get_all(
        "Item Price",
        filters=conditions,
        fields=["name", "item_code", "item_name", "uom", "price_list_rate", "valid_from", "prev_rate"],
        order_by="item_code asc, valid_from desc"
    )

    # Kelompokkan item_code + uom
    grouped = {}
    for bp in buy_prices:
        grouped.setdefault((bp.item_code, bp.uom), []).append(bp)

    # Proses tiap group
    for key, prices in grouped.items():
        current = prices[0]        # harga beli terbaru
        previous = prices[1] if len(prices) > 1 else None  # tidak lagi dipakai sebagai “harga sebelumnya”

        # =======================================
        # FIX: Harga beli sebelumnya pakai prev_rate saja
        # =======================================
        harga_beli_sebelumnya = current.prev_rate if (current.prev_rate and current.prev_rate > 0) else None

        # =======================================
        # Hitung delta beli
        # =======================================
        if harga_beli_sebelumnya:
            delta_value = current.price_list_rate - harga_beli_sebelumnya
            delta_percent = (delta_value / harga_beli_sebelumnya) * 100 if harga_beli_sebelumnya else None
        else:
            delta_value = None
            delta_percent = None

        # Tampilan delta
        if delta_value is None:
            delta_value_display = "–"
            delta_percent_display = "–"
        else:
            if delta_value > 0:
                delta_value_display = f'<span style="color: red; font-weight: 600;">▲ {fmt_money(delta_value, 2)}</span>'
                delta_percent_display = f'<span style="color: red; font-weight: 600;">▲ {delta_percent:.2f}%</span>'
            elif delta_value < 0:
                delta_value_display = f'<span style="color: green; font-weight: 600;">▼ {fmt_money(abs(delta_value), 2)}</span>'
                delta_percent_display = f'<span style="color: green; font-weight: 600;">▼ {abs(delta_percent):.2f}%</span>'
            else:
                delta_value_display = "–"
                delta_percent_display = "–"

        row = {
            "item_code": current.item_code,
            "item_name": current.item_name,
            "uom": current.uom,
            "tgl_beli_terakhir": current.valid_from,
            "harga_beli_saat_ini": current.price_list_rate,
            "harga_beli_plus_ppn": current.price_list_rate * 1.11,
            "harga_beli_sebelumnya": harga_beli_sebelumnya,
            "delta_beli_value": delta_value_display,
            "delta_beli_percent": delta_percent_display,
        }

        # =======================================
        # Harga jual (umum, langganan, grosir)
        # =======================================
        for pl in ["Umum Gorontalo", "Langganan Gorontalo", "Grosir Gorontalo"]:
            selling_list = frappe.get_all(
                "Item Price",
                filters={"item_code": current.item_code, "price_list": pl, "selling": 1},
                fields=["price_list_rate", "valid_from", "uom"],
                order_by="valid_from desc",
                limit=5
            )

            key_prefix = pl.split()[0].lower()

            row[f"harga_jual_{key_prefix}"] = None
            row[f"status_{key_prefix}"] = None
            row[f"tgl_jual_{key_prefix}"] = None

            if selling_list:
                same_uom = next((s for s in selling_list if s.uom == current.uom), None)
                if same_uom:
                    row[f"harga_jual_{key_prefix}"] = fmt_money(same_uom.price_list_rate, 2)
                    row[f"tgl_jual_{key_prefix}"] = same_uom.valid_from

                    if same_uom.valid_from and current.valid_from and getdate(same_uom.valid_from) >= getdate(current.valid_from):
                        row[f"status_{key_prefix}"] = "✅ Sudah ikut berubah"
                    else:
                        row[f"status_{key_prefix}"] = "❌ Belum berubah"
                else:
                    row[f"status_{key_prefix}"] = "❌ Belum berubah"
            else:
                row[f"status_{key_prefix}"] = '<span style="color: blue; font-weight: 600;">Barang Baru</span>'

        # =======================================
        # Delta Grosir berdasarkan current buy price
        # =======================================
        harga_grosir = None
        if row.get("harga_jual_grosir"):
            harga_grosir = float(row["harga_jual_grosir"].replace(",", ""))

        if harga_grosir:
            delta_grosir_value = harga_grosir - current.price_list_rate
            delta_grosir_percent = (delta_grosir_value / current.price_list_rate) * 100
        else:
            delta_grosir_value = None
            delta_grosir_percent = None

        if delta_grosir_value is None:
            row["delta_grosir_value"] = "–"
            row["delta_grosir_percent"] = "–"
        else:
            if delta_grosir_value > 0:
                row["delta_grosir_value"] = f'<span style="color: green; font-weight: 600;">▲ {fmt_money(delta_grosir_value, 2)}</span>'
                row["delta_grosir_percent"] = f'<span style="color: green; font-weight: 600;">▲ {delta_grosir_percent:.2f}%</span>'
            elif delta_grosir_value < 0:
                row["delta_grosir_value"] = f'<span style="color: red; font-weight: 600;">▼ {fmt_money(abs(delta_grosir_value), 2)}</span>'
                row["delta_grosir_percent"] = f'<span style="color: red; font-weight: 600;">▼ {abs(delta_grosir_percent):.2f}%</span>'
            else:
                row["delta_grosir_value"] = "–"
                row["delta_grosir_percent"] = "–"

        data.append(row)


    if filters.get("tim_pricing") and filters.get("show_competitor_price"):
        item_codes = list({d["item_code"] for d in data})

        competitor_prices = []
        if item_codes:  # hanya kalau ada item
            competitor_prices = frappe.db.sql("""
                SELECT
                    cp.parent as item_price,
                    ip.item_code,
                    ip.uom,
                    cp.competitor_name,
                    cp.competitor_price
                FROM `tabCompetitor Prices` cp
                JOIN `tabItem Price` ip ON ip.name = cp.parent
                WHERE ip.item_code in %(item_codes)s
            """, {"item_codes": tuple(item_codes)}, as_dict=True)

        allowed_comps = {"Hokky 88", "Mufidah"}
        competitors = set()
        data_map = {(d["item_code"], d["uom"]): d for d in data}

        for cp in competitor_prices:
            if cp.competitor_name not in allowed_comps:
                continue
            key = (cp.item_code, cp.uom)
            if key not in data_map:
                continue

            comp_key = cp.competitor_name.lower().replace(" ", "_")
            data_map[key][comp_key] = cp.competitor_price
            competitors.add((cp.competitor_name, comp_key))

        # Tambahkan kolom dinamis
        for comp_label, comp_field in sorted(competitors):
            columns.append({
                "label": f"Harga {comp_label}",
                "fieldname": comp_field,
                "fieldtype": "Currency",
                "width": 120
            })
            columns.append({
                "label": f"Δ Umum vs {comp_label} (Value)",
                "fieldname": f"delta_umum_vs_{comp_field}_value",
                "fieldtype": "Data",
                "width": 150
            })
            columns.append({
                "label": f"Δ Umum vs {comp_label} (%)",
                "fieldname": f"delta_umum_vs_{comp_field}_percent",
                "fieldtype": "Data",
                "width": 120
            })

        # Hitung delta
        for row in data:
            umum = row.get("harga_jual_umum_raw")
            for comp_label, comp_field in competitors:
                comp_price = row.get(comp_field)
                if umum is not None and comp_price:
                    delta = umum - comp_price
                    delta_percent = (delta / comp_price) * 100

                    row[f"delta_umum_vs_{comp_field}_value"] = (
                        f'<span style="color:red;font-weight:600;">▲ {fmt_money(delta,2)}</span>'
                        if delta > 0 else
                        f'<span style="color:green;font-weight:600;">▼ {fmt_money(abs(delta),2)}</span>'
                        if delta < 0 else "–"
                    )
                    row[f"delta_umum_vs_{comp_field}_percent"] = (
                        f'<span style="color:red;font-weight:600;">▲ {delta_percent:.2f}%</span>'
                        if delta_percent > 0 else
                        f'<span style="color:green;font-weight:600;">▼ {abs(delta_percent):.2f}%</span>'
                        if delta_percent < 0 else "–"
                    )
    return columns, data

@frappe.whitelist()
def export_clean_excel(filters=None):
    """
    Clean Excel Export using tim_pricing dataset.
    Menyisipkan kolom 'Harga Jual Sebelumnya' tepat sebelum kolom harga jual terkait,
    tanpa menghilangkan atau mengubah urutan kolom lain.
    """

    import json, io
    import openpyxl
    from openpyxl.utils import get_column_letter

    # filters from JS
    if isinstance(filters, str):
        filters = json.loads(filters)

    if not filters.get("tim_pricing"):
        frappe.throw("Centang dulu 'Filter Tim Pricing'.")

    # Ambil kolom & data original
    columns, data = get_tim_pricing(filters)

    # --- Kolom baru previous price ---
    prev_cols = {
        "grosir": {
            "label": "Harga Jual Sebelumnya (Grosir)",
            "fieldname": "prev_grosir",
            "fieldtype": "Currency",
        },
        "umum": {
            "label": "Harga Jual Sebelumnya (Umum)",
            "fieldname": "prev_umum",
            "fieldtype": "Currency",
        },
        "langganan": {
            "label": "Harga Jual Sebelumnya (Langganan)",
            "fieldname": "prev_langganan",
            "fieldtype": "Currency",
        },
    }

    # -----------------------------------------
    # Sisipkan kolom baru sebelum kolom harga
    # -----------------------------------------
    cleaned_columns = []

    for col in columns:
        fn = col.get("fieldname", "")

        # GROSIR
        if fn == "harga_jual_grosir":
            cleaned_columns.append(prev_cols["grosir"])

        # UMUM
        if fn == "harga_jual_umum":
            cleaned_columns.append(prev_cols["umum"])

        # LANGGANAN
        if fn == "harga_jual_langganan":
            cleaned_columns.append(prev_cols["langganan"])

        # Tetap tambahkan kolom asli
        cleaned_columns.append(col)

    # -----------------------------------------
    # Ambil previous price via item price history
    # -----------------------------------------
    def get_previous_prices(item_code, uom=None):
        target = {
            "Umum": "Umum Gorontalo",
            "Langganan": "Langganan Gorontalo",
            "Grosir": "Grosir Gorontalo",
        }

        out = {"Umum": None, "Langganan": None, "Grosir": None}

        results = frappe.db.sql("""
            SELECT
                ip.price_list,
                ip.uom,
                iph.price_list_rate AS history_rate,
                iph.modified
            FROM `tabItem Price` ip
            LEFT JOIN `tabItem Price History` iph ON iph.parent = ip.name
            WHERE
                ip.item_code = %s
                AND ip.selling = 1
                AND ip.price_list IN (%s, %s, %s)
                {uom_cond}
            ORDER BY ip.price_list, iph.modified DESC
        """.format(
            uom_cond="AND ip.uom = %s" if uom else ""
        ),
        (
            item_code,
            target["Umum"], target["Langganan"], target["Grosir"], uom
        ) if uom else (
            item_code,
            target["Umum"], target["Langganan"], target["Grosir"]
        ),
        as_dict=True)

        groups = {"Umum": [], "Langganan": [], "Grosir": []}

        for r in results:
            if r.price_list == target["Umum"]:
                groups["Umum"].append(r)
            if r.price_list == target["Langganan"]:
                groups["Langganan"].append(r)
            if r.price_list == target["Grosir"]:
                groups["Grosir"].append(r)

        # Ambil rate sebelumnya (entry ke-2)
        for key, items in groups.items():
            if len(items) >= 2:
                out[key] = items[1].history_rate

        return out

    # -----------------------------------------
    # Build cleaned data
    # -----------------------------------------
    cleaned_data = []

    for row in data:

        # SKIP barang baru
        whole = " ".join([str(row.get(k) or "") for k in row])
        if "Barang Baru".lower() in whole.lower():
            continue

        # SKIP harga turun / tidak berubah
        d_raw = row.get("delta_beli_value")  # ← gunakan field yang benar

        # Normalisasi bentuk string ke angka
        if isinstance(d_raw, str):
            d_raw_clean = frappe.utils.strip_html(d_raw)
            d_raw_clean = (
                d_raw_clean.replace("▲", "")
                        .replace("▼", "")
                        .replace("%", "")
                        .replace(",", "")
                        .replace(".", "")
                        .strip()
            )
        else:
            d_raw_clean = d_raw

        try:
            d_val = float(d_raw_clean or 0)
        except:
            d_val = 0

        if d_val <= 0:
            continue

        # copy row asli sesuai urutan baru
        new_row = {}
        for col in cleaned_columns:
            fn = col["fieldname"]
            val = row.get(fn)
            if isinstance(val, str):
                val = frappe.utils.strip_html(val)
                val = val.replace("▲", "").replace("▼", "").replace("+", "").strip()
            new_row[fn] = val

        # Ambil previous price
        prev = get_previous_prices(row.get("item_code"), row.get("stock_uom") or row.get("uom"))

        new_row["prev_umum"] = prev["Umum"]
        new_row["prev_langganan"] = prev["Langganan"]
        new_row["prev_grosir"] = prev["Grosir"]

        cleaned_data.append(new_row)

    if not cleaned_data:
        frappe.msgprint("Tidak ada data yang bisa diexport.")
        return

    # -----------------------------------------
    # Build Excel
    # -----------------------------------------
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Clean Export"

    header = [c["label"] for c in cleaned_columns]
    fields = [c["fieldname"] for c in cleaned_columns]

    ws.append(header)

    for r in cleaned_data:
        ws.append([r.get(f) for f in fields])

    # Formatting numbers
    for idx, col in enumerate(cleaned_columns, start=1):
        fn = col["fieldname"]
        letter = get_column_letter(idx)

        if any(x in fn.lower() for x in ["harga", "value", "delta", "prev"]):
            for r in range(2, len(cleaned_data) + 2):
                cell = ws[f"{letter}{r}"]
                try:
                    cell.value = float(cell.value)
                    cell.number_format = "#,##0.00"
                except:
                    pass

        if "percent" in fn.lower():
            for r in range(2, len(cleaned_data) + 2):
                cell = ws[f"{letter}{r}"]
                try:
                    cell.value = float(cell.value) / 100
                    cell.number_format = "0.00%"
                except:
                    pass

        ws.column_dimensions[letter].width = 18

    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)

    frappe.local.response.filename = "TimPricing_Clean_Export.xlsx"
    frappe.local.response.filecontent = buffer.read()
    frappe.local.response.type = "binary"


# def get_tim_pricing(filters):
#     columns = [
#         {"label": "Item Code", "fieldname": "item_code", "fieldtype": "Link", "options": "Item"},
#         {"label": "Item Name", "fieldname": "item_name", "fieldtype": "Data"},
#         {"label": "UOM", "fieldname": "uom", "fieldtype": "Data"},
#         {"label": "Tgl Beli Terakhir", "fieldname": "tgl_beli_terakhir", "fieldtype": "Date"},
        
#         {"label": "Harga Beli Sblm PPN", "fieldname": "harga_beli_saat_ini", "fieldtype": "Currency"},
#         {"label": "Harga Beli + PPN 11%", "fieldname": "harga_beli_plus_ppn", "fieldtype": "Currency"},
#         {"label": "Harga Beli Sebelumnya", "fieldname": "harga_beli_sebelumnya", "fieldtype": "Currency"},
#         {"label": "Delta Beli (Value)", "fieldname": "delta_beli_value", "fieldtype": "Data"},
#         {"label": "Delta Beli (%)", "fieldname": "delta_beli_percent", "fieldtype": "Data"},
        


#         {"label": "Delta Grosir (Value)", "fieldname": "delta_grosir_value", "fieldtype": "Data"},
#         {"label": "Delta Grosir (%)", "fieldname": "delta_grosir_percent", "fieldtype": "Data"},

#         {"label": "Harga Grosir", "fieldname": "harga_jual_grosir", "fieldtype": "Data"},
#         {"label": "Status", "fieldname": "status_grosir", "fieldtype": "Data"},
        

#         {"label": "Umum", "fieldname": "harga_jual_umum", "fieldtype": "Data"},
#         # {"label": "Tgl Berubah", "fieldname": "tgl_jual_umum", "fieldtype": "Date"},
#         {"label": "Status", "fieldname": "status_umum", "fieldtype": "Data"},

       
#         { "label": "Langganan", "fieldname": "harga_jual_langganan", "fieldtype": "Currency"},
#         # {"label": "Tgl Berubah", "fieldname": "tgl_jual_langganan", "fieldtype": "Date"},
#         {"label": "Status", "fieldname": "status_langganan", "fieldtype": "Data"},

#         {"label": "Tgl Berubah", "fieldname": "tgl_jual_grosir", "fieldtype": "Date"},
        


#     ]

#     data = []

#     # filter tanggal untuk harga beli
#     conditions = {"buying": 1}
#     if filters.get("from_date") and filters.get("to_date"):
#         conditions["valid_from"] = ["between", [filters["from_date"], filters["to_date"]]]
#     elif filters.get("from_date"):
#         conditions["valid_from"] = [">=", filters["from_date"]]
#     elif filters.get("to_date"):
#         conditions["valid_from"] = ["<=", filters["to_date"]]

#     # ambil harga beli
#     buy_prices = frappe.get_all(
#         "Item Price",
#         filters=conditions,
#         fields=["name", "item_code", "item_name", "uom", "price_list_rate", "valid_from", "prev_rate"],
#         order_by="item_code asc, valid_from desc"
#     )

#     # kelompokkan per item_code + uom
#     grouped = {}
#     for bp in buy_prices:
#         key = (bp.item_code, bp.uom)
#         grouped.setdefault(key, []).append(bp)

#     # proses per group
#     for key, prices in grouped.items():
#         current = prices[0]
#         previous = prices[1] if len(prices) > 1 else None

#         # ============================
#         # Harga beli sebelumnya
#         # ============================
#         harga_beli_sebelumnya = 0
#         if getattr(current, "prev_rate", None) and current.prev_rate > 0:
#             harga_beli_sebelumnya = current.prev_rate
#         else:
#             history = frappe.get_all(
#                 "Item Price History",
#                 filters={
#                     "parent": current.name,
#                     "valid_from": ["<", current.valid_from]
#                 },
#                 fields=["price_list_rate", "valid_from"],
#                 order_by="valid_from desc",
#                 limit=1
#             )
#             if history:
#                 harga_beli_sebelumnya = history[0].price_list_rate
#             elif previous:
#                 harga_beli_sebelumnya = previous.price_list_rate

#         # ============================
#         # Hitung delta & format
#         # ============================
#         delta_value = current.price_list_rate - (harga_beli_sebelumnya or 0)
#         delta_percent = None
#         if harga_beli_sebelumnya:
#             try:
#                 delta_percent = (delta_value / harga_beli_sebelumnya) * 100
#             except Exception:
#                 delta_percent = None

#         # simpan hasil format (untuk display)
#         if delta_value > 0:
#             delta_value_display = f'<span style="color: red; font-weight: 600;">▲ {fmt_money(delta_value, 2)}</span>'
#             delta_percent_display = f'<span style="color: red; font-weight: 600;">▲ {delta_percent:.2f}%</span>' if delta_percent is not None else "–"
#         elif delta_value < 0:
#             delta_value_display = f'<span style="color: green; font-weight: 600;">▼ {fmt_money(abs(delta_value), 2)}</span>'
#             delta_percent_display = f'<span style="color: green; font-weight: 600;">▼ {delta_percent:.2f}%</span>' if delta_percent is not None else "–"
#         else:
#             delta_value_display = "–"
#             delta_percent_display = "–"

#         row = {
#             "item_code": current.item_code,
#             "item_name": current.item_name,
#             "uom": current.uom,
#             "tgl_beli_terakhir": current.valid_from,
#             "harga_beli_saat_ini": current.price_list_rate,
#             "harga_beli_plus_ppn": (current.price_list_rate * 1.11) if current.price_list_rate else 0,
#             "harga_beli_sebelumnya": harga_beli_sebelumnya,
#             "delta_beli_value": delta_value_display,
#             "delta_beli_percent": delta_percent_display,
#             "delta_beli_value_raw": delta_value,
#             "delta_beli_percent_raw": delta_percent,
#         }

#         # ============================
#         # Harga jual
#         # ============================
#         for pl in ["Umum Gorontalo", "Langganan Gorontalo", "Grosir Gorontalo"]:
#             selling_list = frappe.get_all(
#                 "Item Price",
#                 filters={
#                     "item_code": current.item_code,
#                     "price_list": pl,
#                     "selling": 1
#                 },
#                 fields=["price_list_rate", "valid_from", "uom"],
#                 order_by="valid_from desc",
#                 limit=10
#             )

#             key_prefix = pl.split()[0].lower()
#             row[f"harga_jual_{key_prefix}"] = None
#             row[f"tgl_jual_{key_prefix}"] = None
#             row[f"status_{key_prefix}"] = None

#             if selling_list:
#                 same_uom = next((s for s in selling_list if s.uom == current.uom), None)
#                 if same_uom:
#                     row[f"harga_jual_{key_prefix}_raw"] = same_uom.price_list_rate
#                     row[f"harga_jual_{key_prefix}"] = fmt_money(same_uom.price_list_rate, 2)
#                     row[f"tgl_jual_{key_prefix}"] = same_uom.valid_from
#                     if same_uom.valid_from and current.valid_from and getdate(same_uom.valid_from) >= getdate(current.valid_from):
#                         row[f"status_{key_prefix}"] = "✅ Sudah ikut berubah"
#                     else:
#                         row[f"status_{key_prefix}"] = "❌ Belum berubah"
#                 else:
#                     diff_after_buy = next(
#                         (s for s in selling_list if s.valid_from and current.valid_from and getdate(s.valid_from) >= getdate(current.valid_from)),
#                         None
#                     )
#                     if diff_after_buy:
#                         row[f"harga_jual_{key_prefix}"] = f"{fmt_money(diff_after_buy.price_list_rate, 2)} ({diff_after_buy.uom})"
#                         row[f"tgl_jual_{key_prefix}"] = diff_after_buy.valid_from
#                         row[f"status_{key_prefix}"] = "Berubah Beda UOM"
#                     else:
#                         row[f"status_{key_prefix}"] = "❌ Belum berubah"
#             else:
#                 row[f"harga_jual_{key_prefix}"] = None
#                 row[f"tgl_jual_{key_prefix}"] = None
#                 row[f"status_{key_prefix}"] = '<span style="color: blue; font-weight: 600;">Barang Baru</span>'
        
#         # ============================
#         # Delta Grosir terhadap harga beli
#         # ============================
#         harga_grosir = row.get("harga_jual_grosir")
#         if harga_grosir and current.price_list_rate:
#             try:
#                 harga_grosir_val = same_uom.price_list_rate  # langsung dari Item Price
#                 delta_grosir_value = harga_grosir_val - current.price_list_rate
#                 delta_grosir_percent = (delta_grosir_value / current.price_list_rate) * 100 if current.price_list_rate else 0

#             except Exception:
#                 delta_grosir_value = 0
#                 delta_grosir_percent = 0
#         else:
#             delta_grosir_value = 0
#             delta_grosir_percent = 0

#         if delta_grosir_value > 0:
#             delta_grosir_value_display = f'<span style="color: green; font-weight: 600;">▲ {fmt_money(delta_grosir_value, 2)}</span>'
#             delta_grosir_percent_display = f'<span style="color: green; font-weight: 600;">▲ {delta_grosir_percent:.2f}%</span>'
#         elif delta_grosir_value < 0:
#             delta_grosir_value_display = f'<span style="color: red; font-weight: 600;">▼ {fmt_money(abs(delta_grosir_value), 2)}</span>'
#             delta_grosir_percent_display = f'<span style="color: red; font-weight: 600;">▼ {delta_grosir_percent:.2f}%</span>'
#         else:
#             delta_grosir_value_display = "–"
#             delta_grosir_percent_display = "–"

#         row["delta_grosir_value"] = delta_grosir_value_display
#         row["delta_grosir_percent"] = delta_grosir_percent_display
        
#         data.append(row)
    # ============================
    # Tambah Competitor Prices
    # ============================