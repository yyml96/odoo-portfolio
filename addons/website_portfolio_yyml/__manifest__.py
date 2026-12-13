{
    "name": "Portfolio – Ye Yint Myint Lwin",
    "summary": "Personal portfolio website built on Odoo Website",
    "description": """
Personal portfolio for Ye Yint Myint Lwin: homepage with profile, experience,
projects, skills, education and contact, plus a page listing internal
training sessions. Content stays editable in the Odoo website builder.
""",
    "version": "20.0.0.1.0",
    "category": "Website",
    "author": "Ye Yint Myint Lwin",
    "website": "https://github.com/yyml96/odoo-portfolio",
    "license": "LGPL-3",
    "depends": ["website", "portal", "website_blog"],
    "data": [
        "data/setup.xml",
        "views/layout.xml",
        "views/homepage.xml",
        "views/training_page.xml",
        "data/blog_post.xml",
    ],
    "assets": {
        "web.assets_frontend": [
            "website_portfolio_yyml/static/src/scss/portfolio.scss",
        ],
    },
    "post_init_hook": "post_init_hook",
    "installable": True,
    "application": False,
}
