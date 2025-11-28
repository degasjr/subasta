/** Real-time board using bus channel per subasta */
odoo.define('subasta_website_sale.realtime', function (require) {
    "use strict";
    const bus = require('bus.bus');
    const core = require('web.core');

    bus.start(); // ensure bus is started

    function subscribesubasta(subastaId) {
        const channel = `subasta_${subastaId}`;
        bus.on('notification', null, function (notifications) {
            for (const notif of notifications) {
                if (notif[0] === channel) {
                    const payload = notif[1];
                    // Update current price
                    const priceEl = document.getElementById('o_precio_actual');
                    if (priceEl && payload.precio_actual !== undefined) {
                        priceEl.textContent = payload.precio_actual;
                    }
                    // On any event, refresh bid list via RPC to keep sorted desc
                    refreshBids(subastaId);
                }
            }
        });
        bus.addChannel(channel);
    }

    async function refreshBids(subastaId) {
        const ajax = require('web.ajax');
        const result = await ajax.jsonRpc('/web/dataset/call_kw/subasta.oferta/search_read', 'call', {
            args: [],
            kwargs: {
                domain: [['subasta_id', '=', parseInt(subastaId)]],
                                          fields: ['partner_id', 'monto', 'fecha'],
                                          order: 'monto desc, fecha asc',
            }
        });
        const list = document.getElementById('o_bid_list');
        if (!list) return;
        list.innerHTML = '';
        for (const b of result.records) {
            const li = document.createElement('li');
            li.className = 'list-group-item d-flex justify-content-between';
            li.innerHTML = `<span>${b.partner_id[1]}</span>
            <span><strong>${b.monto}</strong></span>
            <span><small>${b.fecha}</small></span>`;
            list.appendChild(li);
        }
    }

    document.addEventListener('DOMContentLoaded', function () {
        const board = document.getElementById('o_subasta_board');
        if (board) {
            const subastaId = board.dataset.subastaId;
            subscribesubasta(subastaId);
            refreshBids(subastaId);
        }
    });
});
