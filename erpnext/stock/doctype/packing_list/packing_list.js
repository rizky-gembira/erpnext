// frappe.ui.form.on("Packing List", {
//   ambil_data(frm) {
//     let dialog = new frappe.ui.Dialog({
//       title: "Ambil Item dari Purchase Receipt",
//       fields: [
//         {
//           fieldname: "supplier",
//           label: "Supplier",
//           fieldtype: "Link",
//           options: "Supplier"
//         },
//         {
//           fieldname: "manual_items",
//           label: "Pilih Item Manual (PR Only)",
//           fieldtype: "MultiSelectList",
//           get_data: function (txt) {
//             if (!dialog.available_items) return [];
//             return dialog.available_items
//               .filter(item => item.label.toLowerCase().includes(txt.toLowerCase()));
//           }
//         },
//         {
//           fieldname: "pr_items",
//           fieldtype: "Table",
//           label: "Purchase Receipt Items",
//           cannot_add_rows: true,
//           in_place_edit: false,
//           data: [],
//           fields: [
//             { fieldname: "select", fieldtype: "Check", label: "✓", in_list_view: 1, width: "5%" },
//             { fieldname: "purchase_receipt", fieldtype: "Link", label: "PR", options: "Purchase Receipt", in_list_view: 1, width: "10%" },
//             { fieldname: "purchase_receipt_item", fieldtype: "Data", label: "Row", in_list_view: 0 },
//             { fieldname: "item_code", fieldtype: "Link", label: "Item", options: "Item", in_list_view: 1, width: "10%" },
//             { fieldname: "item_name", fieldtype: "Data", label: "Item Name", in_list_view: 1, width: "65%" },
//             { fieldname: "amount", fieldtype: "Currency", label: "Amount", in_list_view: 1, width: "10%" },
//             { fieldname: "has_tax", fieldtype: "Check", label: "Tax", in_list_view: 1, read_only: 1, width: "5%" }
//           ]
//         }
//       ],
//       primary_action_label: "Tambahkan ke Packing List",
//       primary_action(values) {
//         const selected = values.pr_items.filter(row => row.select);
//         const manual_items = values.manual_items || [];

//         if (selected.length === 0 && manual_items.length === 0) {
//           frappe.msgprint("Silakan pilih minimal satu item.");
//           return;
//         }

//         selected.forEach(row => {
//           const exists = (frm.doc.details || []).some(d =>
//             d.item_code === row.item_code && d.purchase_receipt_item === row.purchase_receipt_item
//           );
//           if (!exists) {
//             let child = frm.add_child("details");
//             child.supplier = values.supplier || null;
//             child.item_code = row.item_code;
//             child.item_name = row.item_name;
//             child.isi = row.qty;
//             child.uom_isi = row.uom;
//             child.total = row.has_tax ? row.amount * 1.11 : row.amount;
//             child.rate = child.total / row.qty;
//             child.tax_included = !!row.has_tax;
//             child.purchase_receipt = row.purchase_receipt;
//             child.purchase_receipt_item = row.purchase_receipt_item;
//           }
//         });


//         const pr_items_grid_data = dialog.fields_dict.pr_items.grid.get_data();
//         manual_items.forEach(selected_item => {
//           const code = selected_item.value || selected_item;
//           const matched = pr_items_grid_data.find(i => i.item_code === code);
//           if (matched) {
//             const exists = (frm.doc.details || []).some(d =>
//               d.item_code === matched.item_code && d.purchase_receipt_item === matched.purchase_receipt_item
//             );
//             if (!exists) {
//               let child = frm.add_child("details");
//               child.supplier = values.supplier || null;
//               child.item_code = matched.item_code;
//               child.item_name = matched.item_name;
//               child.isi = matched.qty;
//               child.uom_isi = matched.uom;
//               child.total = matched.has_tax ? matched.amount * 1.11 : matched.amount;
//               child.rate = matched.qty ? (child.total / matched.qty) : 0;
//               child.tax_included = !!matched.has_tax;
//               child.purchase_receipt = matched.purchase_receipt;
//               child.purchase_receipt_item = matched.purchase_receipt_item;
//             }
//           }
//         });


//         frm.refresh_field("details");
//         dialog.hide();
//       }
//     });

//     dialog.show();
//     dialog.$wrapper.find('.modal-dialog').css("max-width", "1000px");

//     fetch_pr_items(dialog);
//   }
// });

// function fetch_pr_items(dialog) {
//   const supplier = dialog.get_value("supplier");

//   frappe.call({
//     method: "erpnext.stock.doctype.packing_list.packing_list.ambil_item_dari_purchase_receipt",
//     args: { supplier },
//     callback: function (r) {
//       if (r.message) {
//         dialog.fields_dict.pr_items.df.data = r.message;
//         dialog.fields_dict.pr_items.grid.refresh();

