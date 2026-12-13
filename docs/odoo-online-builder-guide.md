# Building the portfolio with the Odoo Online website builder

This is the no-code route: the same site as the `website_portfolio_yyml` module, built by dragging blocks in Odoo Online. The free "One App Free" plan covers the Website app on an `*.odoo.com` address; a custom domain needs a paid plan.

## 1. Create the site

1. Go to odoo.com → **Start now** → choose only the **Website** app.
2. In the website configurator, pick a simple, minimal style and skip the industry suggestions ("Other").
3. Fonts: one sans-serif for everything (for example Inter or Manrope).
4. Colours (**Edit → Theme → Colors**): dark `#0F1A30`, accent `#0F8B7D`, light grey `#F6F8FB`, white. Set colour preset 5 to dark background + white text, preset 2 to light grey.
5. **Website → Configuration → Settings**: website name "Ye Yint Myint Lwin".

## 2. Menu

**Website → Site → Menu Editor**: Home, About (`/#about`), Experience (`/#experience`), Projects (`/#projects`), Skills (`/#skills`), Training (`/training`), Contact (`/#contact`). Remove "Contact us" if you don't want the form page.

To make `/#about` work, select each section in the editor → **Customize** panel → set its **Anchor** to `about`, `experience`, and so on.

## 3. Homepage, block by block

Delete the starter blocks, then add these in order (**Edit → Blocks**).

| # | Section | Odoo block | Background | Anchor |
| --- | --- | --- | --- | --- |
| 1 | Hero | Banner / "Cover" (text left, numbers right) | preset 5 (dark) | — |
| 2 | About | Text (two columns: title left, text right) | white | `about` |
| 3 | Experience | Timeline, or Text with one block per role | white | `experience` |
| 4 | Projects | Cards (3 per row) | preset 2 (grey) | `projects` |
| 5 | Skills | Features / Columns (2 per row) | white | `skills` |
| 6 | Education | Columns | white | `education` |
| 7 | Contact | Call to action, centred | preset 5 (dark) | `contact` |

### 1 · Hero

- Small line: **Lahti, Finland · Open to work**
- Title: **Ye Yint Myint Lwin**
- Text: Business IT graduate working where business processes meet systems: Odoo ERP, data quality and AI.
- Buttons: "Get in touch" → `#contact`; "See projects" → `#projects`
- Small text: Finnish work permit, unrestricted, valid until 03/2028 · English C1 · Burmese native · Finnish A1.2
- Numbers (right): **2+ years** AI data quality at TELUS Digital · **97–98%** typical transcription accuracy (target 90%) · **18** internal training sessions delivered

### 2 · About

I hold a Bachelor of Business Administration in Business Information Technology (LAB University of Applied Sciences, 2025) and a Bachelor of Engineering in Electrical Power.

In Finland I spent over two years on AI training-data quality at TELUS Digital. Before that, almost three years at Waaneiza Worldwide in Myanmar took me from distribution to digital marketing to ICT, where I researched and prototyped an Odoo ERP rollout, guided two junior developers on low-code customisation and trained staff.

I work comfortably with SQL and structured data, and have built Python, React and PHP projects at university.

### 3 · Experience

**Transcriber / Data Quality Reviewer** — TELUS Digital AI Data Solutions · 06/2023 – 11/2025 · Tampere
- Pioneer team member transcribing speech data for AI data collection, across four projects (largest team 11+ people).
- Reviewed and edited speech-recognition output against strict guidelines, tagging keywords and structured information.
- Kept accuracy above the 90% target: usually 97–98%, lowest 93%.
- From the second project, reviewed other transcribers' work and trained new team members.

**Assistant Executive Officer, ICT** — Waaneiza Worldwide Services · 06/2021 – 11/2022 · Yangon
- Worked on replacing the legacy system with Odoo ERP Community, through research and prototype stage.
- Compared cloud and on-premise hosting; recommended AWS (Lightsail for development, EC2 for storage), costed at about USD 155–666 per month.
- Researched Odoo purchase, inventory, payroll and access rights, and how far each fits with configuration instead of custom modules.
- Configured user groups, access rights and record rules for the prototype.
- Functional lead for two junior developers: explained how each process should work and joined them in the model and XML code when they were stuck.
- Prepared and delivered or co-presented 18 internal training sessions on Odoo, AWS, Photoshop, chatbots and AI tools.
- Tested the company e-commerce web app and wrote a bug report on cart, address validation, order tracking and settings.

