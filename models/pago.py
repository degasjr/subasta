# -*- coding: utf-8 -*-
from odoo import models, fields, api # type: ignore
from odoo.exceptions import UserError # type: ignore

class Pago(models.Model):
    
    _inherit = ["mail.thread"]
    _name = "subasta.pago"
    _description = "Pago"
    _order = "fecha asc"

    active = fields.Boolean(string='Activo', default=True, tracking=True)
    name = fields.Char(compute='_compute_name_pago', store=True)
    notas = fields.Text(tracking=True)
    fecha = fields.Datetime(default=lambda self: fields.Datetime.now(), required=True, tracking=True)
    subasta_id = fields.Many2one("subasta.subasta", required=True, tracking=True)
    partner_id = fields.Many2one("res.partner", required=True, tracking=True)
    referencia = fields.Char(tracking=True)
    captura = fields.Binary(attachment=True)
    state = fields.Selection([
        ("Pendiente", "Pendiente"),
        ("Enviado", "Enviado"),
        ("Verificado", "Verificado"),
        ("Rechazado", "Rechazado"),
    ], string="Estatus", default="Pendiente", tracking=True)

    @api.depends('fecha', 'referencia')
    def _compute_name_pago(self):
        for foo in self:
            if foo.referencia:
                foo.name = foo.referencia
            else:
                foo.name = 'P' + foo.fecha.strftime('%y%m%d%H%M%S')

    def action_submit(self):
        for rec in self:
            if not rec.referencia or not rec.captura:
                raise UserError("Debe indicar referencia o captura de pago")
            rec.state = "Enviado"
            rec.subasta_id.message_post(
                body=("Reporte de pago enviado por %s") % rec.partner_id.display_name,
                message_type="notification",
            )

    def action_verify(self):
        for rec in self:
            rec.state = "Verificado"
            rec.subasta_id.message_post(
                body=("Pago verificado  por %s") % rec.partner_id.display_name,
                message_type="notification",
            )

    def action_reject(self):
        for rec in self:
            rec.state = "Rechazado"
            rec.subasta_id.message_post(
                body=("Notificación de pago incorrecto por %s") % rec.partner_id.display_name,
                message_type="notification",
            )
