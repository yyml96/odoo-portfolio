"""Install-time setup for the portfolio website.

Each website keeps its own copy of the main menu, so menus cannot be added
reliably from XML data. This hook adds them to every website's top menu.
"""

MENU_ITEMS = [
    ("About", "/#about", 10),
    ("Experience", "/#experience", 20),
    ("Projects", "/#projects", 30),
    ("Skills", "/#skills", 40),
    ("Training", "/training", 50),
    ("Contact", "/#contact", 60),
]

SITE_NAME = "Ye Yint Myint Lwin"


def post_init_hook(env):
    Menu = env["website.menu"]
    for website in env["website"].search([]):
        top_menu = website.menu_id
        if not top_menu:
            continue

        # Hide the stock "Contact us" entry; the homepage has its own contact section.
        for child in top_menu.child_id:
            if child.url in ("/contactus", "/contactus/"):
                child.unlink()

        existing_urls = set(top_menu.child_id.mapped("url"))
        for name, url, sequence in MENU_ITEMS:
            if url in existing_urls:
                continue
            Menu.create({
                "name": name,
                "url": url,
                "parent_id": top_menu.id,
                "website_id": website.id,
                "sequence": sequence,
            })

        if website.name in ("My Website", "My Company"):
            website.name = SITE_NAME

        # The footer copyright line shows the company name.
        company = website.company_id
        if company.name in ("My Company", "YourCompany", "Your Company"):
            company.write({
                "name": SITE_NAME,
                "email": "yeyintmyintlwin@gmail.com",
                "city": "Lahti",
                "country_id": env.ref("base.fi").id,
            })
