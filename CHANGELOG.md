# Changelog

## 0.2.2 – 2026-12-23

After a third review, this time of the live site, and a fourth of this version before it went live.

- Writing to me: the address is in plain sight next to every "Email me" button and at the end of the note, for visitors whose computer has no mail program set up. Odoo's share buttons under the note are gone; they looked like contact icons, and the envelope opened a mail to nobody.
- First screen: when I worked with Odoo, degree, right to work and languages in one place.
- The note on access rights: in Odoo 15 a rule for a group could take records away, in Odoo 20 a line for a group can only add. What that means for "own orders only", where to find the lines, what new users may do, and how to protect a single field.
- Training page: the caption of the 2022 slide says what Odoo's default is and what the ticks change. The table starts on Odoo.
- Purchase order: the last text says what is left to do, comparing the draft bill with the vendor's invoice. A double click or a held Enter key takes one step, not several.
- Question about a backorder: "Discard" leads back to your numbers, as in Odoo. The form behind the question waits until it is answered.
- Browser button "Back": the access list and the table of trainings show the answer that fits the choices the browser brings back.
- Access list: red marks only the line that decides. The answer comes into view in low windows too. The line without a group says so.
- Picture viewer: the buttons stay in place from picture to picture, and on a phone the pictures are large enough to read. They start at the place the caption talks about, a line says that you can swipe, and the page behind stands still.
- Phones: the amount of each line on the request, and labels above their values.
- Printing: dark text on white, without menus and buttons, and with all 24 trainings.
- High contrast mode of Windows and older browsers: chosen buttons can be told from the others.
- If the script does not run, all 24 trainings and the written steps are shown.
- Loading: the order no longer jumps when the script starts.
- Privacy page: how Odoo recognises a returning visitor.
- Shorter: this website comes first among the other projects, and the practice projects are one sentence.
- CV: the thesis in plain words, and a name and page number on page 2.
- Finnish: about 30 corrections from two more readings.

## 0.2.1 – 2026-12-23

After two rounds of review: every statement about Odoo checked against Odoo 20.

- Homepage: the Odoo project comes straight after the order and says what I found out, not only what I did. The table of trainings and the chart of all 24 are gone from it, so it is about a fifth shorter.
- Purchase order: the button is "Upload Bill", as in Odoo 20, and it is there on every confirmed order. It makes a draft bill, and the text says so. More than ordered can arrive. The two statuses appear once the order is confirmed. At the end there is a button to write to me. The six pictures under it show this very order, from request to draft bill, in Odoo's public demo.
- Access list: the page no longer jumps when you choose, and the answer comes into view. The reason names the group the right comes from, and the company rule follows the company menu, not where someone works.
- Training page: "Presentations and trainings", because seven of the 24 were Odoo trainings. Eight readable details of slides and screens instead of thirteen small pictures, and the page ends with a way to write to me.
- The note on access rights: what changes for your own modules, what changed around groups since Odoo 19, how a line becomes a permission or a restriction, when to use which, and the 2022 example as an inherited view.
- Phones: a contact button in the header, and a note that stays in view while the order moves on.
- Keyboard: after each step the focus is on the button the text asks for.
- Finnish corrected throughout, by two more readings. The note has a Finnish address in plain letters, so that search engines find both languages, and a teaser of its own in the list of notes.
- CV: seven Odoo trainings instead of a list of topics, which Odoo versions I used when, headings that recruiting software can read, and links that work.
- New share picture and a new screenshot of the access list.

## 0.2.0 – 2026-12-22

The homepage now shows Odoo at work instead of describing it.

- Purchase order demo: confirm, receive and bill an order. Receiving less than ordered asks about a backorder, and the statuses and amounts follow Odoo 20's rules. Replaces the four screenshots.
- Access list demo: choose a person, an action and an order, and see which lines decide. Replaces the five screenshots.
- New homepage below the demos: the Odoo project as the questions it had to answer, a chart of the 24 training sessions, work history, the thesis as a comparison of pictures, projects, skills and contact.
- Training page: three sessions up close with a picture viewer, and the table of all sessions with a topic filter.
- Privacy page. `/contactus` leads to the contact section.
- Titles and descriptions for search engines, a share picture, and structured data about the person.
- Shorter menu: Work, Projects, Training, Notes, About. Contact is a button.
- Dark design with Funnel Display and Funnel Sans. One plain CSS file instead of SCSS, so the same file also works on Odoo Online.
- Finnish for all of it.
- `tools/preview.py` shows the pages without Odoo. `tools/build_online.py` makes the files for the live site; `docs/odoo-online.md` explains them and replaces the builder guide.
- Own "Ye" logo in the header, as favicon and as blog author picture; SVGs in black, white and emerald under `static/src/img/logo/`.
- Cover image for the access rights post, and a plain blog banner instead of the stock photo.
- Training session count corrected from 18 to 24.
- CV rebuilt from an HTML source in `cv/`, with the 24 sessions and the website address.

## 0.1.0 – 2026-12-13

First version of the portfolio, built as an Odoo 20 Community website module.

- Homepage: hero with profile photo, About, Experience, Projects, Skills, Education and Contact.
- Training page listing 24 internal training sessions.
- Selected presentations: original slides (company branding removed, colleagues' names blurred) next to the same setups recreated on Odoo 20.
- Interactive purchase flow (request for quotation → purchase order → receipt → vendor bill).
- Interactive access rights demo (five steps, ending in Odoo's access error).
- AI portraits from the thesis: prompt only versus LoRA, with identity scores.
- Downloadable CV (PDF, no phone number).
- Blog with a first post on access rights from Odoo 15 to 20.
- Finnish version at `/fi` with a language switcher.
- Odoo Online builder guide for building the same site without code.
