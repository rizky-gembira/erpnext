
frappe.ui.form.on('Warehouse Layout', {
    refresh: function (frm) {

        if (!frm.doc.warehouse) {
            frm.fields_dict.layout_preview.wrapper.innerHTML = `
                <div style="padding:12px;color:#888">
                    Pilih <strong>Warehouse</strong> terlebih dahulu.
                </div>`;
            return;
        }

        const ALL_AREAS = ["A", "B", "C", "D", "E"];

        frappe.call({
            method: "erpnext.stock.doctype.warehouse_layout.warehouse_layout.get_rack_locations",
            args: {
                warehouse: frm.doc.warehouse,
                item_code: frm.doc.item_filter || null
            },
            callback: function (r) {

                const rows = r.message || [];

                function parse_rack(code) {
                    if (!code) return { area: "UNKNOWN", col: 1 };
                    const parts = code.split("-").map(p => p.trim());
                    const area = (parts[1] || "UNKNOWN").replace(/[^A-Za-z0-9]/g, "").toUpperCase();
                    const col_raw = parseInt(parts[3]);
                    return { area, col: isNaN(col_raw) ? 1 : col_raw };
                }

                const layout = {};
                const area_summary = {};
                const levels = new Set();
                let max_col = 1;

                ALL_AREAS.forEach(a => {
                    layout[a] = {};
                    area_summary[a] = { qty: 0, capacity: 0 };
                });

                const grouped = {};

                rows.forEach(row => {
                    const pos = parse_rack(row.rack_code);
                    if (!ALL_AREAS.includes(pos.area)) return;
                    max_col = Math.max(max_col, pos.col);

                    if (!grouped[row.rack_code]) {
                        grouped[row.rack_code] = {
                            area: pos.area,
                            col: pos.col,
                            rack_code: row.rack_code,
                            levels: {}
                        };
                    }

                    const g = grouped[row.rack_code];
                    const lvl = row.rack_level || "L0";

                    if (!g.levels[lvl]) g.levels[lvl] = [];
                    g.levels[lvl].push({
                        item_code: row.item_code,
                        item_name: row.item_name,
                        qty: row.qty || 0,
                        capacity: row.capacity || 0
                    });
                });

                Object.values(grouped).forEach(g => {

                    let rack_qty = 0;
                    let rack_capacity = 0;
                    const rack_levels = {};

                    Object.keys(g.levels).forEach(lvl => {
                        const items = g.levels[lvl];
                        const qty = items.reduce((s, i) => s + i.qty, 0);
                        const cap = items.reduce((s, i) => s + i.capacity, 0);

                        rack_levels[lvl] = {
                            items,
                            qty,
                            capacity: cap
                        };

                        rack_qty += qty;
                        rack_capacity += cap;
                        levels.add(lvl);
                    });

                    if (!layout[g.area][g.col]) layout[g.area][g.col] = [];
                    layout[g.area][g.col].push({
                        rack_code: g.rack_code,
                        levels: rack_levels,
                        qty: rack_qty,
                        capacity: rack_capacity
                    });

                    area_summary[g.area].qty += rack_qty;
                    area_summary[g.area].capacity += rack_capacity;
                });

                const sorted_levels = Array.from(levels).sort().reverse();

                let html = `
                    <div style="margin-bottom:20px; display:flex; justify-content: space-between; align-items:center">
                        <strong>Occupancy per Area:</strong>

                        <div style="display:flex;gap:12px;align-items:center">
                            <div style="width:16px;height:16px;background:#e6ffe6;border:1px solid #999;border-radius:3px"></div>
                            <span style="font-size:12px">Full / Over 100%</span>
                            

                            <div style="width:16px;height:16px;background:#fff0cc;border:1px solid #999;border-radius:3px"></div>
                            <span style="font-size:12px">Medium (80–99%)</span>

                            <div style="width:16px;height:16px;background:#ffd6d6;border:1px solid #999;border-radius:3px"></div>
                            <span style="font-size:12px">Low (<80%)</span>
                        </div>
                    </div>

                    <div style="display:grid;grid-template-columns:repeat(5,1fr);gap:8px;margin-top:8px">
                `;


                

                ALL_AREAS.forEach(area => {
                    const s = area_summary[area];
                    const pct = s.capacity ? (s.qty / s.capacity) * 100 : 0;

                    html += `
                        <div onclick="scrollToArea('${area}')"
                             style="cursor:pointer;background:#f9f9f9;border:1px solid #ddd;
                                    padding:6px 8px;border-radius:4px;font-size:12px">
                            <strong>Area ${area}</strong><br>
                            ${s.qty} / ${s.capacity} (${pct.toFixed(1)}%)
                        </div>`;
                });

                html += `</div></div>`;

                

               ALL_AREAS.forEach(area => {
                    html += `
                        <div id="area-${area}" style="margin-bottom:32px">
                            <h4 style="margin-bottom:12px">Area ${area}</h4>
                            <div style="
                                display: grid;
                                grid-template-columns: repeat(10, 1fr);  /* 4 kolom per baris */
                                gap: 24px 16px;                        /* jarak horizontal 24px, vertikal 16px */
                                min-height: 200px;
                                padding: 12px 0;
                            ">`;

                    for (let col = 1; col <= max_col; col++) {
                        // let racks = layout[area][col] || [];
                        let racks = (layout[area][col] || []).sort((a, b) => {
                            return a.rack_code.localeCompare(b.rack_code, undefined, {
                                numeric: true,
                                sensitivity: "base"
                            });
                        });

                        // 🔥 SORT rack di dalam area & kolom ini (ascending)
                        racks = racks.sort((a, b) => {
                            const aNum = parseInt(a.rack_code.match(/\d+$/)?.[0] || 0);
                            const bNum = parseInt(b.rack_code.match(/\d+$/)?.[0] || 0);
                            return aNum - bNum;
                        });

                        racks.forEach(rack => {
                            html += `
                                <div style="display:flex;flex-direction:column;align-items:center">
                                    <div style="font-weight:bold;margin-bottom:4px;font-size:13px">
                                        ${rack.rack_code}
                                    </div>
                            `;

                    // for (let col = 1; col <= max_col; col++) {
                    //     const racks = layout[area][col] || [];

                    //     racks.forEach(rack => {
                    //         html += `
                    //             <div style="display:flex;flex-direction:column;align-items:center">
                    //                 <div style="font-weight:bold;margin-bottom:4px;font-size:13px">
                    //                     ${rack.rack_code}
                    //                 </div>
                    //         `;

                            sorted_levels.forEach(lvl => {
                                const d = rack.levels[lvl];
                                if (!d) return;

                                const fill = d.capacity ? (d.qty / d.capacity) * 100 : 0;
                                let bg = "#e6ffe6";
                                if (fill >= 100) bg = "#ffd6d6";
                                else if (fill >= 80) bg = "#fff0cc";

                                let tooltip = d.items
                                    .map(i => `${i.item_code} - ${i.item_name} (${i.qty})`)
                                    .join("\n");

                                html += `
                                    <div class="rack-box"
                                        title="${tooltip}"
                                        style="width:100px;height:50px;border:1px solid #999;
                                                background:${bg};margin:2px 0;padding:4px;
                                                font-size:10px;border-radius:4px;white-space:pre-line">
                                        <strong>${lvl} - QTY: ${d.qty}</strong><br>
                                        <strong>CAPACITY: ${d.capacity}</strong>
                                    </div>`;
                            });

                            html += `</div>`;
                        });
                    }

                    html += `</div></div>`;
                });

                frm.fields_dict.layout_preview.wrapper.innerHTML = html;
            }
        });
    },

    warehouse(frm) {
        frm.events.refresh(frm);
    },

    item_filter(frm) {
        frm.events.refresh(frm);
    }
});

window.scrollToArea = function (area) {
    const el = document.getElementById("area-" + area);
    if (!el) return;

    const yOffset = -80;
    const y = el.getBoundingClientRect().top + window.pageYOffset + yOffset;
    window.scrollTo({ top: y, behavior: "smooth" });
};