//         dialog.available_items = [
//           ...new Map(
//             r.message.map(item => [
//               item.item_code,
//               {
//                 value: item.item_code,
//                 label: `${item.item_code} - ${item.item_name}`
//               }
//             ])
//           ).values()
//         ];
//       }
//     }
//   });


//   dialog.fields_dict.supplier.df.onchange = () => fetch_pr_items(dialog);
// }


// frappe.ui.form.on("Packing List Details", {
//   panjang(frm, cdt, cdn) {
//     hitung_kubikasi(frm, cdt, cdn);
//   },
//   lebar(frm, cdt, cdn) {
//     hitung_kubikasi(frm, cdt, cdn);
//   },
//   tinggi(frm, cdt, cdn) {
//     hitung_kubikasi(frm, cdt, cdn);
//   },
//   qty(frm, cdt, cdn) {
//     hitung_kubikasi(frm, cdt, cdn);
//     update_totals(frm);
//   },
//   kubikasi(frm, cdt, cdn) {
//     update_totals(frm);
//   },
//   total(frm, cdt, cdn) {
//     update_totals(frm);
//   }
// });

// function hitung_kubikasi(frm, cdt, cdn) {
//   const row = locals[cdt][cdn];

//   if (row.qty && row.panjang && row.lebar && row.tinggi) {
//     const kubikasi = (row.qty * row.panjang * row.lebar * row.tinggi) / 1000000;
//     frappe.model.set_value(cdt, cdn, "kubikasi", kubikasi);
//   } else {
//     frappe.model.set_value(cdt, cdn, "kubikasi", null);
//   }
// }

// // Fungsi untuk menghitung total packing, kubikasi, dan nilai
// function update_totals(frm) {
//   let total_packing = 0;
//   let total_kubikasi = 0;
//   let total_nilai = 0;

//   (frm.doc.details || []).forEach(row => {
//     total_packing += flt(row.qty);
//     total_kubikasi += flt(row.kubikasi);
//     total_nilai += flt(row.total);
//   });

//   frm.set_value("total_packing", total_packing);
//   frm.set_value("total_kubikasi", total_kubikasi);
//   frm.set_value("total_nilai", total_nilai);
// }
frappe.ui.form.on("Packing List", {
  ambil_data(frm) {
    let dialog = new frappe.ui.Dialog({
      title: "Ambil Item dari Purchase Receipt",
      fields: [
        {
          fieldname: "supplier",
          label: "Supplier",
          fieldtype: "Link",
          options: "Supplier"
        },
        {
          fieldname: "manual_items",
          label: "Pilih Item Manual (PR Only)",
          fieldtype: "MultiSelectList",
          get_data: function (txt) {
            if (!dialog.available_items) return [];
            return dialog.available_items
              .filter(item => item.label.toLowerCase().includes(txt.toLowerCase()));
          }
        },
        {
          fieldname: "pr_items",
          fieldtype: "Table",
          label: "Purchase Receipt Items",
          cannot_add_rows: true,
          in_place_edit: false,
          data: [],
          fields: [
            { fieldname: "select", fieldtype: "Check", label: "✓", in_list_view: 1, width: "5%" },
            { fieldname: "purchase_receipt", fieldtype: "Link", label: "PR", options: "Purchase Receipt", in_list_view: 1, width: "10%" },
            { fieldname: "purchase_receipt_item", fieldtype: "Data", label: "Row", in_list_view: 0 },
            { fieldname: "item_code", fieldtype: "Link", label: "Item", options: "Item", in_list_view: 1, width: "10%" },
            { fieldname: "item_name", fieldtype: "Data", label: "Item Name", in_list_view: 1, width: "65%" },
            { fieldname: "amount", fieldtype: "Currency", label: "Amount", in_list_view: 1, width: "10%" },
            { fieldname: "has_tax", fieldtype: "Check", label: "Tax", in_list_view: 1, read_only: 1, width: "5%" }
          ]
        }
      ],
      primary_action_label: "Tambahkan ke Packing List",
      primary_action(values) {
        const selected = values.pr_items.filter(row => row.select);
        const manual_items = values.manual_items || [];

        if (selected.length === 0 && manual_items.length === 0) {
          frappe.msgprint("Silakan pilih minimal satu item.");
          return;
        }

        selected.forEach(row => {
          const exists = (frm.doc.details || []).some(d =>
            d.item_code === row.item_code && d.purchase_receipt_item === row.purchase_receipt_item
          );
          if (!exists) {
            let child = frm.add_child("details");
            child.supplier = values.supplier || null;
            child.item_code = row.item_code;
            child.item_name = row.item_name;
            child.isi = row.qty;
            child.uom_isi = row.uom;
            child.total = row.has_tax ? row.amount * 1.11 : row.amount;
            child.rate = child.total / row.qty;
            child.tax_included = !!row.has_tax;
            child.purchase_receipt = row.purchase_receipt;
            child.purchase_receipt_item = row.purchase_receipt_item;
          }
        });

        const pr_items_grid_data = dialog.fields_dict.pr_items.grid.get_data();
        manual_items.forEach(selected_item => {
          const code = selected_item.value || selected_item;
          const matched = pr_items_grid_data.find(i => i.item_code === code);
          if (matched) {
            const exists = (frm.doc.details || []).some(d =>
              d.item_code === matched.item_code && d.purchase_receipt_item === matched.purchase_receipt_item
            );
            if (!exists) {
              let child = frm.add_child("details");
              child.supplier = values.supplier || null;
              child.item_code = matched.item_code;
              child.item_name = matched.item_name;
              child.isi = matched.qty;
              child.uom_isi = matched.uom;
              child.total = matched.has_tax ? matched.amount * 1.11 : matched.amount;
              child.rate = matched.qty ? (child.total / matched.qty) : 0;
              child.tax_included = !!matched.has_tax;
              child.purchase_receipt = matched.purchase_receipt;
              child.purchase_receipt_item = matched.purchase_receipt_item;
            }
          }
        });

        frm.refresh_field("details");
        dialog.hide();
      }
    });

    dialog.show();
    dialog.$wrapper.find('.modal-dialog').css("max-width", "1000px");

    fetch_pr_items(dialog);
  }
});

