odoo.define('subasta_website_sale.subasta_detail', function (require) {
    const ajax = require('web.ajax');
    document.addEventListener('DOMContentLoaded', function() {
        const form = document.getElementById('o_bid_form');
        if (form) {
            form.addEventListener('submit', async function(e) {
                e.preventDefault();
                const monto = parseFloat(document.getElementById('o_monto_oferta').value);
                const subastaId = document.getElementById('o_subasta_board').dataset.subastaId;
                try {
                    await ajax.jsonRpc(`/shop/subasta/${subastaId}/bid`, 'call', {monto});
                } catch (err) {
                    alert('No se pudo registrar la oferta: ' + (err && err.message || 'Error'));
                }
            });
        }
    });
});
