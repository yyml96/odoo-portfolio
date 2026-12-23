"""Write the files for the Odoo Online site to deploy/odoo-online/.

    python3 tools/build_online.py

Odoo Online has no custom modules, so the same site is put there with files that
Odoo's own import screens read: one CSV per kind of record, and a translation file.
This script makes them from the module, so the module stays the only place to edit.
docs/odoo-online.md says which file goes where.
"""

import copy
import csv
import io
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import portfolio as pf  # noqa: E402

OUT = pf.ROOT / "deploy" / "odoo-online"
FILES = json.loads((OUT / "files.json").read_text(encoding="utf-8"))  # module file -> address on the live site
XMLID = "__custom__.portfolio_"  # external IDs of the live records, listed in external_ids.csv
WEBSITE, BLOG = "base.default_website", "website_blog.blog_blog_1"  # external IDs that Odoo gave

# The menu: URL -> name in the external ID
MENU = {"/#work": "work", "/#projects": "projects", "/training": "training", "/blog": "notes", "/#about": "about"}

# The blog itself. /blog would forward to it, and lose the /fi of a Finnish visitor on the way
BLOG_URL = "/blog/notes-1"

# The live pages: name -> (view file, template id, text around the body)
PAGES = {
    "homepage": ("views/homepage.xml", "portfolio_homepage", '<t name="Homepage" t-name="website.homepage">\n    <t t-call="website.layout" pageName.f="homepage">\n%s\n    </t>\n</t>'),
    "training": ("views/training_page.xml", "training", '<t name="Training sessions" t-name="website.portfolio_training">\n    <t t-call="website.layout">\n        <t t-set="pageName" t-value="\'training\'"/>\n%s\n    </t>\n</t>'),
    "privacy": ("views/privacy_page.xml", "privacy", '<t name="Privacy Policy" t-name="website.privacy_policy">\n    <t t-call="website.layout">\n%s\n    </t>\n</t>'),
}
# On Odoo Online the fonts are added in the theme settings, and Odoo serves them itself
FONTS = (
    ("The typefaces come from Google Fonts, which sees your IP address when they load.", "The typefaces are served by this site itself, not by Google."),
    ("Fontit ladataan Google Fontsista, joka näkee IP-osoitteesi latauksen yhteydessä.", "Fontit ladataan tältä sivustolta, ei Googlelta."),
)

# Words of Odoo's own blog page that Odoo has no Finnish for: (view, English, Finnish)
ODOO_WORDS = (
    ("website_blog.opt_blog_post_toc_display", "On this page", "Tällä sivulla"),
    ("website_blog.blog_post_content_mobile_toc", "Table of contents", "Sisällys"),
    ("website_blog.post_published_info", "(Updated", "(Päivitetty"),
)


def live_url(url):
    """The live address of a module file, or of the blog."""
    if url == "/blog":
        return BLOG_URL
    if not url.startswith(pf.STATIC_PREFIX):
        return url
    return FILES[url[len(pf.STATIC_PREFIX) + len("src/"):]]


def online(node):
    """Point the links and pictures below ``node`` to the live files."""
    for attribute in ("href", "src"):
        if node.get(attribute):
            node.set(attribute, live_url(node.get(attribute)))
    for text in ("text", "tail"):
        if getattr(node, text):
            setattr(node, text, getattr(node, text).replace(*FONTS[0]))
    for child in node:
        online(child)
    return node


def footer():
    """The whole footer view, which replaces the stock footer."""
    return copy.deepcopy(next(iter(pf.template("views/layout.xml", "footer"))))


def script(template_id):
    """The text of a script that views/layout.xml puts in <head>."""
    return next(pf.template("views/layout.xml", template_id).iter("script")).text.strip()


def code():
    """The site-wide code: (end of <head>, end of <body>)."""
    css = (pf.MODULE / "static/src/css/portfolio.css").read_text(encoding="utf-8")
    javascript = (pf.MODULE / "static/src/js/portfolio.js").read_text(encoding="utf-8")
    return (
        '<script id="portfolio-early">%s</script>\n<script id="portfolio-person" type="application/ld+json">\n%s\n</script>\n<style id="portfolio-css">\n%s</style>\n'
        % (script("early"), script("person"), css),
        '<script id="portfolio-js">\n%s</script>\n' % javascript,
    )


def views():
    """Name -> source of each page and of the footer."""
    result = {"footer": "<data>%s</data>\n" % pf.to_xml(online(footer())).strip()}
    for name, (view, template_id, wrapper) in PAGES.items():
        result[name] = wrapper % pf.to_xml(online(pf.page_body(view, template_id))).strip() + "\n"
    return result


def post():
    """The first blog post: field -> value, with live addresses."""
    fields = {node.get("name"): node for node in ET.parse(pf.MODULE / "data/blog_post.xml").getroot().iter("field")}
    cover = json.loads(fields["cover_properties"].text)
    address = re.search(r"'(.*)'", cover["background-image"]).group(1)
    cover["background-image"] = "url('%s')" % live_url(address)
    values = {name: fields[name].text for name in ("name", "subtitle", "teaser_manual", "seo_name", "website_meta_description")}
    content = pf.to_xml(fields["content"][0]).strip()
    return {**values, "cover_properties": json.dumps(cover), "content": content}