**Assistant Executive Officer, Digital Marketing and Admin** — Waaneiza Worldwide Trading · 12/2020 – 06/2021
- Ran the company's social media pages: post campaigns and product infographics in Photoshop.
- Handled payroll and routed social media orders to sales and distribution.
- Moved to the IT department in recognition of adaptability and technical aptitude.

**Junior Officer, Distribution** — Waaneiza Worldwide · 01/2020 – 12/2020
- B2C and B2B sales, delivery and customer service as the range grew from about 100 to 400 products.
- Selected for the development programme: product and market research with cost-benefit analysis; wrote four product training decks of 160–236 slides.

**Earlier and part-time roles** — Grocery Associate at Wolt Market, Lahti (2023–2024) · Fundraiser at the Finnish Red Cross, Lahti, exceeding donor targets throughout (2023) · Electrical Engineering Intern at Myanmar Port Authority (2019) · Kitchen staff, Yankin Heights Restaurant (2018–2019).

### 4 · Projects (one card each)

| Tag | Title | Text | Link |
| --- | --- | --- | --- |
| Thesis · 2025 | Character consistency with Stable Diffusion / Flux | Co-written with Xin Zhang. Built an evaluation dataset and framework combining DeepFace, CLIP and LPIPS, plus Textual Inversion and LoRA templates. LoRA clearly improved identity preservation and held across seeds; results shipped in a Gradio tool. | https://urn.fi/URN:NBN:fi:amk-2025121938693 |
| Odoo ERP · 2021–2022 | Odoo Community rollout research and prototype | Hosting comparison and costing on AWS, module fit analysis for purchase, inventory and payroll, access rights and record rules, and functional guidance for two junior developers. | /training |
| React · TypeScript · PHP · 2025 | Annotation and content review system | Team course project. I built the image and video annotation editors (Konva canvas, time-stamped video marks), the review replay views, and the PHP API storing annotations in MySQL with prepared statements. | https://github.com/yyml96/annotation_system |
| SQL · Tableau · Python · 2025 | Data analytics portfolio | SQL exploration of COVID-19 data, SQL cleaning of a Nashville housing dataset, a Tableau dashboard, and pandas notebooks for scraping, API extraction and correlation analysis. | https://github.com/yyml96/Data-Analyst-Projects |
| C# · 2025 | Requirement management system | Desktop application for the Agile Application Development course, structured with the Model-View-Presenter pattern. | https://github.com/yyml96/Requirement-Management-System |

### 4b · Selected presentations (after Projects)

Use an "Image – Text" block three times, alternating sides. The main image is an original slide from `static/src/img/decks/original/` (`ar_code.jpg`, `aws_install.jpg`, `pu_po.jpg`); add the other original slides and the Odoo 20 screenshots from `static/src/img/decks/` as a small image gallery under the text.

| Image | Title | Line under title | Text |
| --- | --- | --- | --- |
| `original/ar_code.jpg` | Odoo Access Rights | 20/04/2022 · 53 slides · Co-presenter, with two colleagues | How Odoo decides who sees what: user groups per app, create/read/update/delete rights per model, record rules for multi-company data, and when a menu, button or report needs a view change instead. |
| `original/aws_install.jpg` | Odoo Community on AWS | 17/06/2022 · 57 slides · Co-presenter | A step-by-step deployment guide: a Lightsail instance with a static IP and firewall rules, the open-source install script with Nginx, a domain and HTTPS, a managed PostgreSQL database, and Cloud9 for editing custom modules. |
| `original/pu_po.jpg` | Odoo Purchase | 16/07/2021 · 48 slides · Presenter | The purchasing flow end to end: request for quotation, confirming the purchase order, receiving goods and backorders, and matching the vendor bill. |

### 4c · Purchase flow and access rights demo (after Presentations)