function fetch_pr_items(dialog) {
  const supplier = dialog.get_value("supplier");

  frappe.call({
    method: "erpnext.stock.doctype.packing_list.packing_list.ambil_item_dari_purchase_receipt",
    args: { supplier },
    callback: function (r) {
      if (r.message) {
        dialog.fields_dict.pr_items.df.data = r.message;
        dialog.fields_dict.pr_items.grid.refresh();

        dialog.available_items = [
          ...new Map(
            r.message.map(item => [
              item.item_code,
              {
                value: item.item_code,
                label: `${item.item_code} - ${item.item_name}`
              }
            ])
          ).values()
        ];
      }
    }
  });

  dialog.fields_dict.supplier.df.onchange = () => fetch_pr_items(dialog);
}

// === Child Table Events ===
frappe.ui.form.on("Packing List Details", {
  panjang(frm, cdt, cdn) {
    hitung_kubikasi(frm, cdt, cdn);
  },
  lebar(frm, cdt, cdn) {
    hitung_kubikasi(frm, cdt, cdn);
  },
  tinggi(frm, cdt, cdn) {
    hitung_kubikasi(frm, cdt, cdn);
  },
  qty(frm, cdt, cdn) {
    hitung_kubikasi(frm, cdt, cdn);
    hitung_isi_conversion(frm, cdt, cdn);
    update_totals(frm);
  },
  uom(frm, cdt, cdn) {
    hitung_isi_conversion(frm, cdt, cdn);
  },
  kubikasi(frm, cdt, cdn) {
    update_totals(frm);
  },
  total(frm, cdt, cdn) {
    update_totals(frm);
  }
});

// Hitung kubikasi
function hitung_kubikasi(frm, cdt, cdn) {
  const row = locals[cdt][cdn];
  if (row.qty && row.panjang && row.lebar && row.tinggi) {
    const kubikasi = (row.qty * row.panjang * row.lebar * row.tinggi) / 1000000;
    frappe.model.set_value(cdt, cdn, "kubikasi", kubikasi);
  } else {
    frappe.model.set_value(cdt, cdn, "kubikasi", null);
  }
}

// Hitung isi_convertion berdasarkan UOM Conversion Factor
function hitung_isi_conversion(frm, cdt, cdn) {
  const row = locals[cdt][cdn];
  if (!row.item_code || !row.uom || !row.qty) return;

  frappe.call({
    method: "frappe.client.get",
    args: {
      doctype: "Item",
      name: row.item_code
    },
    callback: function(r) {
      if (r.message && r.message.uoms) {
        let factor = 1;
        let found = r.message.uoms.find(u => u.uom === row.uom);
        if (found) {
          factor = found.conversion_factor || 1;
        }
        frappe.model.set_value(cdt, cdn, "isi_convertion", row.qty * factor);
      } else {
        frappe.model.set_value(cdt, cdn, "isi_convertion", row.qty);
      }
    }
  });
}

// Hitung total packing, kubikasi, dan nilai
function update_totals(frm) {
  let total_packing = 0;
  let total_kubikasi = 0;
  let total_nilai = 0;

  (frm.doc.details || []).forEach(row => {
    total_packing += flt(row.qty);
    total_kubikasi += flt(row.kubikasi);
    total_nilai += flt(row.total);
  });

  frm.set_value("total_packing", total_packing);
  frm.set_value("total_kubikasi", total_kubikasi);
  frm.set_value("total_nilai", total_nilai);
}