def tables():
    """File name -> rows, one file for each of Odoo's import screens."""
    seo = pf.constant("models/website.py", "SEO")
    names = {url: name for name, url, _sequence in pf.constant("hooks.py", "MENU_ITEMS")}
    blog = pf.constant("models/website.py", "BLOG_TEXTS")
    names["/blog"] = blog["name"][0]
    head, body = code()
    urls = {"homepage": "/", "training": "/training", "privacy": "/privacy"}

    def meta(url):
        return {field: seo.get(url, {}).get(field, ("",))[0] for field in ("website_meta_title", "website_meta_description")}

    def both(texts):
        """A column for each language: Odoo made the blog itself, and fi.po does not replace texts in such records."""
        return {field + column: text for field, pair in texts.items() for column, text in zip(("", "@fi_FI"), pair)}

    return {
        "views.csv": [{"id": XMLID + name, "arch_base": source, **meta(urls.get(name))} for name, source in views().items()],
        "website.csv": [{"id": WEBSITE, "custom_code_head": head, "custom_code_footer": body}],
        "menu.csv": [
            {"id": XMLID + "menu_" + MENU[url], "name": names[url], "url": live_url(url), "sequence": sequence}
            for url, sequence in pf.constant("models/website.py", "MENU_ORDER").items()
        ],
        "blog.csv": [{"id": BLOG, **both(blog), **both(seo["/blog"]), "cover_properties": json.dumps(pf.constant("models/website.py", "BLOG_BANNER"))}],
        "post.csv": [{"id": XMLID + "post", **post()}],
    }


def to_csv(rows):
    text = io.StringIO()
    writer = csv.DictWriter(text, rows[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return text.getvalue()


def translations():
    """Entries (reference, English, Finnish) for the live records."""
    catalogue = pf.finnish()
    catalogue[pf.term_key(FONTS[0][1])] = FONTS[1][1]
    entries, missing = [], []

    def terms(reference, node):
        for term in pf.terms(node):
            finnish = pf.in_finnish(term, catalogue)
            if finnish is None:
                missing.append(term)
            else:
                # Also when it is the same in Finnish: Odoo may have carried an older text over
                entries.append(("model_terms:" + reference, term, finnish))

    for name, source in views().items():
        terms("ir.ui.view,arch_db:%s%s" % (XMLID, name), ET.fromstring(source))
    records = {"/": ("ir.ui.view", XMLID + "homepage"), "/training": ("ir.ui.view", XMLID + "training"),
               "/privacy": ("ir.ui.view", XMLID + "privacy")}
    for url, fields in pf.constant("models/website.py", "SEO").items():
        for field, (english, finnish) in fields.items() if url in records else ():
            entries.append(("model:%s,%s:%s" % (records[url][0], field, records[url][1]), english, finnish))
    for url, finnish in pf.constant("models/website.py", "MENU_FI").items():
        english = next(row["name"] for row in tables()["menu.csv"] if row["url"] == live_url(url))
        entries.append(("model:website.menu,name:%smenu_%s" % (XMLID, MENU[url]), english, finnish))
    for field, value in post().items():
        if field == "content":
            terms("blog.post,content:%spost" % XMLID, ET.fromstring("<div>%s</div>" % value))
        elif field != "cover_properties":
            entries.append(("model:blog.post,%s:%spost" % (field, XMLID), value, catalogue[pf.term_key(value)]))
    for view, english, finnish in ODOO_WORDS:
        entries.append(("model_terms:ir.ui.view,arch_db:" + view, english, finnish))
    if missing:
        sys.exit("No Finnish for:\n  " + "\n  ".join(missing))
    return entries


def po(entries):
    """A PO file with one entry per English text."""
    grouped = {}
    for reference, english, finnish in entries:
        grouped.setdefault((english, finnish), []).append(reference)
    quote = lambda text: '"%s"' % text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")  # noqa: E731
    blocks = ['msgid ""\nmsgstr ""\n"Language: fi\\n"\n"Content-Type: text/plain; charset=UTF-8\\n"\n']
    for (english, finnish), references in sorted(grouped.items()):
        lines = "".join("#: %s\n" % reference for reference in references)
        blocks.append("#. module: __custom__\n%smsgid %s\nmsgstr %s\n" % (lines, quote(english), quote(finnish)))
    return "\n".join(blocks)


def main():
    files = {name: to_csv(rows) for name, rows in tables().items()}
    files["fi.po"] = po(translations())
    for name, content in files.items():
        # The mark at the start of a CSV tells Odoo it is UTF-8; it guesses wrong on short files
        (OUT / name).write_text(content, encoding="utf-8-sig" if name.endswith(".csv") else "utf-8", newline="\n")
        print("%-14s %6d bytes" % (name, len(content.encode())))


if __name__ == "__main__":
    main()
