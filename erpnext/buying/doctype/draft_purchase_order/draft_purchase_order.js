frappe.ui.form.on("Draft Purchase Order", {
    refresh: function(frm) {
        // Tambah ikky
        if (frm.doc.docstatus === 1) {
            frm.add_custom_button(__("Update MOQ"), function () {
                frappe.confirm(
                    __("Update MOQ & UOM Purchase untuk semua Item?"),
                    () => {
                        frappe.call({
                            method: "erpnext.buying.doctype.draft_purchase_order.draft_purchase_order.update_moq",
                            args: {
                                items: frm.doc.items
                            },
                            freeze: true,
                            freeze_message: __("Updating MOQ..."),
                            callback: function (r) {
                                if (r.message) {
                                    frappe.msgprint({
                                        title: __("Success"),
                                        indicator: "green",
                                        message: __("MOQ Updated Successfully")
                                    });
                                }
                            }
                        });
                    }
                );
            }, __("Tools"));
        }

        
        if (!frm.is_new() && frm.doc.docstatus !== 1) {
            frm.add_custom_button(__("Get Items from Purchase Request"), function() {
                frappe.prompt(
                [
                    {
                        fieldname: "purchase_request",
                        label: "Purchase Request",
                        fieldtype: "Link",
                        options: "Material Request",
                        get_query: () => {
                            return {
                                filters: {
                                    material_request_type: "Purchase"
                                },
                                order_by: "posting_date desc",   // <<< PR terbaru paling atas
                                limit_page_length: 30
                            };
                        },
                        reqd: 1
                    }
                ],
                    function(data) {
                        frappe.call({
                            method: "erpnext.buying.doctype.draft_purchase_order.draft_purchase_order.get_items_from_pr",
                            args: {
                                purchase_request: data.purchase_request,
                                supplier: frm.doc.supplier
                            },
                            callback: function(r) {
                                if (r.message) {
                                    // catat nomor PR ke field parent
                                    frm.set_value("demand_doc_ref", data.purchase_request);

                                    // isi child table items
                                    r.message.forEach(row => {
                                        let d = frm.add_child("items");
                                        d.item_code = row.item_code;
                                        d.item_name = row.item_name;
                                        d.qty = row.qty;
                                        d.uom = row.uom;
                                        d.rate = row.rate;
                                        d.amount = row.amount;
                                        d.schedule_date = row.schedule_date;
                                        d.custom_original_item_name = row.custom_original_item_name;
                                        d.moq = row.moq;
                                        d.moq_uom = row.moq_uom;
                                        d.purchase_request = data.purchase_request;
                                        d.purchase_request_item = row.purchase_request_item;
                                    });

                                    frm.refresh_field("items");
                                    frm.trigger("calculate_totals");
                                }
                            }
                        });
                    },
                    __("Select Purchase Request"),
                    __("Get Items")
                );
            });
        }

        // >>> Tambahan tombol Create Purchase Order
        if (frm.doc.docstatus === 1) {
            frm.add_custom_button(__("Create Purchase Order"), function() {
                frappe.call({
                    method: "erpnext.buying.doctype.draft_purchase_order.draft_purchase_order.make_purchase_order",
                    args: {
                        source_name: frm.doc.name
                    },
                    callback: function(r) {
                        if (r.message) {
                            frappe.model.sync(r.message);
                            frappe.set_route("Form", r.message.doctype, r.message.name);
                        }
                    }
                });
            }, __("Create"));
        }
    },

    purchase_taxes_template: function(frm) {
        if (frm.doc.purchase_taxes_template) {
            frappe.call({
                method: "erpnext.controllers.accounts_controller.get_taxes_and_charges",
                args: {
                    master_doctype: "Purchase Taxes and Charges Template",
                    master_name: frm.doc.purchase_taxes_template
                },
                callback: function(r) {
                    if (!r.message) return;
                    frm.clear_table("taxes");
                    r.message.forEach(tax => {
                        let d = frm.add_child("taxes");
                        Object.assign(d, tax);
                    });
                    frm.refresh_field("taxes");
                    frm.trigger("calculate_totals");
                }
            });
        } else {
            frm.clear_table("taxes");
            frm.refresh_field("taxes");
            frm.trigger("calculate_totals");
        }
    },

    calculate_totals: function(frm) {
        let total_qty = 0;
        let net_total = 0;

        // Hitung item amount
        (frm.doc.items || []).forEach(row => {
            row.amount = flt((row.qty || 0) * (row.rate || 0), precision("amount", row));
            total_qty += row.qty || 0;
            net_total += row.amount || 0;
        });

        frm.set_value("total_qty", total_qty);
        frm.set_value("net_total", flt(net_total, precision("net_total")));

        // Hitung taxes
        let tax_total = 0;
        (frm.doc.taxes || []).forEach(tax => {
            if (tax.charge_type === "On Net Total") {
                tax.tax_amount = flt((net_total * (tax.rate || 0) / 100), precision("tax_amount", tax));
            } else if (tax.charge_type === "Actual") {
                tax.tax_amount = flt(tax.tax_amount || 0, precision("tax_amount", tax));
            }
            tax_total += tax.tax_amount || 0;
        });

        frm.set_value("grand_total", flt(net_total + tax_total, precision("grand_total")));
        frm.refresh_field("taxes");
        frm.refresh_field("items"); // untuk memunculkan nilai amount terbaru di UI
    },

    // Trigger ulang saat hapus row
    items_remove: function(frm) {
        frm.trigger("calculate_totals");
    },
    taxes_remove: function(frm) {
        frm.trigger("calculate_totals");
    }
});

frappe.ui.form.on("Draft Purchase Order Item", {
    qty: function(frm, cdt, cdn) {
        frm.trigger("calculate_totals");
    },
    rate: function(frm, cdt, cdn) {
        frm.trigger("calculate_totals");
    }
});

frappe.ui.form.on("Purchase Taxes and Charges", {
    rate: function(frm, cdt, cdn) {
        frm.trigger("calculate_totals");
    },
    tax_amount: function(frm, cdt, cdn) {
        frm.trigger("calculate_totals");
    }
});