Use a "Tabs" block for each. One tab per step, each with a screenshot on the left and two lines of text on the right. Images are in `static/src/img/decks/`.

- **How a purchase moves through Odoo**: Request for quotation (`pu1_rfq.jpg`), Purchase order (`pu2_po.jpg`), Receipt (`pu3_receipt.jpg`), Vendor bill (`pu4_bill.jpg`).
- **How Odoo decides who can do what**: Role per app (`ar1_user.jpg`), Group permissions (`ar2_group.jpg`), Access list (`ar3_access.jpg`), What he sees (`ar4_clerk.jpg`), Odoo says no (`ar5_denied.jpg`).

Copy the step texts from `views/homepage.xml` (sections `purchase-flow` and `access-demo`).

### 4d · AI portraits (before Presentations)

Title "Teaching an AI model my face". Three rows (Portrait, Café scene, Watercolour), each with two images side by side from `static/src/img/thesis/` (`t1_prompt.jpg` / `t1_lora.jpg`, and so on) and the identity scores 0.411 → 0.860, 0.442 → 0.745, 0.493 → 0.866. Link to the thesis.

### 5 · Skills (six columns)

- **Business systems** — Odoo ERP 15 (purchase, inventory and routes, payroll, access rights and record rules, sales, e-commerce, website and marketing), low-code customisation, functional consulting, requirements gathering, testing and bug reporting, user training.
- **Data and reporting** — SQL, Tableau, Python (pandas, Jupyter), Excel, data validation, quality control, cost-benefit analysis.
- **Cloud and development** — TypeScript and React (React-admin), PHP, C# (basic), MongoDB and MySQL, Docker, Azure administration, AWS Lightsail and EC2, Linux, Nginx, DNS and HTTPS, Git, WordPress.
- **AI** — Stable Diffusion / Flux fine-tuning (LoRA, Textual Inversion), AI training-data quality review, chatbot platforms (Expa.ai), generative AI tools.
- **Design and marketing** — Photoshop, Illustrator, video editing, social media management, infographics.
- **Working skills** — Working with developers, training and presenting, documentation, process improvement, customer service, cross-cultural communication.

### 6 · Education

- **BBA, Business Information Technology** — LAB University of Applied Sciences, Lahti · 01/2023 – 12/2025 · grade average 4.1/5
- **BEng, Electrical Power Engineering** — West Yangon Technological University · 12/2013 – 02/2020 · final grade 4.68/5
- **Certifications** — Microsoft Certified: Azure Administrator (Kajaani UAS, 11/2025) · Google Data Analytics · Hygieniapassi (05/2023) · Driving licence B

### 7 · Contact

- Title: **Let's talk**
- Text: Open to roles in ERP, business systems, data and AI in Finland.
- Buttons: `yeyintmyintlwin@gmail.com` → `mailto:yeyintmyintlwin@gmail.com` · LinkedIn → `https://www.linkedin.com/in/yyml2051` · GitHub → `https://github.com/yyml96`

## 4. Training page

**+ New → Page**, name "Training", URL `/training`. Add a dark title block ("Training sessions", with the intro line below) and a **Table** block with columns Date · Session · Slides · Role · What it covered. The 24 rows are in your Master CV's "Projects and training sessions" table; the module's `views/training_page.xml` has the same rows in order.

## 5. Blog, CV and Finnish

- **Blog**: install the Blog app, rename the blog to "Notes" and paste the post from `data/blog_post.xml`.
- **CV**: upload `static/src/doc/Ye_Yint_Myint_Lwin_CV.pdf` and link it from a "Download CV (PDF)" button in the hero, the contact section and the footer.
- **Finnish**: Settings → Languages → add Finnish, then Website → Settings → add it to the website languages. Translate each page with the editor's "Translate" mode; the Finnish texts are in `i18n/fi.po`.

## 6. Before publishing

- **Promote → SEO**: title "Ye Yint Myint Lwin – Business IT, Odoo ERP, Data and AI", a one-line description, and a social sharing image.
- Check the site on mobile (phone icon in the editor's top bar).
- Publish with the toggle at the top right.
