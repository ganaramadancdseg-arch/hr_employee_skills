# -*- coding: utf-8 -*-

##############################################################################
#    Copyright (C) 2020.
#    Author: Eng.Ramadan Khalil (<rkhalil1990@gmail.com>)
#    website': https://www.linkedin.com/in/ramadan-khalil-a7088164
#
#    It is forbidden to publish, distribute, sublicense, or sell copies
#    of the Software or modified copies of the Software.
##############################################################################

from odoo.exceptions import ValidationError
from odoo import models, fields, api
from datetime import date


class HrEmployeeSkills(models.Model):
    _name = 'hr.employee.skills'
    _description = 'Employee Skills'

    # Required fields from task
    employee_id = fields.Many2one(
        'hr.employee',
        string="Employee",
        required=True,
        ondelete='cascade'
    )
    department_id = fields.Many2one(
        related='employee_id.department_id',
        store=True,
        string="Department"
    )
    skill_name = fields.Char(string="Skill Name", required=True)
    skill_level = fields.Selection([
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
        ('expert', 'Expert')
    ], string="Skill Level", default='beginner', required=True)
    certification_date = fields.Date(string="Certification Date")
    valid_until = fields.Date(string="Valid Until")
    notes = fields.Text(string="Notes")

    # Computed fields from task
    skill_duration = fields.Integer(
        string="Duration (Days)",
        compute="_compute_skill_duration",
        store=True
    )
    is_expired = fields.Boolean(
        string="Is Expired",
        compute="_compute_is_expired",
        store=True
    )

    # Extra: Useful for highlighting in views
    is_expiring_soon = fields.Boolean(
        string="Expiring Soon",
        compute="_compute_is_expiring_soon",
        store=True
    )

    @api.depends('certification_date')
    def _compute_skill_duration(self):
        today = date.today()
        for record in self:
            if record.certification_date:
                delta = (today - record.certification_date).days
                record.skill_duration = max(delta, 0)  # تمنع السالب
            else:
                record.skill_duration = 0

    @api.depends('valid_until')
    def _compute_is_expired(self):
        today = date.today()
        for record in self:
            if record.valid_until and record.valid_until < today:
                record.is_expired = True
            else:
                record.is_expired = False

    @api.depends('valid_until')
    def _compute_is_expiring_soon(self):
        today = date.today()
        for record in self:
            if record.valid_until and not record.is_expired:
                days_left = (record.valid_until - today).days
                record.is_expiring_soon = 0 <= days_left <= 90
            else:
                record.is_expiring_soon = False

    @api.constrains('certification_date')
    def _check_certification_date(self):
        for record in self:
            if record.certification_date and record.certification_date > date.today():
                raise ValidationError("Certification date cannot be in the future!")

    employee_count = fields.Integer(string="Employee Count", compute="_compute_employee_count")

    @api.depends('employee_id')
    def _compute_employee_count(self):
        for rec in self:
            rec.employee_count = 1


