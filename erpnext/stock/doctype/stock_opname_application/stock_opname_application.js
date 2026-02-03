// Copyright (c) 2025, Frappe Technologies Pvt. Ltd. and contributors
// For license information, please see license.txt

frappe.ui.form.on('Stock Opname Application', { 
    refresh(frm) {
        frm.events.custom_css(frm);
        
        frm.add_custom_button(__('Import from Power SO Control'), function () {
            frm.events.open_power_so_table_dialog(frm);
        }).css({'background-color':'#2490EF', 'color':'white', 'font-weight': 'bold'});;
    },

    open_power_so_table_dialog(frm) {
        let d = new frappe.ui.Dialog({
            title: __("Select Power SO Control"),
            fields: [
                {
                    label: "Warehouse",
                    fieldname: "warehouse",
                    fieldtype: "Link",
                    options: "Warehouse",
                    onchange: function () {
                        frm.events.load_power_so_table(d, this.value);
                    }
                },
                {
                    fieldname: "doc_table",
                    fieldtype: "HTML"
                }
            ],
            primary_action_label: __("Import"),
            primary_action(values) {
                let checked = [];
                d.$wrapper.find('input.power-so-check:checked').each(function () {
                    checked.push($(this).val());
                });

                if (checked.length === 0) {
                    frappe.msgprint(__("Please select at least one document"));
                    return;
                }

                frm.events.import_power_so_data(frm, checked);
                d.hide();
            }
        });

        d.show();
    },

    load_power_so_table(dialog, warehouse) {
        frappe.call({
            method: "erpnext.stock.doctype.stock_opname_application.stock_opname_application.get_power_so_controls",
            args: { warehouse: warehouse },
            callback: function (r) {
                let html = `
                    <table class="table table-bordered" style="margin-top:10px;">
                        <thead>
                            <tr>
                                <th style="width:40px;"></th>
                                <th>Name</th>
                                <th>Warehouse</th>
                                <th>Modified</th>
                            </tr>
                        </thead>
                        <tbody>
                `;
                if (r.message && r.message.length > 0) {
                    r.message.forEach(row => {
                        html += `
                            <tr>
                                <td><input type="checkbox" class="power-so-check" value="${row.name}"></td>
                                <td>${row.name}</td>
                                <td>${row.warehouse}</td>
                                <td>${frappe.datetime.str_to_user(row.modified)}</td>
                            </tr>
                        `;
                    });
                } else {
                    html += `<tr><td colspan="4" class="text-center text-muted">No submitted documents found</td></tr>`;
                }
                html += `</tbody></table>`;

                dialog.get_field("doc_table").$wrapper.html(html);
            }
        });
    },

    import_power_so_data(frm, selected_docs) {
        frappe.call({
            method: "erpnext.stock.doctype.stock_opname_application.stock_opname_application.get_power_so_details",
            args: { selected_docs: selected_docs },
            callback: function (r) {
                if (r.message) {
                    frm.clear_table("items");

                    r.message.forEach(row => {
                        let child = frm.add_child("items");
                        child.item_code = row.item_code;
                        child.fisik_qty = row.counted_qty;
                        child.keterangan = row.keterangan;  // 🔥 isi field baru
                    });

                    frm.refresh_field("items");
                    frappe.msgprint(__("Items imported successfully with keterangan."));
                }
            }
        });
    },

    // import_power_so_data(frm, selected_docs) {
    //     frappe.call({
    //         method: "erpnext.stock.doctype.stock_opname_application.stock_opname_application.get_power_so_details",
    //         args: { selected_docs: selected_docs },
    //         callback: function (r) {
    //             if (r.message) {
    //                 // 🔥 Clear existing rows first
    //                 frm.clear_table("items");

    //                 // Add new rows
    //                 r.message.forEach(row => {
    //                     let child = frm.add_child("items");
    //                     child.item_code = row.item_code;
    //                     child.fisik_qty = row.counted_qty;
    //                 });

    //                 frm.refresh_field("items");
    //                 frappe.msgprint(__("Items imported successfully (table cleared first)."));
    //             }
    //         }
    //     });
    // },

    button_11(frm) {
        frm.clear_table("item_akurat_tbl");
        frm.refresh_field("item_akurat_tbl");

        frappe.msgprint("Processing...");

        frm.doc.items.forEach(item => {
            if (item.perlu_investigasi === 0) {
                
                let tblakurat = frm.add_child("item_akurat_tbl");
                tblakurat.item_code = item.item_code; //
                tblakurat.item_name = item.item_name; //
                tblakurat.uom = item.uom; //
                tblakurat.sistem_qty = item.sistem_qty; //
                tblakurat.fisik_qty = item.fisik_qty; //
                tblakurat.standard_buying_price = item.standard_buying_price; //
                tblakurat.total_value = item.standard_buying_price * item.fisik_qty; //
                tblakurat.keterangan = item.keterangan;  // Tambah Ikky

            }
        });

        frm.refresh_field("item_akurat_tbl");

        frappe.msgprint("Processing complete!");
        frm.set_value('label', '-');
        frm.set_value('label', '+');

        frm.save();
    },

    button_12: function(frm) {
        ['item_plus_tbl', 'item_minus_tbl','item_listed_x'].forEach(childtable => {
            if (frm.doc[childtable] && frm.doc[childtable].length !== 0) {

                // Get table
                let table_data = frm.doc[childtable];

                // Sort by item_name (A → Z)
                table_data.sort((a, b) => {
                    if (a.item_name < b.item_name) return -1;
                    if (a.item_name > b.item_name) return 1;
                    return 0;
                });

                // Update the table value
                frm.set_value(childtable, table_data);

                // Refresh field
                frm.refresh_field(childtable);
            }
        });

        // Save the form after sorting
        frm.save();
    },

    // tutup IKky
    
    onload(frm) {
        frm.events.custom_css(frm);
    },
    
    custom_css(frm) {
        const buttons = ["button_1", "button_2", "button_3", "button_4", "button_5", "button_6", "button_8", "button_7", "button_9", "button_10", "button_11", "button_12"];

        if (frm.doc.docstatus == 1) {
            // hide saat submitted
            buttons.forEach(btn => {
                $(`button[data-fieldname="${btn}"]`).hide();
            });
        } else {
            // tampilkan dan beri warna jika belum submitted
            buttons.forEach(btn => {
                $(`button[data-fieldname="${btn}"]`)
                    .show()
                    .css({
                        'background-color': '#2490ef',
                        'color': 'white',
                        'border': 'none',
                        'font-weight': 'bold'
                    });
            });
        }
    },

    // button_1(frm) {
    //     const item_list = frm.doc.items;
    //     if (!frm.doc.warehouse) {
    //         frappe.msgprint("Isi Warehouse dulu wa...");
    //         return;
    //     }

    //     frappe.msgprint("Sedang memproses data, mohon tunggu...");

    //     frappe.call({
    //         method: "erpnext.stock.doctype.stock_opname_application.stock_opname_application.get_bin_and_item_data_api",
    //         args: { warehouse: frm.doc.warehouse },
    //         callback: function(r) {
    //             if (r.message) {
    //                 const binList = r.message.bins;
    //                 const buyPList = r.message.items;

    //                 let sku_hitung = 0;
    //                 item_list.forEach(row => {
    //                     const binData = binList.find(item => item.item_code === row.item_code);
    //                     const buyPrice = buyPList.find(item => item.item_code === row.item_code);

    //                     row.sistem_qty = binData ? binData.actual_qty : 0;
    //                     row.standard_buying_price = binData ? binData.valuation_rate : (buyPrice ? buyPrice.last_purchase_rate : 0);
    //                     row.selisih_qty = row.fisik_qty - row.sistem_qty;

    //                     if (row.selisih_qty !== 0) {
    //                         row.fisik_sebelumnya = row.fisik_qty;
    //                         row.perlu_investigasi = true;
    //                     } else {
    //                         row.perlu_investigasi = false;
    //                     }
    //                     if (binData && binData.actual_qty > 0) {
    //                         sku_hitung++;
    //                     }
    //                 });
					
    //                 frm.set_value('total_sku', binList.length);
    //                 frm.set_value('sku_hitung', sku_hitung);
	// 				frm.set_value("keterangan", "HASIL HITUNG");
    //                 frm.refresh_field("items");
					


    //                 setTimeout(() => {
    //                     frappe.msgprint("Processing complete!");
    //                     frm.save();
    //                 }, 300);
    //             }
    //         }
			
    //     });
    // },

    button_1(frm) {
    const item_list = frm.doc.items;
    const warehouse = frm.doc.warehouse;
    const posting_date = frm.doc.date;

    if (!warehouse || !posting_date) {
        frappe.msgprint("Isi field Warehouse dan Date dulu wa...");
        return;
    }

    frappe.msgprint("Sedang memproses data, mohon tunggu...");

    const item_codes = item_list.map(row => row.item_code);

    frappe.call({
        method: "erpnext.stock.doctype.stock_opname_application.stock_opname_application.get_stock_balance_and_valuation",
        args: {
            warehouse: warehouse,
            posting_date: posting_date,
            item_codes_json: JSON.stringify(item_codes)
        },
        callback: function(r) {
            if (r.message) {
                const stock_data = r.message;
                let sku_hitung = 0;

                item_list.forEach(row => {
                    const data = stock_data[row.item_code];
                    const sistem_qty = data ? data.qty : 0;
                    const valuation_rate = data ? data.valuation_rate : 0;

                    row.sistem_qty = sistem_qty;
                    row.standard_buying_price = valuation_rate;
                    row.selisih_qty = row.fisik_qty - sistem_qty;

                    if (row.selisih_qty !== 0) {
                        row.fisik_sebelumnya = row.fisik_qty;
                        row.perlu_investigasi = true;
                    } else {
                        row.perlu_investigasi = false;
                    }

                    if (sistem_qty > 0) {
                        sku_hitung++;
                    }
                });

                frm.set_value('total_sku', item_list.length);
                frm.set_value('sku_hitung', sku_hitung);
                frm.set_value("keterangan", "HASIL HITUNG");
                frm.refresh_field("items");

                setTimeout(() => {
                    frappe.msgprint("Processing complete!");
                    frm.save();
                }, 300);
            }
        }
    });
},

	button_2(frm) {
        let hitungan_akurat = 0,
            hitungan_plus = 0,
            hitungan_minus = 0,
            value_sistem = 0,
            value_akurat = 0,
            value_plus = 0,
            value_minus = 0;

        frappe.msgprint("Processing...");

        frm.doc.items.forEach(item => {
            value_sistem += item.sistem_qty * Number(item.standard_buying_price);

            if (item.selisih_qty === 0 || item.selisih_qty === "") {
                hitungan_akurat++;
                value_akurat += item.fisik_qty * Number(item.standard_buying_price);
            } else if (item.selisih_qty < 0) {
                hitungan_minus++;
                value_minus += item.selisih_qty * Number(item.standard_buying_price);
            } else if (item.selisih_qty > 0) {
                hitungan_plus++;
                value_plus += item.selisih_qty * Number(item.standard_buying_price);
            } else {
                frappe.msgprint('Ada Yang Salah, cek Data Anda !!');
            }
        });

        // Clear hanya jika bukan INVESTIGASI FINAL
        const investigasi_final = frm.doc.keterangan === "INVESTIGASI FINAL";
    
        let calNew = frm.add_child("calculation");
        calNew.hitungan_akurat = hitungan_akurat.toFixed(2);
        calNew.hitungan_minus = hitungan_minus.toFixed(2);
        calNew.hitungan_plus = hitungan_plus.toFixed(2);

        let invNew = frm.add_child("inventory");
        invNew.value_sistem = value_sistem.toFixed(2);
        invNew.value_akurat = value_akurat.toFixed(2);
        invNew.value_minus = value_minus.toFixed(2);
        invNew.value_plus = value_plus.toFixed(2);

        frm.refresh_field("calculation");
        frm.refresh_field("inventory");

        frappe.msgprint("Processing complete!");
        frm.set_value('label', '-');
        frm.set_value('label', '+');

        frm.save();
    },

    button_3(frm) {
        frm.clear_table("item_plus_tbl");
        frm.clear_table("item_minus_tbl");
        frm.refresh_field("item_plus_tbl");
        frm.refresh_field("item_minus_tbl");

        frappe.msgprint("Processing...");

        frm.doc.items.forEach(item => {
            if (item.selisih_qty !== 0) {
                // Tambah ikky untuk Nilai terlalu besar
                const MAX_VALUE = 999999999999.999999;

                let calculated_total = item.selisih_qty * item.standard_buying_price;
                
                if (isNaN(calculated_total) || Math.abs(calculated_total) > MAX_VALUE) {
                    calculated_total = 0;
                }

                // Tambah ikky untuk Nilai terlalu besar


                if (item.selisih_qty > 0) {
                    let tblplus = frm.add_child("item_plus_tbl");
                    tblplus.item_code = item.item_code;
                    tblplus.item_name = item.item_name;
                    tblplus.uom = item.uom;
                    tblplus.qty_plus = item.selisih_qty;
                    tblplus.sistem_qty = item.sistem_qty;
                    tblplus.fisik_qty = item.fisik_qty;
                    tblplus.standard_buying_price = item.standard_buying_price;
                    tblplus.total_value = calculated_total;
                    tblplus.keterangan = item.keterangan;  // Tambah Ikky
                } else {
                    let tblminus = frm.add_child("item_minus_tbl");
                    tblminus.item_code = item.item_code;
                    tblminus.item_name = item.item_name;
                    tblminus.uom = item.uom;
                    tblminus.qty_minus = item.selisih_qty;
                    tblminus.sistem_qty = item.sistem_qty;
                    tblminus.fisik_qty = item.fisik_qty;
                    tblminus.standard_buying_price = item.standard_buying_price;
                    tblminus.total_value = calculated_total;
                    tblminus.keterangan = item.keterangan;  // Tambah Ikky
                }
            }
        });

        frm.refresh_field("item_plus_tbl");
        frm.refresh_field("item_minus_tbl");

        frappe.msgprint("Processing complete!");
        frm.set_value('label', '-');
        frm.set_value('label', '+');

        frm.save();
    },

    button_4(frm) {
        frappe.call({
            method:'frappe.client.get_list',
            args: {
                doctype: 'Bin',
                fields: ['item_code', 'actual_qty'],
                filters: [
                    ['actual_qty', '>', 0],
                    ['warehouse', '=', frm.doc.warehouse]
                ],
                limit_page_length: 0
            },
            callback: function(r) {
                if (r.message) {
                    frm.events.ghost_item(frm, r.message, frm.doc.items);
                }
            }
        });
    },

    ghost_item(frm, bins, items) {
        frm.clear_table("item_listed_x");
        frm.clear_table("item_listed_y");
        frm.refresh_field("item_listed_x");
        frm.refresh_field("item_listed_y");

        frappe.msgprint("Processing...");

        // Item di bins yang tidak ada di items
        const itemCodesNotInItems = bins.filter(binItem => !items.some(it => it.item_code === binItem.item_code));
        // Item di items yang tidak ada di bins
        const itemCodesNotInBins = items.filter(it => !bins.some(binItem => binItem.item_code === it.item_code));

        itemCodesNotInItems.forEach(item => {
            let tabX = frm.add_child("item_listed_x");
            tabX.item_code = item.item_code;
            tabX.qty = item.actual_qty;
        });

        itemCodesNotInBins.forEach(item => {
            let tabY = frm.add_child("item_listed_y");
            tabY.item_code = item.item_code;
            const found = items.find(i => i.item_code === item.item_code);
            tabY.qty = found ? found.fisik_qty : 0;
        });

        setTimeout(() => {
            frm.refresh_field("item_listed_x");
            frm.refresh_field("item_listed_y");

            frappe.msgprint("Processing complete!");
            frm.set_value('label', '-');
            frm.set_value('label', '+');

            frm.save();
        }, 1000);
    },

    button_5: function(frm) {
        const item_list = frm.doc.items;
        const warehouse = frm.doc.warehouse;
        const posting_date = frm.doc.date;
        const adjusted_items = item_list.filter(row => row.adjusted);
        const item_codes_to_request = adjusted_items.map(row => row.item_code);

        if (!warehouse || !posting_date) {
            frappe.msgprint("Isi field Warehouse dan Date dulu.");
            return;
        }

        if (!adjusted_items.length) {
            frappe.msgprint("Tidak ada item yang di-adjust.");
            return;
        }

        frappe.msgprint("Menjalankan investigasi final, mohon tunggu...");

        frappe.call({
            method: "erpnext.stock.doctype.stock_opname_application.stock_opname_application.get_stock_balance_and_valuation",
            args: {
                warehouse: warehouse,
                posting_date: posting_date,
                item_codes_json: JSON.stringify(item_codes_to_request)
            },
            callback: function(r) {
                if (r.message) {
                    const stock_data = r.message;
                    let updated = 0;

                    adjusted_items.forEach(row => {
                        const data = stock_data[row.item_code];
                        if (!data) return;

                        const sistem_qty_baru = data.qty;
                        const harga_baru = data.valuation_rate;
                        const selisih_baru = row.fisik_qty - sistem_qty_baru;

                        if (
                            row.sistem_qty !== sistem_qty_baru ||
                            row.standard_buying_price !== harga_baru ||
                            row.selisih_qty !== selisih_baru
                        ) {
                            row.sistem_qty = sistem_qty_baru;
                            row.standard_buying_price = harga_baru;
                            row.selisih_qty = selisih_baru;
                            row.perlu_investigasi = selisih_baru !== 0;

                            updated++;
                        }
                    });

                    frm.set_value("keterangan", "INVESTIGASI FINAL");
                    frm.refresh_field("items");

                    setTimeout(() => {
                        frappe.msgprint(`Investigasi final selesai. ${updated} item diperbarui.`);
                        frm.save();
                    }, 300);
                }
            }
        });
    },
    button_6(frm) {
        const warehouse = frm.doc.warehouse;
        const invest_date = frm.doc.invest;

        if (!invest_date) {
            frappe.msgprint("Tanggal investigasi (Invest) harus diisi terlebih dahulu.");
            return;
        }

        frm.clear_table("investigation_logs");

        const items_to_check = frm.doc.items.filter(i => i.selisih_qty !== 0);
        if (!items_to_check.length) {
            frappe.msgprint("Tidak ada item selisih untuk investigasi.");
            return;
        }

        frappe.msgprint("Memulai investigasi...");

        const item_codes = items_to_check.map(i => i.item_code);

        frappe.call({
            method: "erpnext.stock.doctype.stock_opname_application.stock_opname_application.get_recent_transactions_bulk",
            args: {
                item_codes: JSON.stringify(item_codes),
                warehouse: warehouse,
                invest_date: invest_date
            },
            callback: function(r) {
                if (r.message) {
                    r.message.forEach(tx => {
                        let row = frm.add_child("investigation_logs");
                        Object.assign(row, tx);
                    });
                    frm.refresh_field("investigation_logs");
                    frappe.msgprint(`Investigasi selesai. Ditemukan ${r.message.length} transaksi relevan.`);
                } else {
                    frappe.msgprint("Tidak ditemukan transaksi relevan.");
                }
            }
        });
    },
    button_7(frm) {
        const item_minus_tbl = frm.doc.item_minus_tbl;

        frappe.msgprint("Sedang memproses data, mohon tunggu...");

        // Update fisik_qty di doc.items dari adjusted_qty di item_minus_tbl jika adjusted_qty ada dan > 0
        item_minus_tbl.forEach(minus_row => {
            if (minus_row.adjusted_qty && Number(minus_row.adjusted_qty) > 0) {
                const item_row = frm.doc.items.find(i => i.item_code === minus_row.item_code);
                if (item_row) {
                    item_row.fisik_qty = minus_row.adjusted_qty;
                    item_row.adjusted = true;
                    // Update selisih_qty dan perlu_investigasi juga
                    if (item_row.sistem_qty !== undefined && item_row.fisik_qty !== undefined) {
                        item_row.selisih_qty = item_row.fisik_qty - item_row.sistem_qty;
                        item_row.perlu_investigasi = item_row.selisih_qty !== 0;
                    }
                }
            }
        });

        frm.refresh_field("items");

        frappe.msgprint("Update Qty selesai. Silakan lanjutkan proses selanjutnya.");
    },

    button_8(frm) {
        const mode = frm.doc.mode_detail ? "full" : "root_only";

        frappe.show_progress('Tracking Selisih', 100, 100, 'Memproses item...');

        frappe.call({
            method: 'erpnext.stock.doctype.stock_opname_application.stock_opname_application.get_selisih_tracking',
            args: {
                docname: frm.doc.name,
                tracking_mode: mode
            },
            callback: function() {
                frappe.hide_progress();
                frappe.show_alert({
                    message: __('Tracking selesai. Silakan cek tabel hasil.'),
                    indicator: 'green'
                });
                frm.reload_doc();
            },
            error: function() {
                frappe.hide_progress();
                frappe.msgprint(__('Terjadi kesalahan saat proses tracking.'));
            }
        });
    },

    button_9(frm) {
        const item_listed_x = frm.doc.item_listed_x || [];

        if (!item_listed_x.length) {
            frappe.msgprint("Tidak ada data di Item Listed X.");
            return;
        }

        frappe.msgprint("Sedang memproses data, mohon tunggu...");

        item_listed_x.forEach(x_row => {
            if (x_row.adjusted_qty && Number(x_row.adjusted_qty) > 0) {
                // Cari row di items berdasarkan item_code
                let item_row = frm.doc.items.find(i => i.item_code === x_row.item_code);

                if (item_row) {
                    // Update row yang sudah ada
                    item_row.fisik_qty = x_row.adjusted_qty;
                    item_row.adjusted = true;
                } else {
                    // Tambahkan row baru kalau tidak ada
                    item_row = frm.add_child("items", {
                        item_code: x_row.item_code,
                        fisik_qty: x_row.adjusted_qty,
                        sistem_qty: x_row.sistem_qty || 0,
                        adjusted: true
                    });
                }

                // Update selisih_qty & perlu_investigasi
                if (item_row.sistem_qty !== undefined && item_row.fisik_qty !== undefined) {
                    item_row.selisih_qty = item_row.fisik_qty - item_row.sistem_qty;
                    item_row.perlu_investigasi = item_row.selisih_qty !== 0;
                }
            }
        });

        // Refresh tabel items
        frm.refresh_field("items");

        frappe.msgprint("Update Qty selesai. Silakan lanjutkan proses selanjutnya.");
    },

    button_10(frm) {
        const item_plus_tbl = frm.doc.item_plus_tbl;

        frappe.msgprint("Sedang memproses data, mohon tunggu...");

        // Update fisik_qty di doc.items dari adjusted_qty di item_minus_tbl jika adjusted_qty ada dan > 0
        item_plus_tbl.forEach(plus_row => {
            if (plus_row.adjusted_qty && Number(plus_row.adjusted_qty) > 0) {
                const item_row = frm.doc.items.find(i => i.item_code === plus_row.item_code);
                if (item_row) {
                    item_row.fisik_qty = plus_row.adjusted_qty;
                    item_row.adjusted = true;
                    // Update selisih_qty dan perlu_investigasi juga
                    if (item_row.sistem_qty !== undefined && item_row.fisik_qty !== undefined) {
                        item_row.selisih_qty = item_row.fisik_qty - item_row.sistem_qty;
                        item_row.perlu_investigasi = item_row.selisih_qty !== 0;
                    }
                }
            }
        });

        frm.refresh_field("items");

        frappe.msgprint("Update Qty selesai. Silakan lanjutkan proses selanjutnya.");
    },

});
// button_8(frm) {
//         frappe.call({
//             method: 'erpnext.stock.doctype.stock_opname_application.stock_opname_application.get_selisih_tracking',
//             args: { docname: frm.doc.name },
//             callback: function() {
//                 frm.reload_doc();
//             }
//         });
//     },

