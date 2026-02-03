# -*- coding: utf-8 -*-

##############################################################################
#
#
#    Copyright (C) 2019-TODAY .
#    Author: Eng.Ramadan Khalil (<rkhalil1990@gmail.com>)
#
#    It is forbidden to publish, distribute, sublicense, or sell copies
#    of the Software or modified copies of the Software.
#
##############################################################################

# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal, pager as portal_pager

class PortalSkills(http.Controller):

    @http.route(['/my/skills', '/my/skills/page/<int:page>'], type='http', auth='user', website=True)
    def portal_my_skills(self, page=1, **kwargs):
        employee = request.env.user.employee_id
        Skill = request.env['hr.employee.skills']

        # If no linked employee, render empty state
        if not employee:
            values = {
                'skills': Skill,
                'pager': {'page_count': 0, 'pages': [], 'offset': 0},
                'default_url': '/my/skills',
            }
            return request.render('hr_employee__skills.skill_page', values)

        domain = [('employee_id', '=', employee.id)]
        total = Skill.search_count(domain)
        pager = portal_pager(
            url="/my/skills",
            total=total,
            page=page,
            step=30,
            url_args={},
        )
        skills = Skill.search(domain, order='certification_date desc, id desc', limit=30, offset=pager['offset'])

        values = {
            'skills': skills,
            'pager': pager,
            'default_url': '/my/skills',
        }
        return request.render('hr_employee__skills.skill_page', values)


class EmployeeSkillsHome(CustomerPortal):
    def _prepare_home_portal_values(self, counters):
        values = super()._prepare_home_portal_values(counters)
        if 'my_skill_count' in counters:
            employee = request.env.user.employee_id
            values['my_skill_count'] = request.env['hr.employee.skills'].search_count(
                [('employee_id', '=', employee.id)]
            ) if employee else 0
        return values