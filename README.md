# Portfolio website on Odoo

The portfolio of Ye Yint Myint Lwin, in English and Finnish: https://yeyintmyintlwin.odoo.com

It is a website module for Odoo 20, and visitors can try Odoo on the homepage: a purchase order to confirm, receive and bill, and an access list that says who may touch a purchase order.

| Where it runs | How it gets there |
| --- | --- |
| Odoo Online (the live site) | Odoo Online takes no custom modules, so `tools/build_online.py` turns the module into files for Odoo's import screens. See [docs/odoo-online.md](docs/odoo-online.md). |
| Self-hosted Odoo 20 or Odoo.sh | Install the module, `addons/website_portfolio_yyml/`. See below. |

## What is on the site

- **Homepage** (`/`)
  - A purchase order. Visitors choose how much arrives, and Odoo's question about a backorder, the two statuses and the draft bill follow from that. The pictures under it show the same order in Odoo's public Odoo 20 demo.
  - The Odoo project at Waaneiza, told as the questions it had to answer: what works without custom code, who may see what, who builds the rest, whether people will know how to use it, and where it runs.
  - An access list from Odoo 20. Pick a person, an action and an order, and see which lines decide.
  - Work experience, skills, studies, other projects and contact.
- **Training** (`/training`): three Odoo trainings up close, with original slides next to the same steps in Odoo 20, and a table of all 24 presentations with a topic filter that starts on Odoo.
- **Notes** (`/blog`): Odoo's Blog app with a first post on access rights in Odoo 15 and 20. The post is created once; edit it in the website builder afterwards.
- **Privacy** (`/privacy`): what the site records. Read it again when you add something that collects data, such as a contact form or analytics.
- **CV**: `static/src/doc/Ye_Yint_Myint_Lwin_CV.pdf`, without a phone number. Its source is in `cv/`.
- **Finnish** (`/fi`) for all of it.

In the original slides, the company's logo and name and the watermark are removed, colleagues' names are blurred, and slides with server details are left out. The decks themselves are kept out of git (`decks/` is ignored).

## The rules behind the demos

The demos run in the visitor's browser, without an Odoo database behind them. They follow the same rules as Odoo 20:

- **Receipt status** looks at receipts, not at quantities. An order whose receipts are all done is "Fully Received", also when a backorder was declined and some items never came (`_compute_receipt_status` in `purchase_stock`).
- **Billing status** compares what was received with what was billed, and a draft bill already counts. An order can be "Fully Billed" while a backorder is still open, and goes back to "Waiting Bills" when the rest arrives (`_get_invoiced` in `purchase`; the products are billed on [received quantities](https://www.odoo.com/documentation/20.0/applications/inventory_and_mrp/purchase/manage_deals/control_bills.html)).
- **More than ordered** may be received. Odoo records it and expects a bill for all of it.
- **The button is "Upload Bill"**. "Create Bill" left the order form after Odoo 18. In Odoo it asks for the vendor's file first; the demo skips the file.
- **Statuses** and the columns Received and Billed appear once the order is confirmed, as on Odoo's form.
- **Access** adds up the permissions of all the user's groups. A line without a group is a restriction: it applies to everyone, whatever the permissions say; for companies it looks at the ones switched on in the user's company menu. No matching permission means no access ([`ir.access`](https://www.odoo.com/documentation/20.0/developer/reference/backend/security.html)).
- **What the demo simplifies**: with two receipts, Odoo's Receive opens a list of them, while the demo opens the one that is still open. In Odoo, Buyer and Billing Status are on the Other Info tab. Upload Bill also stays on a finished order, where the demo hides it. Pressed before anything has arrived, it makes a bill with 0 on every line and sets the order to Fully Billed.

## Where to find what

In `addons/website_portfolio_yyml/`:

| File | What it holds |
| --- | --- |
| `views/homepage.xml`, `views/training_page.xml`, `views/privacy_page.xml` | The pages, with every sentence the demos can say. What is visible in the website builder can be edited there. |
| `views/layout.xml` | Header, footer, fonts, a line of script that prevents a jump while the page loads, and data about the person for search engines |
| `static/src/css/portfolio.css` | Styles: one plain CSS file, scoped to `.o_portfolio` where it can be |
| `static/src/js/portfolio.js` | The demos, the filter, the picture viewer and the contact button on phones. No framework. |
| `i18n/fi.po` | Finnish |
| `hooks.py`, `models/website.py` | Menus, languages, page titles and descriptions, share picture, blog name and covers |
| `static/src/img/order/`, `static/src/img/decks/` | Screenshots from Odoo's public demo and slides from the trainings. The training page shows a part of each: `--x`, `--y` and `--s` (left, top and width of the part) in the page say which. |
| `data/` | The first post, and the redirect from `/contactus` to the contact section |

And next to it: `tools/` (preview and build), `deploy/odoo-online/` (the files for the live site) and `cv/`.

## See the pages without Odoo

Needs only Python 3 and an internet connection, because the header and Odoo's own styles come from the live site:

```bash
python3 tools/preview.py
```

Then open http://localhost:8123. Changes to the module show after a reload.

## Run it in Odoo

Versions 0.2.0 to 0.2.2 were tested on Odoo Online, not yet in a self-hosted Odoo 20. Install it locally before you deploy it that way.

Needs Docker Desktop running. The database is called `portfolio` (`config/odoo.conf` only serves that one).

First time only: create the database with the module installed.

```bash
docker compose run --rm odoo odoo -d portfolio -i website_portfolio_yyml --stop-after-init
```

Then start Odoo and open http://localhost:8069:

```bash
docker compose up -d
```

The site has no "Sign in" link. To edit pages, go to http://localhost:8069/web/login (local login `admin`, password `admin`; change it under Settings → Users).

After editing the module's files, apply the changes:

```bash
docker compose stop odoo && docker compose run --rm odoo odoo -d portfolio -u website_portfolio_yyml --stop-after-init && docker compose start odoo
```

Text you change in the website builder is saved in the database, as a copy of the page for this website. Upgrading the module does not touch that copy, so the page no longer follows the files. To go back to the files, delete the copy under Settings → Technical → Views (developer mode), the one with a website filled in.

## Deploying the module

- **Odoo.sh**: push this repository (with `addons/website_portfolio_yyml` at the repo root or in a submodule) and install the module on the branch.
- **Own server** (for example AWS Lightsail): Odoo 20 + PostgreSQL, the module on the addons path, Nginx in front with HTTPS. Set a strong `admin_passwd` and `list_db = False` in `odoo.conf`.

## Version

Current version: **0.2.2** (module version `20.0.0.2.2`). Changes are listed in [CHANGELOG.md](CHANGELOG.md).