// });

frappe.ui.form.on('Stock Opname Assist Item', {
    fisik_qty: function(frm, cdt, cdn) {
        let row = locals[cdt][cdn];
        row.adjusted = true;

        if(row.sistem_qty !== undefined && row.fisik_qty !== undefined) {
            row.selisih_qty = row.fisik_qty - row.sistem_qty;
            row.perlu_investigasi = row.selisih_qty !== 0;
        }

        frm.refresh_field('items');
    }
});



frappe.ui.form.on('Stock Opname Item Minus', {
    adjusted_qty: function(frm, cdt, cdn) {
        let row = locals[cdt][cdn];
        row.adjusted = true;

        if(row.sistem_qty !== undefined && row.adjusted_qty !== undefined) {
            row.qty_minus = row.adjusted_qty - row.sistem_qty;
        
        }

        frm.refresh_field('item_minus_tbl');
    }
});

frappe.ui.form.on('Stock Opname Item Plus', {
    adjusted_qty: function(frm, cdt, cdn) {
        let row = locals[cdt][cdn];
        row.adjusted = true;

        if(row.sistem_qty !== undefined && row.adjusted_qty !== undefined) {
            row.qty_plus = row.adjusted_qty - row.sistem_qty;
        
        }

        frm.refresh_field('item_plus_tbl');
    }
});

