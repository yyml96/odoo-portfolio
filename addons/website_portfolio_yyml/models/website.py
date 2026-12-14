import base64
import json

from odoo import api, models
from odoo.tools import file_open

MENU_ORDER = {"/": 5, "/blog": 55}

# Finnish names for the top menu, keyed by URL
MENU_FI = {
    "/": "Etusivu",
    "/#about": "Tietoa",
    "/#experience": "Kokemus",
    "/#projects": "Projektit",
    "/#skills": "Osaaminen",
    "/training": "Koulutukset",
    "/blog": "Blogi",
    "/#contact": "Yhteys",
}


class Website(models.Model):
    _inherit = "website"

    @api.model
    def _portfolio_setup(self):
        """Runs on every install and upgrade of the module (see data/setup.xml).

        Adds Finnish next to English on every website, loads the standard
        Finnish translations, and keeps the Home and Blog menus in place.
        """
        Lang = self.env["res.lang"].with_context(active_test=False)
        english = self.env.ref("base.lang_en")
        finnish = Lang.search([("code", "=", "fi_FI")], limit=1)
        if not finnish.active:
            finnish.active = True
            self.env["ir.module.module"]._load_module_terms(
                ["base", "web", "website", "portal", "website_blog"], ["fi_FI"])

        with file_open("website_portfolio_yyml/static/src/img/logo/favicon.png", "rb") as f:
            favicon = base64.b64encode(f.read()).decode()

        for website in self.search([]):
            website.favicon = favicon
            website.language_ids = [(4, english.id), (4, finnish.id)]
            if not website.default_lang_id:
                website.default_lang_id = english
            for menu in website.menu_id.child_id:
                if menu.url in MENU_ORDER:
                    menu.sequence = MENU_ORDER[menu.url]
                if menu.url in MENU_FI:
                    menu.update_field_translations("name", {"fi_FI": MENU_FI[menu.url]})

        # Cover image for the first post, unless one was already chosen in the builder.
        post = self.env.ref("website_portfolio_yyml.post_odoo20_access", raise_if_not_found=False)
        if post:
            cover = json.loads(post.cover_properties or "{}")
            if cover.get("background-image", "none") in ("none", "url('/website_portfolio_yyml/static/src/img/blog/access_cover.jpg')"):
                cover.update({
                    "background-image": "url('/website_portfolio_yyml/static/src/img/blog/access_cover.jpg')",
                    "background_color_class": "o_cc3 o_cc",
                    "opacity": "0",
                    "resize_class": "o_half_screen_height o_record_has_cover",
                })
                post.cover_properties = json.dumps(cover)
        blog = self.env.ref("website_blog.blog_blog_1", raise_if_not_found=False)
        if blog and blog.name in ("Our blog", "Notes"):
            blog.write({
                "name": "Notes",
                "subtitle": "Short write-ups on Odoo, data and AI.",
            })
            blog.update_field_translations("name", {"fi_FI": "Muistiinpanot"})
            blog.update_field_translations("subtitle", {"fi_FI": "Lyhyitä kirjoituksia Odoosta, datasta ja tekoälystä."})
