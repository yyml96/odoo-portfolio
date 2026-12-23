"""Preview the module's pages without Odoo.

    python3 tools/preview.py             the module, on http://localhost:8123
    python3 tools/preview.py --online    the files made by build_online.py

Each page is fetched from the live site once, so the header, Odoo's own CSS and
JavaScript are the real ones. The page body, the text of the first post, footer,
menu, styles and script are then replaced with the ones in this repository. Nothing is sent to the live site
except ordinary page requests.
"""

import csv
import mimetypes
import re
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_online  # noqa: E402
import portfolio as pf  # noqa: E402

LIVE = "https://yeyintmyintlwin.odoo.com"
ONLINE = "--online" in sys.argv
ARGS = [arg for arg in sys.argv[1:] if not arg.startswith("--")]
PORT = int(ARGS[0]) if ARGS else 8123
CACHE = {}

# Pages built here. Other pages keep their live body.
PAGES = {"/": "homepage", "/training": "training", "/privacy": "privacy"}
FIRST_POST = re.compile(r"/blog/[^/]+/[^/]+-1")  # Odoo ends a post's address with its number
# The menu, as the module sets it up: (URL, English, Finnish)
NAMES = {"/blog": "Notes", **{url: name for name, url, _sequence in pf.constant("hooks.py", "MENU_ITEMS")}}
ORDER = pf.constant("models/website.py", "MENU_ORDER")
FINNISH = pf.constant("models/website.py", "MENU_FI")
MENU = [(url, NAMES[url], FINNISH[url]) for url in sorted(ORDER, key=ORDER.get)]


def fetch(path):
    """GET from the live site, cached for the life of the server."""
    if path not in CACHE:
        request = urllib.request.Request(LIVE + path, headers={"User-Agent": "portfolio-preview"})
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                CACHE[path] = (response.status, response.headers.get_content_type(), response.read())
        except urllib.error.HTTPError as error:
            CACHE[path] = (error.code, error.headers.get_content_type(), error.read())
    return CACHE[path]


def menu_html(html, lang):
    """Swap the items of the live header menus (desktop and mobile) for the new ones."""
    prefix = "/fi" if lang == "fi" else ""

    def items(match):
        menu = match.group(0)
        sample = re.search(r'<li[^>]*role="presentation".*?</li>', menu, re.S)
        if not sample:
            return menu
        entries = []
        for url, english, finnish in MENU:
            entry = re.sub(r'href="[^"]*"', 'href="%s%s"' % (prefix, url), sample.group(0), count=1)
            entry = re.sub(r"<span>.*?</span>", "<span>%s</span>" % (finnish if lang == "fi" else english), entry, count=1, flags=re.S)
            entries.append(entry if url.startswith("/#") else entry.replace(" active", ""))
        return menu[:sample.start()] + "".join(entries) + "</ul>"

    return re.sub(r'<ul[^>]*role="menu"[^>]*class="[^"]*top_menu[^"]*".*?</ul>', items, html, flags=re.S)


def repository_parts():
    """Head, script, page bodies, first post and footer from this repository, not translated yet."""
    if ONLINE:
        def rows(name):
            with open(build_online.OUT / name, encoding="utf-8-sig", newline="") as table:
                return list(csv.DictReader(table))

        website = rows("website.csv")[0]
        head, script = website["custom_code_head"], website["custom_code_footer"]
        catalogue = pf.finnish(build_online.OUT / "fi.po")
        views = {row["id"][len(build_online.XMLID):]: ET.fromstring(row["arch_base"]) for row in rows("views.csv")}
        pages, footer = {name: views[name] for name in PAGES.values()}, views["footer"]
        post = rows("post.csv")[0]["content"]
    else:
        (head, script), catalogue = build_online.code(), pf.finnish()
        pages = {name: pf.template(*build_online.PAGES[name][:2]) for name in PAGES.values()}
        footer = pf.template("views/layout.xml", "footer")
        post = build_online.post()["content"]

    def find(root, element_id):
        return next(node for node in root.iter("div") if node.get("id") == element_id)

    fonts = "".join(pf.to_html(link) for link in pf.template("views/layout.xml", "fonts").iter("link"))
    return fonts + head, script, {name: find(root, "wrap") for name, root in pages.items()}, ET.fromstring(post), find(footer, "footer"), catalogue


def render(path):
    lang = "fi" if path == "/fi" or path.startswith("/fi/") else "en"
    base = (path[3:] or "/") if lang == "fi" else path
    status, kind, body = fetch(path)
    if kind != "text/html":
        return status, kind, body
    html = body.decode()

    head, script, pages, post, footer, catalogue = repository_parts()
    # Out with what the live site has of its own
    html = re.sub(r'<(style|script) id="portfolio-.*?</\1>', "", html, flags=re.S)
    html = html.replace("</head>", head + "</head>", 1)

    def translated(node):
        missing = []
        node = pf.localise(node, lang, missing, catalogue)
        for term in missing:
            print("  not in Finnish yet (%s): %s" % (base, term[:90]))
        return pf.to_html(node)

    if base in PAGES:
        wrap = translated(pages[PAGES[base]])
        html = re.sub(r"(<main[^>]*>).*?(</main>)", lambda m: m.group(1) + wrap + m.group(2), html, flags=re.S)
    if FIRST_POST.fullmatch(base):
        text = translated(post)
        html = re.sub(r'(<div class="o_wblog_post_content_field">).*?(</div>\s*<div id="o_wblog_post_content_footer")', lambda m: m.group(1) + text + m.group(2), html, flags=re.S)
    markup = translated(footer).replace(' t-ignore="true"', "").replace(' t-if="not no_footer"', "")
    html = re.sub(r'<div id="footer".*?(?=<div class="o_footer_copyright)', lambda m: markup, html, flags=re.S)
    html = menu_html(html, lang)
    html = html.replace("</body>", script + "</body>", 1)
    html = html.replace(LIVE, "")
    return status, "text/html; charset=utf-8", html.encode()


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = self.path.split("#")[0]
        plain = path.split("?")[0]
        try:
            if plain.startswith(pf.STATIC_PREFIX):
                status, kind, body = self.file(pf.MODULE / "static" / plain[len(pf.STATIC_PREFIX):])
            elif plain.startswith(("/web/", "/website/", "/website_blog/")) and plain != "/web/login":
                status, kind, body = fetch(path)
            else:
                status, kind, body = render(plain.rstrip("/") or "/")
        except Exception as error:  # show the problem in the browser instead of a blank page
            status, kind, body = 500, "text/plain; charset=utf-8", repr(error).encode()
            print("ERROR", path, repr(error))
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    @staticmethod
    def file(path):
        if not path.is_file():
            return 404, "text/plain", b"not found"
        kind = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        if kind.startswith("text/"):
            kind += "; charset=utf-8"
        return 200, kind, path.read_bytes()

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    mimetypes.add_type("image/webp", ".webp")
    mimetypes.add_type("font/woff2", ".woff2")
    print("Preview on http://localhost:%d (shell from %s)" % (PORT, LIVE), flush=True)
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