frappe.ui.form.on('Item Belum Dihitung', {
    adjusted_qty: function(frm, cdt, cdn) {
        let row = locals[cdt][cdn];
        row.adjusted = true;

        if(row.sistem_qty !== undefined && row.adjusted_qty !== undefined) {
            row.qty_plus = row.adjusted_qty - row.sistem_qty;
        
        }

        frm.refresh_field('item_listed_x');
    }
});



// frappe.ui.form.on('Stock Opname Item Minus', {
// 	adjusted_qty: function(frm, cdt, cdn) {
// 		let row = locals[cdt][cdn];
// 		row.adjusted = true;

// 		if (row.sistem_qty !== undefined && row.adjusted_qty !== undefined) {
// 			row.qty_minus = row.adjusted_qty - row.sistem_qty;
// 		}

// 		// Atur readonly pada field `status` hanya untuk row ini jika adjusted = 1
// 		const grid = frm.get_field('item_minus_tbl').grid;
// 		let df = grid.get_field('status', row);

// 		if (df) {
// 			df.df.read_only = !!row.adjusted;
// 		}

// 		frm.refresh_field('item_minus_tbl');
// 	},

// 	// Pastikan readonly hanya untuk row dengan adjusted = 1 saat form rendered
// 	item_minus_tbl_on_form_rendered: function(frm, grid_row) {
// 		let row = grid_row.doc;
// 		let adjusted_qty = grid_row.grid_form.fields_dict.status;
// 		if (adjusted_qty) {
// 			adjusted_qty.df.read_only = !!row.adjusted;
// 			adjusted_qty.refresh();
// 		}
// 	}
// });
