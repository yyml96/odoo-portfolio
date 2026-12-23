# Updating the live site on Odoo Online

The live site, https://yeyintmyintlwin.odoo.com, runs on Odoo Online, which does not take custom modules. It gets the same pages as the module through files that Odoo's own import screens read. `tools/build_online.py` makes those files from the module, so the module stays the only place to edit.

## Small changes: straight in the website builder

Open the page, press **Edit**, change the text, press **Save**. New blocks can be dropped between the sections.

- The demos stand still in the editor. The sentences above the order are listed there and can be edited. Texts that stay hidden there have to be changed in the module: buttons, statuses, the receipt form, the choices and answers of the access list, and the topic buttons.
- To edit the English text, open the English page first. The editor uses the language you looked at last, and in Finnish it only changes the translation.
- An import (below) replaces a whole page, including what was changed in the builder. Put lasting changes in the module as well.

## Larger changes: in the module, then import

1. Edit the module: pages in `views/`, styles in `static/src/css/portfolio.css`, script in `static/src/js/portfolio.js`. If an English text changed, change it in `i18n/fi.po` too, with its Finnish.
2. Make the files. This stops and lists the texts that have no Finnish yet:

   ```bash
   python3 tools/build_online.py
   ```

3. Look at the result on http://localhost:8123:

   ```bash
   python3 tools/preview.py --online
   ```

4. Sign in to the site and import the files that changed, from `deploy/odoo-online/`. Open the import screen, press **Upload** and choose the file, press **Test**, and when Odoo says "Everything seems valid", press **Import**.

| File | What it holds | Import screen |
| --- | --- | --- |
| `views.csv` | homepage, training page, privacy page and footer, with their titles and descriptions for search engines | [Views](https://yeyintmyintlwin.odoo.com/odoo/action-28/import?debug=1) |
| `website.csv` | styles and script | [Websites](https://yeyintmyintlwin.odoo.com/odoo/websites/import?debug=1) |
| `menu.csv` | menu names, addresses and order | [Website menu](https://yeyintmyintlwin.odoo.com/odoo/website-menu/import?debug=1) |
| `blog.csv` | the blog's name, subtitle and banner, with its title and description for search engines, in English and Finnish | [Blogs](https://yeyintmyintlwin.odoo.com/odoo/blogs/import?debug=1) |
| `post.csv` | the first post, with its teaser for the list of notes | [Blog posts](https://yeyintmyintlwin.odoo.com/odoo/blog-post-pages/import?debug=1) |

5. If an English text changed, import `fi.po` last: **Settings → Translations → Import Translation**, language name `Finnish / Suomi`, code `fi_FI`, **Overwrite Existing Terms** on. Texts that did not change keep their Finnish without this. The file also has three words of Odoo's own blog page, such as "On this page", that Odoo has no Finnish for. The Finnish of the blog's name is in `blog.csv` instead: Odoo made the blog itself, and an import of translations does not replace texts in such records.
6. If the CV changed, replace its PDF as well. It is not in these files; the first point under "Set by hand on the live site" says how.

## Going back

The safe way is to import the files of an earlier commit: check out its `deploy/odoo-online/` and import those files as above.

Odoo itself keeps one earlier version of each page, from before the last save or import. Importing `views.csv` counts as a save for all four pages in it. To use that version, open the page under [Views](https://yeyintmyintlwin.odoo.com/odoo/action-28?debug=1), then **⋮ → Compare/Reset**, and keep **Restore previous version (soft reset)** selected. "Reset to file version" brings back Odoo's own starter page instead.

## Set by hand on the live site

These are not in the files. They only matter again if the site is ever built anew.

- **The CV** keeps its address when the file is replaced. Open [the attachment](https://yeyintmyintlwin.odoo.com/odoo/action-24/403?debug=1), clear the file, upload the new PDF and save. Every link to the CV then gives the new one.
- **Pictures** are uploaded files. `files.json` says which file of the module has which address. Upload a new picture in the editor and put its address there.
- **Names for the records**: the files find the live pages by external ID. `external_ids.csv` made those, with the record numbers of this database. In a new database the numbers are different.
- **Fonts**: Funnel Display and Funnel Sans, added in the editor's **Theme** tab with "Rely on Google servers to serve the font" switched off. The site then serves them itself, which is what the privacy page says.
- **Language menu**: in the header it is set to show both languages side by side, and "English (US)" is renamed to "English" under Settings → Translations → Languages.
- **Logo, favicon and share picture**: `static/src/img/logo/favicon.png` and `static/src/img/share.png`, in the website's settings.
- **The blog's address** is `/blog/notes-1`. It is in `tools/build_online.py`, because a link to `/blog` loses the language on the way.

## Keeping the site online

The site uses one app, Website, and what comes with it. That fits Odoo's [One App Free](https://www.odoo.com/pricing) plan. Installing another app moves the site to a paid plan. The [database manager](https://www.odoo.com/my/databases) shows which plan it is on.

## Good to know about Odoo's editor

- **No `t-` attributes inside a page's `<div id="wrap">`**, not even `t-translation`. One is enough, and the editor no longer takes new blocks on that page. The build stops if it finds one.
- **Every post needs a teaser of its own** (`teaser_manual` in `data/blog_post.xml`). Without one, Odoo cuts the first 200 characters out of the text and shows non-breaking spaces as `&nbsp;`.
- **Addresses in plain letters**: on an address with ä or ö, Odoo leaves out the links that tell search engines about the other language. That is why the first post has a `seo_name`.
- **Tables lose their `<thead>`** when a page is saved in the editor: the header row becomes a normal first row. The styles and script therefore look for `th[scope="col"]`.
