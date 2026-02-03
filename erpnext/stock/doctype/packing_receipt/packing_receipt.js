// frappe.ui.form.on("Packing Receipt", {
//   source_packing_list(frm) {
//     if (!frm.doc.source_packing_list) return;

//     frappe.call({
// 		method: "erpnext.stock.doctype.packing_list.packing_list.get_packing_list_for_receipt",
// 		args: {
// 			packing_list_name: frm.doc.source_packing_list
// 		},
// 		callback: function (r) {
// 			if (!r.message) return;

// 			frm.clear_table("details");

// 			const pl_data = r.message;
// 			(pl_data.details || []).forEach(item => {
// 			const row = frm.add_child("details");
// 			row.supplier = item.supplier;
// 			row.item_code = item.item_code;
// 			row.item_name = item.item_name;
// 			row.expected_qty = item.expected_qty;
// 			row.uom = item.uom;
// 			row.purchase_receipt = item.purchase_receipt;
// 			row.purchase_receipt_item = item.purchase_receipt_item;
// 			row.packing_list = item.packing_list;
// 			row.packing_list_details = item.packing_list_details;
// 			row.rate = item.rate;
// 			row.amount = item.amount;
// 			row.expected_packing_qty = item.expected_packing_qty;
// 			row.pack_uom = item.pack_uom;

// 			row.variance_qty = null;
// 			row.status = "Short";
// 			});

// 			frm.set_value("total_expected_packing", pl_data.total_expected_packing);
// 			frm.refresh_field("details");
// 			update_header_totals(frm);
// 		}
// 		});

//   },

//   refresh(frm) {
//     update_header_totals(frm);
//   }
// });

frappe.ui.form.on("Packing Receipt", {
  source_packing_list(frm) {
    if (!frm.doc.source_packing_list) return;

    frappe.call({
      method: "erpnext.stock.doctype.packing_list.packing_list.get_packing_list_for_receipt",
      args: {
        packing_list_name: frm.doc.source_packing_list
      },
      callback: function (r) {
        if (!r.message) return;

        frm.clear_table("details");

        const pl_data = r.message;
        (pl_data.details || []).forEach(item => {
          const row = frm.add_child("details");
          row.supplier = item.supplier;
          row.item_code = item.item_code;
          row.item_name = item.item_name;
          row.expected_qty = item.expected_qty;
          row.uom = item.uom;
          row.purchase_receipt = item.purchase_receipt;
          row.purchase_receipt_item = item.purchase_receipt_item;
          row.packing_list = item.packing_list;
          row.packing_list_details = item.packing_list_details;
          row.rate = item.rate;
          row.amount = item.amount;
          row.expected_packing_qty = item.expected_packing_qty;
          row.pack_uom = item.pack_uom;

          row.variance_qty = null;
          row.status = "Short";
        });

        frm.set_value("total_expected_packing", pl_data.total_expected_packing);
        frm.refresh_field("details");
        update_header_totals(frm);
      }
    });
    },

    refresh(frm) {
    update_header_totals(frm);
  }
});

//   refresh(frm) {
//     update_header_totals(frm);

//     if (frm.doc.docstatus === 1) {
//       frm.add_custom_button("Buat Stock Entry", () => {
//         let dialog = new frappe.ui.Dialog({
//           title: "Pilih Target Warehouse",
//           fields: [
//             {
//               fieldname: "target_warehouse",
//               label: "Target Warehouse",
//               fieldtype: "Link",
//               options: "Warehouse",
//               reqd: 1
//             }
//           ],
//           primary_action_label: "Lanjutkan",
//           primary_action(values) {
//             if (!values.target_warehouse) {
//               frappe.msgprint("Silakan pilih warehouse tujuan.");
//               return;
//             }

//             frappe.call({
//               method: "erpnext.stock.doctype.packing_receipt.packing_receipt.create_stock_entry_from_packing_receipt",
//               args: {
//                 packing_receipt_name: frm.doc.name,
//                 target_warehouse: values.target_warehouse
//               },
//               callback: function (r) {
//                 if (r.message && r.message.stock_entry) {
//                   frappe.set_route("Form", "Stock Entry", r.message.stock_entry);
//                   dialog.hide();
//                 }
//               }
//             });
//           }
//         });

//         dialog.show();
//       });
//     }
//   }
// });



frappe.ui.form.on("Packing Receipt Details", {
  received_packing_qty(frm, cdt, cdn) {
    reconcile_line(frm, cdt, cdn);
    update_header_totals(frm);
  },
  expected_packing_qty(frm, cdt, cdn) {
    // kalau expected berubah juga rekonsiliasi ulang
    reconcile_line(frm, cdt, cdn);
    update_header_totals(frm);
  }
});

function reconcile_line(frm, cdt, cdn) {
  const row = locals[cdt][cdn];

  const expected = flt(row.expected_packing_qty);
  const received = flt(row.received_packing_qty);
  const variance = received - expected;

  // Catatan: kamu menamai field "vairance_packing_qty" (typo). 
  // Kalau bisa, sebaiknya diganti ke "variance_packing_qty" di doctype. 
  // Kalau tetap dipakai, gunakan nama yang ada:
  frappe.model.set_value(cdt, cdn, "vairance_packing_qty", variance);

  let status = "Matched";
  if (received === 0) {
    status = "Short";
  } else if (received < expected) {
    status = "Short";
  } else if (received > expected) {
    status = "Over";
  }
  frappe.model.set_value(cdt, cdn, "status", status);
}

function update_header_totals(frm) {
  let total_expected = flt(frm.doc.total_expected_packing) || 0;
  let total_received = 0;

  (frm.doc.details || []).forEach(row => {
    total_received += flt(row.received_packing_qty);
  });

  frm.set_value("total_received_packing", total_received);
  frm.set_value("total_variance_packing", total_received - total_expected);
}
