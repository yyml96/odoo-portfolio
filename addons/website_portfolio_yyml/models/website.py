import base64
import json

from odoo import api, models
from odoo.tools import file_open

MENU_ORDER = {"/#work": 10, "/training": 20, "/blog": 30, "/#about": 40, "/#projects": 50}

# Blog banner: the dark ground of the rest of the site, no photo
BLOG_BANNER = {
    "background-image": "none",
    "background_color_class": "",
    "background_color_style": "background-color: #080f1d;",
    "opacity": "0",
    "resize_class": "o_record_has_cover cover_auto",
}

# Its name and subtitle: (English, Finnish)
BLOG_TEXTS = {
    "name": ("Notes", "Kirjoitukset"),
    "subtitle": (
        "What I found when I tried my training examples in Odoo 20.",
        "Mitä huomasin, kun kokeilin koulutusteni esimerkkejä Odoo 20:ssä.",
    ),
}

# Finnish names for the top menu, keyed by URL
MENU_FI = {
    "/#work": "Odoo-projekti",
    "/training": "Pitämäni koulutukset",
    "/blog": "Kirjoitukset",
    "/#about": "Minusta",
    "/#projects": "Muut projektit",
}

# Titles and descriptions for search engines and shared links: (English, Finnish) per URL.
# A value already set in the builder's SEO dialog is kept.
SEO = {
    "/": {
        "website_meta_title": (
            "Ye Yint Myint Lwin – Odoo and ERP in Lahti, Finland",
            "Ye Yint Myint Lwin – Odoo ja ERP, Lahti",
        ),
        "website_meta_description": (
            "Business IT graduate in Lahti looking for a junior Odoo or ERP role. Try a purchase order that follows Odoo 20's own rules.",
            "Tietojenkäsittelyn tradenomi Lahdesta etsii junioritason työtä toiminnanohjauksen (Odoo, ERP) parissa. Kokeile ostotilausta, joka toimii kuten Odoo 20:ssä.",
        ),
    },
    "/training": {
        "website_meta_title": (
            "Odoo trainings and other presentations – Ye Yint Myint Lwin",
            "Pitämäni Odoo-koulutukset ja muut esitykset – Ye Yint Myint Lwin",
        ),
        "website_meta_description": (
            "Odoo trainings I gave my colleagues in 2021 and 2022: purchasing, inventory, access rights and hosting on AWS. With original slides, and the main steps of two trainings in Odoo 20.",
            "Odoo-koulutukset, jotka pidin kollegoilleni vuosina 2021 ja 2022: ostot, varasto, käyttöoikeudet ja Odoo AWS:ssä. Alkuperäisiä dioja ja kahden koulutuksen päävaiheet Odoo 20:ssä.",
        ),
    },
    "/privacy": {
        "website_meta_title": (
            "Privacy – Ye Yint Myint Lwin",
            "Tietosuoja – Ye Yint Myint Lwin",
        ),
        "website_meta_description": (
            "What this site records about a visit, and what happens when you write to me.",
            "Mitä tämä sivusto tallentaa käynnistä ja mitä tapahtuu, kun kirjoitat minulle.",
        ),
    },
    "/blog": {
        "website_meta_title": (
            "Notes on Odoo – Ye Yint Myint Lwin",
            "Kirjoituksia Odoosta – Ye Yint Myint Lwin",
        ),
        "website_meta_description": (
            "How access rights changed from Odoo 15 to Odoo 20, with purchase orders as the example.",
            "Miten käyttöoikeudet muuttuivat Odoo 15:stä Odoo 20:een. Esimerkkinä ovat ostotilaukset.",
        ),
    },
}

# Odoo 20 fills these in for its own pages, so they count as "not set"
STOCK_TEXTS = {
    "This is the homepage of the website",
    "This is the privacy policy page of the website",
}


def _image(name):
    """An image of this module, as the base64 text that Binary fields accept."""
    with file_open("website_portfolio_yyml/static/src/img/" + name, "rb") as f:
        return base64.b64encode(f.read()).decode()


class Website(models.Model):
    _inherit = "website"

    @api.model
    def _portfolio_setup(self):
        """Runs on every install and upgrade of the module (see data/setup.xml).

        Adds Finnish next to English on every website, loads the standard
        Finnish translations, and sets the menu order, the texts and picture for
        search engines and shared links, and the blog's name and covers.
        """
        Lang = self.env["res.lang"].with_context(active_test=False)
        english = self.env.ref("base.lang_en")
        finnish = Lang.search([("code", "=", "fi_FI")], limit=1)
        if not finnish.active:
            finnish.active = True
            self.env["ir.module.module"]._load_module_terms(
                ["base", "web", "website", "portal", "website_blog"], ["fi_FI"])

        favicon = _image("logo/favicon.png")
        for website in self.search([]):
            website.favicon = favicon
            # The picture shown when a page is shared, instead of Odoo's grey "Your logo"
            if not website.social_default_image:
                website.social_default_image = _image("share.png")
            if website.logo.content == self._default_logo().content:
                website.logo = favicon
            website.language_ids = [(4, english.id), (4, finnish.id)]
            if not website.default_lang_id:
                website.default_lang_id = english
            for menu in website.menu_id.child_id:
                if menu.url in MENU_ORDER:
                    menu.sequence = MENU_ORDER[menu.url]
                if menu.url == "/blog" and menu.name == "Blog":
                    menu.name = "Notes"
                if menu.url in MENU_FI:
                    menu.update_field_translations("name", {"fi_FI": MENU_FI[menu.url]})

        def fill_seo(url, record):
            for field, (english_text, finnish_text) in SEO[url].items():
                if not record[field] or record[field] in STOCK_TEXTS:
                    record[field] = english_text
                    record.update_field_translations(field, {"fi_FI": finnish_text})

        for page in self.env["website.page"].search([("url", "in", list(SEO))]):
            fill_seo(page.url, page.view_id)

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
        if blog:
            fill_seo("/blog", blog)
        if blog and blog.name in ("Our blog", "Notes"):
            for field, (english_text, finnish_text) in BLOG_TEXTS.items():
                blog[field] = english_text
                blog.update_field_translations(field, {"fi_FI": finnish_text})
            # Plain banner instead of Odoo's stock beach photo, unless one was chosen in the builder.
            cover = json.loads(blog.cover_properties or "{}")
            if cover.get("background-image", "none") in ("none", "url('/website_blog/static/src/img/cover_6.webp')"):
                blog.cover_properties = json.dumps(BLOG_BANNER)

        # Blog author avatar: the post author is the company partner, so give it the Ye logo
        # instead of the "Your logo" placeholder. A logo set by hand stays.
        company = self.env.company
        if company.uses_default_logo:
            company.logo = favicon
