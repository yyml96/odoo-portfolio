"""Shared helpers for the preview server and the Odoo Online build.

Standard library only. The module's XML views and i18n/fi.po stay the single
source; these helpers read them the way Odoo does, so the Finnish pages and the
Odoo Online files always match what the installed module would show.
"""

import ast
import copy
import re
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODULE = ROOT / "addons" / "website_portfolio_yyml"
STATIC_PREFIX = "/website_portfolio_yyml/static/"


def constant(path, name):
    """The value of a literal constant in one of the module's Python files."""
    for node in ast.parse((MODULE / path).read_text(encoding="utf-8")).body:
        if isinstance(node, ast.Assign) and node.targets[0].id == name:
            return ast.literal_eval(node.value)
    raise LookupError(name)


# ---------------------------------------------------------------------------
# Translation terms: a port of odoo/tools/translate.py (20.0), so the msgids
# found here are the ones Odoo looks up.
# ---------------------------------------------------------------------------
SKIPPED_ELEMENTS = {"script", "style", "title"}
TRANSLATED_ELEMENTS = {
    "abbr", "b", "bdi", "bdo", "br", "cite", "code", "data", "del", "dfn", "em",
    "font", "i", "ins", "kbd", "keygen", "mark", "math", "meter", "output",
    "progress", "q", "ruby", "s", "samp", "small", "span", "strong", "sub",
    "sup", "time", "u", "var", "wbr", "text",
}
TRANSLATED_ATTRS = {
    "string", "add-label", "help", "sum", "avg", "confirm", "placeholder", "alt",
    "title", "aria-label", "aria-keyshortcuts", "aria-placeholder",
    "aria-roledescription", "aria-valuetext", "value_label", "data-tooltip",
    "label", "confirm-label", "cancel-label", "confirm-title",
}


def _nonspace(text):
    return bool(text) and bool(text.replace("\ufeff", "").strip())


def _inline(node):
    return "o_translate_inline" in node.get("class", "").split()


def _translatable(node, force=False):
    force = force or _inline(node)
    return (
        (force or node.tag in TRANSLATED_ELEMENTS)
        and not any(key.startswith("t-") or key == "groups" or key.endswith(".translate") for key in node.attrib)
        and all(_translatable(child, force) for child in node)
    )


def _hastext(node, pos=0, force=False):
    force = force or _inline(node)
    return _nonspace(node[pos - 1].tail if pos else node.text) or (
        pos < len(node)
        and _translatable(node[pos], force)
        and (
            any(val and key in TRANSLATED_ATTRS for key, val in node[pos].attrib.items())
            or _hastext(node[pos], 0, force)
            or _hastext(node, pos + 1, force)
        )
    )


def translate(node, callback):
    """Pass every translatable term of ``node`` to ``callback``, in place."""
    if not isinstance(node.tag, str) or node.tag in SKIPPED_ELEMENTS:
        return node
    pos = 0
    while True:
        if _hastext(node, pos):
            div = ET.Element("div")
            div.text = (node[pos - 1].tail if pos else node.text) or ""
            while pos < len(node) and _translatable(node[pos], _inline(node)):
                child = node[pos]
                node.remove(child)
                div.append(child)
            content = ET.tostring(div, encoding="unicode")[5:-6]
            original = content.strip()
            translated = callback(original)
            if translated and translated != original:
                div = ET.fromstring("<div>%s</div>" % content.replace(original, translated))
            if pos:
                node[pos - 1].tail = div.text
            else:
                node.text = div.text
            for child in list(div):
                node.insert(pos, child)
                pos += 1
        if pos >= len(node):
            break
        translate(node[pos], callback)
        pos += 1
    if "t-call" not in node.attrib:
        for key, val in list(node.attrib.items()):
            if (key in TRANSLATED_ATTRS or key.endswith(".translate")) and _nonspace(val):
                node.set(key, callback(val.strip()) or val)
    return node


def terms(node):
    """All translatable terms of ``node``, in document order, without duplicates."""
    found = []
    translate(copy.deepcopy(node), lambda term: found.append(term))
    return list(dict.fromkeys(found))


_WS = re.compile(r"\s+")


def term_key(term):
    """Terms are compared with whitespace collapsed; source line breaks do not matter."""
    return _WS.sub(" ", term).strip()


# ---------------------------------------------------------------------------
# PO files
# ---------------------------------------------------------------------------
_PO_STRING = re.compile(r'^"(.*)"$')
_PO_ESCAPES = {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}


def _po_unescape(text):
    return re.sub(r'\\(.)', lambda m: _PO_ESCAPES.get(m.group(1), m.group(1)), text)


def read_po(path):
    """Entries of a PO file as dicts with ``refs``, ``msgid`` and ``msgstr``."""
    entries, entry, field = [], None, None
    for raw in path.read_text(encoding="utf-8").splitlines() + [""]:
        line = raw.strip()
        if not line:
            if entry and "msgid" in entry:
                entries.append(entry)
            entry, field = None, None
            continue
        entry = entry or {"refs": []}
        if line.startswith("#:"):
            entry["refs"].append(line[2:].strip())
        elif line.startswith("#"):
            continue
        elif line.startswith(("msgid ", "msgstr ")):
            field, _, rest = line.partition(" ")
            entry[field] = _po_unescape(_PO_STRING.match(rest).group(1))
        elif field:
            entry[field] += _po_unescape(_PO_STRING.match(line).group(1))
    return entries


def finnish(path=MODULE / "i18n" / "fi.po"):
    """Finnish translations, keyed by whitespace-collapsed English term."""
    return {
        term_key(entry["msgid"]): entry["msgstr"]
        for entry in read_po(path)
        if entry["msgid"] and entry.get("msgstr")
    }


def in_finnish(term, catalogue):
    """The Finnish for a term, or None. Numbers, dates and amounts need no entry."""
    has_letters = re.search(r"[^\W\d_]", re.sub(r"<[^>]+>", "", term))
    return catalogue.get(term_key(term), None if has_letters else term)


# ---------------------------------------------------------------------------
# Views
# ---------------------------------------------------------------------------
def template(path, template_id):
    """The <template> with this id from one of the module's view files."""
    for node in ET.parse(MODULE / path).getroot().iter("template"):
        if node.get("id") == template_id:
            return node
    raise LookupError("%s: no template %r" % (path, template_id))


def page_body(path, template_id):
    """The <div id="wrap"> of a page template."""
    for node in template(path, template_id).iter("div"):
        if node.get("id") == "wrap":
            for child in node.iter():
                if child.tag == "t" or any(key.startswith("t-") for key in child.attrib):
                    raise ValueError("%s: with a t- attribute in the page, Odoo's editor takes no new blocks" % path)
            return copy.deepcopy(node)
    raise LookupError("%s: %s has no #wrap" % (path, template_id))


def localise(node, lang, missing=None, catalogue=None):
    """Translate ``node`` in place when ``lang`` is "fi"; collect untranslated terms."""
    if lang != "fi":
        return node
    catalogue = finnish() if catalogue is None else catalogue

    def lookup(term):
        found = in_finnish(term, catalogue)
        if found is None and missing is not None:
            missing.append(term_key(term))
        return found

    return translate(node, lookup)


def to_html(node):
    """HTML serialisation (void elements unclosed, others never self-closed)."""
    return ET.tostring(node, encoding="unicode", method="html")


def to_xml(node):
    """XML serialisation, for pasting into Odoo's HTML editor."""
    return ET.tostring(node, encoding="unicode", short_empty_elements=True)
