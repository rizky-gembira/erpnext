frappe.pages['inventory-control-ce'].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({
		parent: wrapper,
		title: 'Inventory Control Center',
		single_column: true
	});

	// 🔥 tombol global di header
	page.add_action_item('Export All', () => {
		frappe.call({
			method: 'erpnext.stock.page.inventory_control_ce.inventory_control_ce.export_all_empty_stock_excel',
			callback: function (r) {
				if (!r.message) return;
				window.open(r.message);
			}
		});
	});

	const $container = $('<div class="inventory-control-root"></div>').appendTo(page.body);

	frappe.call({
		method: 'erpnext.stock.page.inventory_control_ce.inventory_control_ce.get_empty_stock',
		callback: function (r) {
			if (!r.message) return;

			const html = frappe.render_template(
				'inventory_control_ce',
				{ warehouses: r.message }
			);

			$container.html(html);
			bind_export_buttons();
			bind_search_inputs();
		}
	});

	function bind_export_buttons() {
		$container.find('.btn-export-excel').on('click', function () {
			const warehouse = $(this).data('warehouse');

			frappe.call({
				method: 'erpnext.stock.page.inventory_control_ce.inventory_control_ce.export_empty_stock_excel',
				args: { warehouse },
				callback: function (r) {
					if (!r.message) return;
					window.open(r.message);
				}
			});
		});
	}

	function bind_search_inputs() {
		$container.find('.table-search-input').on('input', function () {
			const keyword = $(this).val().toLowerCase();
			const $card = $(this).closest('.warehouse-card');

			$card.find('tbody tr').each(function () {
				const rowText = $(this).text().toLowerCase();
				$(this).toggle(rowText.includes(keyword));
			});
		});
	}
};
