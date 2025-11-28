# -*- coding: utf-8 -*-
from odoo import models, fields, api # type: ignore
from odoo.exceptions import UserError # type: ignore
from datetime import timedelta

class Subasta(models.Model):

    _inherit = ["mail.thread", "mail.activity.mixin"]
    _name = "subasta.subasta"
    _description = "Subasta"
    _order = "name"

    active = fields.Boolean(string="Activo", default=True, tracking=True)
    name = fields.Char(string="Nombre", required=True, tracking=True)
    notas = fields.Text(tracking=True)
    product_id = fields.Many2one("product.product", string="Producto", required=True, tracking=True)
    inicio = fields.Datetime(string="Fecha de inicio", required=True, tracking=True)
    cierre = fields.Datetime(string="Fecha de cierre", required=True, tracking=True)
    extender = fields.Boolean(default=False, tracking=True)
    extender_minutos = fields.Integer(string="Tiempo en minutos", default=60, tracking=True)
    monto_inicial = fields.Monetary(string="Monto inicial", required=True)
    currency_id = fields.Many2one("res.currency", string="Moneda", required=True, default=lambda self: self.env.company.currency_id)
    oferta_ids = fields.One2many("subasta.oferta", "subasta_id", string="Ofertas")
    precio_actual = fields.Monetary(string='Precio actual', compute="_compute_precio_actual", store=True)
    ganador_id = fields.Many2one("res.partner", string="Ganador actual", compute="_compute_ganador_subasta", store=True)
    total_seguidores = fields.Integer(string="Total seguidores", compute="_compute_total_seguidores_subasta")
    state = fields.Selection([
        ("Borrador", "Borrador"),
        ("Programado", "Programado"),
        ("Activo", "Activo"),
        ("Finalizado", "Finalizado"),
        ("Cancelado", "Cancelado"),
    ], string="Estatus", default="Borrador", tracking=True)

    @api.depends("oferta_ids.monto", "monto_inicial")
    def _compute_precio_actual(self):
        for a in self:
            a.precio_actual = max([b.monto for b in a.oferta_ids] + [a.monto_inicial])

    @api.depends("oferta_ids.monto", "oferta_ids.partner_id")
    def _compute_ganador_subasta(self):
        for a in self:
            leader = False
            if a.oferta_ids:
                leader = sorted(a.oferta_ids, key=lambda b: b.monto, reverse=True)[0].partner_id
            a.ganador_id = leader

    def _compute_total_seguidores_subasta(self):
        for a in self:
            a.total_seguidores = len(a.message_partner_ids)

    def action_schedule(self):
        for a in self:
            if a.inicio >= a.cierre:
                raise UserError("Fecha de finalización debe ser posterior a fecha de inicio")
            a.state = "Programado"

    def action_start(self):
        for a in self.filtered(lambda x: x.state in ("Programado", "Borrador")):
            a.state = "Activo"
            a.message_post(
                body=("Inicia subasta: %s") % a.name,
                message_type="notification",
                subtype_xmlid="subasta_website_sale.mt_subasta_start",
            )
            a._bus_notify(event="start")

    def action_end(self):
        for a in self.filtered(lambda x: x.state == "Activo"):
            a.state = "Finalizado"
            winner = a.ganador_id
            msg = ("Finaliza subasta: %s") % a.name
            if winner:
                msg += (". Ganador: %s at %s") % (winner.display_name, a.precio_actual)
            a.message_post(
                body=msg,
                message_type="notification",
                subtype_xmlid="subasta_website_sale.mt_subasta_end",
            )
            a._bus_notify(event="end")
            a._create_sale_order_for_winner()

    def _maybe_extend(self):
        """Extend end time if a bid arrives in the last minute and extension enabled."""
        for a in self.filtered(lambda x: x.extender and x.state == "Activo"):
            now = fields.Datetime.now()
            remaining = (a.cierre - now).total_seconds()
            if remaining <= 60:
                a.cierre = a.cierre + timedelta(minutes=a.extender_minutos)
                a._bus_notify(event="extend")

    def _bus_notify(self, event="update"):
        channel = f"subasta_{self.id}"
        payload = {
            "subasta_id": self.id,
            "event": event,
            "precio_actual": self.precio_actual,
        }
        self.env["bus.bus"]._sendone(channel, payload)

    def _create_sale_order_for_winner(self):
        self.ensure_one()
        if not self.ganador_id:
            return
        # Optional: create a draft sale order for the winner
        order = self.env["sale.order"].create({
            "partner_id": self.ganador_id.id,
            "order_line": [(0, 0, {
                "product_id": self.product_id.id,
                "name": ("Subasta: %s") % self.name,
                "product_uom_qty": 1,
                "price_unit": self.precio_actual,
            })],
        })
        self.message_post(body=("Orden de compra creada: %s") % order.name)
