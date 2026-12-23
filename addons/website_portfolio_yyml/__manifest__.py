{
    "name": "Portfolio – Ye Yint Myint Lwin",
    "summary": "Personal portfolio website built on Odoo Website",
    "description": """
Personal portfolio for Ye Yint Myint Lwin. The homepage opens with a purchase
order that can be confirmed, received and billed by Odoo 20's own rules. Below
it: the Odoo project, an access list that answers who may touch the order, work
experience, skills, projects and contact. Content stays editable in the Odoo
website builder, in English and Finnish.
""",
    "version": "20.0.0.2.2",
    "category": "Website",
    "author": "Ye Yint Myint Lwin",
    "website": "https://github.com/yyml96/odoo-portfolio",
    "license": "LGPL-3",
    "depends": ["website", "portal", "website_blog"],
    "data": [
        "views/layout.xml",
        "views/homepage.xml",
        "views/training_page.xml",
        "views/privacy_page.xml",
        "data/redirects.xml",
        "data/blog_post.xml",
        "data/setup.xml",
    ],
    "assets": {
        "web.assets_frontend": [
            "website_portfolio_yyml/static/src/css/portfolio.css",
            "website_portfolio_yyml/static/src/js/portfolio.js",
        ],
    },
    "post_init_hook": "post_init_hook",
    "installable": True,
    "application": False,
}
