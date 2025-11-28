# -*- coding: utf-8 -*-
{
    "name": "Subasta EICEV",
    "summary": "Subastas de productos con pujas en tiempo real y notificaciones",
    "version": "0.1",
    "category": "Website/Website",
    "author": "Alexis Adam",
    'website': 'https://www.github.com/degasjr',
    "license": "LGPL-3",
    "depends": ["website", "website_sale", "mail", "bus"],
    "data": [
        "security/subasta_security.xml",
        "security/ir.model.access.csv",
        "data/mail_subtypes.xml",
        "data/cron.xml",
        "views/oferta_views.xml",
        "views/pago_views.xml",
        "views/subasta_views.xml",
        "views/product_views.xml",
        "views/website_templates.xml",
        "views/menus.xml",
    ],
    "assets": {
        "web.assets_frontend": [
            "subasta/static/src/js/subasta_detail.js",
            "subasta/static/src/js/subasta_realtime.js",
            #"subasta/static/src/xml/subasta_board.xml",
        ],
    },
    "sequence": 0,
    "application": True,
    "installable": True,
    "auto_install": False,
}
