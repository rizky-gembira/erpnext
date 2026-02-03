# For license information, please see license.txt

import frappe
from frappe.model.document import Document


@frappe.whitelist()
def get_rack_locations(warehouse, item_code=None):
    if not warehouse:
        return []

    filters = {
        "warehouse": warehouse
    }

    if item_code:
        filters["item_code"] = item_code

    return frappe.get_all(
        "Rack Location",
        filters=filters,
        fields=[
            "name",
            "rack_code",
            "rack_level",
            "item_code",
            "item_name",
            "qty",
            "capacity"
        ],
        limit_page_length=0
    )


class WarehouseLayout(Document):
    pass
