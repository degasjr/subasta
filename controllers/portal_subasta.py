# -*- coding: utf-8 -*-
from odoo import http # type: ignore
from odoo.http import request # type: ignore

class WebsiteSubastaController(http.Controller):

    @http.route(['/shop/subastas', '/shop/subastas/page/<int:page>'], type='http', auth='public', website=True)
    def subastas_list(self, page=1, **kwargs):
        subastas = request.env['subasta.subasta'].sudo().search([('state', 'in', ['Programado','Activo'])])
        return request.render('subasta_website_sale.subastas_list', {'subastas': subastas})

    @http.route(['/shop/subasta/<int:subasta_id>'], type='http', auth='public', website=True)
    def subasta_detail(self, subasta_id, **kwargs):
        subasta = request.env['subasta.subasta'].sudo().browse(subasta_id)
        return request.render('subasta_website_sale.subasta_detail', {'subasta': subasta})

    @http.route(['/shop/subasta/<int:subasta_id>/bid'], type='json', auth='user', website=True, methods=['POST'])
    def make_bid(self, subasta_id, monto, **kwargs):
        partner = request.env.user.partner_id
        subasta = request.env['subasta.subasta'].sudo().browse(subasta_id)
        request.env['subasta.oferta'].sudo().create({
            'subasta_id': subasta.id,
            'partner_id': partner.id,
            'monto': monto,
        })
        return {"status": "ok"}

    @http.route(['/shop/subasta/<int:subasta_id>/payment'], type='http', auth='user', website=True, methods=['POST'])
    def subasta_payment(self, subasta_id, **post):
        subasta = request.env['subasta.subasta'].sudo().browse(subasta_id)
        verification = request.env['subasta.pago'].sudo().search([
            ('subasta_id','=',subasta.id),
            ('partner_id','=',request.env.user.partner_id.id)
        ], limit=1)
        if verification:
            verification.write({
                'referencia': post.get('referencia'),
                'captura': post.get('captura'),
                'state': 'Enviado',
            })
        return request.redirect('/shop/subasta/%s' % subasta.id)
