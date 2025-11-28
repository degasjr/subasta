# -*- coding: utf-8 -*-
from odoo import models, fields, api # type: ignore
from odoo.exceptions import UserError # type: ignore

class Oferta(models.Model):

    _inherit = ["mail.thread"]
    _name = "subasta.oferta"
    _description = "Oferta"
    _order = "monto desc, create_date asc"

    active = fields.Boolean(string="Activo", default=True, tracking=True)
    name = fields.Char(string="Nombre", compute="_compute_name_oferta", store=True)
    notas = fields.Text(tracking=True)
    subasta_id = fields.Many2one("subasta.subasta", required=True, tracking=True)
    partner_id = fields.Many2one("res.partner", required=True, tracking=True)
    monto = fields.Monetary(required=True, currency_field="currency_id", tracking=True)
    currency_id = fields.Many2one(related="subasta_id.currency_id", store=True)
    fecha = fields.Datetime(default=lambda self: fields.Datetime.now(), required=True, tracking=True)

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        for bid in records:
            subasta = bid.subasta_id
            if subasta.state != "Activo":
                raise UserError("La subasta no está activa")
            if bid.monto <= subasta.precio_actual:
                raise UserError("La oferta debe ser mayor al precio actual")
            # Subscribe bidder to the subasta thread
            subasta.message_subscribe(partner_ids=[bid.partner_id.id])
            # Notify followers
            subasta.message_post(
                body=("Nueva puja: %s ofertó %s") % (bid.partner_id.display_name, bid.monto),
                message_type="notification",
                subtype_xmlid="subasta_website_sale.mt_subasta_bid",
            )
            # Real-time update and maybe extend
            subasta._bus_notify(event="bid")
            subasta._maybe_extend()
        return records

    @api.depends('fecha')
    def _compute_name_oferta(self):
        for foo in self:
            foo.name = 'O' + foo.fecha.strftime('%y%m%d%H%M%S')