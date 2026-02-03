# -*- coding: utf-8 -*-
{
    'name': "CDS Employee Skills & Career Growth Tracker",
    'summary': """Track employee skills, certifications, and career growth""",
    'description': """
    """,
    'author': "CDS Solutions SRL",
    'website': "www.cdsegypt.com",
    'contributors': [
        'Ramadan Khalil <rkhalil1990@gmail.com>',
    ],
    'version': '19.1.0',
    'depends': ['hr','portal','web','base','hr_skills'],
    'data': [
        'security/ir_rule.xml',
        'security/ir.model.access.csv',
        'views/hr_employee_skills_views.xml',
        'portal/portal_templates.xml',
        'report_pivot/hr_employee_skills_pivot.xml',
        'wizard/hr_employee_skills_action.xml',
        'views/menu.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}
