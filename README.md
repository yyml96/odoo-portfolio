# Portfolio website on Odoo

Personal portfolio for Ye Yint Myint Lwin, built on Odoo Website (Community, targeting Odoo 20). Content comes from the Master CV.

There are two ways to build it:

| Route | What it is | Where |
| --- | --- | --- |
| Custom module | Odoo module with QWeb pages, SCSS and an install hook. Runs on self-hosted Odoo or Odoo.sh, and doubles as a GitHub project. | `addons/website_portfolio_yyml/` |
| Odoo Online builder | Same site built by drag-and-drop on a hosted `*.odoo.com` site. No code. | [docs/odoo-online-builder-guide.md](docs/odoo-online-builder-guide.md) |

## What the module adds

- **Homepage** (`/`): hero with profile photo (`static/src/img/profile.jpg`, 4:5 portrait), About, Experience timeline, Projects cards, Skills, Education and certifications, Contact. It replaces the stock homepage body; all sections stay editable in the website builder.
- **Training page** (`/training`): the 24 internal training sessions as a table.
- **Menus**: Home, About, Experience, Projects, Skills, Training, Blog, Contact (added to every website on install; the stock "Contact us" item is removed). Finnish menu names and the menu order are kept in `models/website.py`.
- **Selected presentations** (homepage, under Projects): Odoo Access Rights, Odoo Community on AWS and Odoo Purchase. Each card leads with slides from the original decks (`static/src/img/decks/original/`: company logo, name and watermark removed, colleagues' names blurred, no slides with server details), followed by the same setups recreated on Odoo 20 with demo data (`static/src/img/decks/`) and a diagram of the AWS setup. The original decks are kept out of git (`decks/` is ignored).
- **Purchase flow** (homepage): four clickable steps, from request for quotation to vendor bill, with Odoo 20 screenshots.
- **Access rights demo** (homepage): five clickable steps following one purchase clerk on Odoo 20, from his user settings to the access error when he tries to create a product.
- **AI portraits** (homepage): prompt-only versus LoRA results from the thesis, with identity scores (`static/src/img/thesis/`).
- **CV download**: `static/src/doc/Ye_Yint_Myint_Lwin_CV.pdf`, linked from the hero, contact section and footer. It has no phone number; regenerate it when the CV changes.
- **Blog** (`/blog`, "Notes"): adds Odoo's Blog app with a first post on Odoo 20 access rights (`data/blog_post.xml`). The post is created once; edit it in the website builder afterwards.
- **Finnish version** (`/fi`): Finnish is switched on for every website, with a language switcher in the header. Translations live in `i18n/fi.po`; menu names are set in `models/website.py`. Have a native speaker check the text.
- **Footer**: "Built with Odoo 20" links to this repository, `github.com/yyml96/odoo-portfolio`.
- **Styles**: `static/src/scss/portfolio.scss`, scoped to `.o_portfolio`.

## Version

Current version: **0.1.0** (module version `20.0.0.1.0`), the first public version. Changes are listed in [CHANGELOG.md](CHANGELOG.md).

## Run it locally

Needs Docker Desktop running. The database is called `portfolio` (`config/odoo.conf` only serves that one).

First time only — create the database with the module installed:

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

If an upgrade doesn't show your file changes (or Finnish translations) on the homepage, Odoo is keeping a website-specific copy of the page that it thinks was edited in the builder. Ask me to reset it, or reset the page from the website editor.

Note: text you change in the website builder is saved in the database. Upgrading the module does not overwrite it, but rebuilding the database from scratch does.

## Deploying

- **Odoo.sh**: push this repository (with `addons/website_portfolio_yyml` at the repo root or in a submodule) and install the module on the branch.
- **Own server** (for example AWS Lightsail): Odoo 20 + PostgreSQL, the module on the addons path, Nginx in front with HTTPS. Set a strong `admin_passwd` and `list_db = False` in `odoo.conf`.

## Content left out until confirmed

These items in the Master CV still carry `[add date]` or `[confirm]` notes, so they are not on the site yet:

- Waaneiza Expense training module (which parts you wrote)
- Menu-hiding module by Cybrosys (installed or adapted, not written)
- Odoo tutorial videos, Purchase KPI sheet, User Access Groups deck (dates)
- WordPress client sites KSL and PMM (URLs, and the clients' consent to be named)
- Thesis repository link

The Azure certification uses the CV's wording, "Microsoft Certified: Azure Administrator". If you hold a Kajaani UAS course certificate rather than the Microsoft exam, change it to "Azure Administrator course (Kajaani UAS, 11/2025)" in `views/homepage.xml` and the builder guide.
