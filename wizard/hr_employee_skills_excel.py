# -*- coding: utf-8 -*-

import io
import base64
from datetime import date
from odoo import models, fields, api
from odoo.exceptions import UserError

try:
    import xlsxwriter
except ImportError:
    xlsxwriter = None


class HrEmployeeSkillsReportWizard(models.TransientModel):
    _name = 'hr.employee.skills.report.wizard'
    _description = 'Employee Skills Report Wizard'

    department_id = fields.Many2one('hr.department', string='Department')
    skill_level = fields.Selection([
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
        ('expert', 'Expert')
    ], string='Skill Level')
    include_expired = fields.Boolean(string='Include Expired', default=True)

    def action_generate_excel(self):
        """Generate professionally formatted Excel report"""
        self.ensure_one()
        if not xlsxwriter:
            raise UserError("Please install xlsxwriter: pip install xlsxwriter")

        domain = []
        if self.department_id:
            domain.append(('department_id', '=', self.department_id.id))
        if self.skill_level:
            domain.append(('skill_level', '=', self.skill_level))
        if not self.include_expired:
            domain.append(('is_expired', '=', False))

        records = self.env['hr.employee.skills'].search(domain)

        if not records:
            raise UserError("No records found matching your criteria!")

        output = io.BytesIO()
        workbook = xlsxwriter.Workbook(output, {'in_memory': True})

        HEADER_BLUE = '#4472C4'
        HEADER_DARK = '#2F5496'
        SUCCESS_GREEN = '#70AD47'
        WARNING_YELLOW = '#FFC000'
        DANGER_RED = '#C00000'
        BG_LIGHT_BLUE = '#D9E1F2'
        BG_LIGHT_GREEN = '#E2EFDA'
        BG_LIGHT_RED = '#FCE4D6'
        BG_LIGHT_YELLOW = '#FFF2CC'

        title_format = workbook.add_format({
            'bold': True, 'font_size': 18, 'font_color': 'white',
            'bg_color': HEADER_BLUE, 'align': 'center', 'valign': 'vcenter',
        })

        main_header = workbook.add_format({
            'bold': True, 'font_size': 11, 'font_color': 'white',
            'bg_color': HEADER_BLUE, 'border': 1, 'border_color': 'white',
            'align': 'center', 'valign': 'vcenter', 'text_wrap': True,
        })

        cell_format = workbook.add_format({
            'border': 1, 'border_color': '#B4B4B4',
            'align': 'left', 'valign': 'vcenter', 'font_size': 10,
        })

        cell_center = workbook.add_format({
            'border': 1, 'border_color': '#B4B4B4',
            'align': 'center', 'valign': 'vcenter', 'font_size': 10,
        })

        expired_format = workbook.add_format({
            'bg_color': BG_LIGHT_RED, 'font_color': DANGER_RED, 'bold': True,
            'border': 1, 'border_color': '#B4B4B4', 'align': 'center', 'valign': 'vcenter',
        })

        soon_format = workbook.add_format({
            'bg_color': BG_LIGHT_YELLOW, 'font_color': '#9C5700', 'bold': True,
            'border': 1, 'border_color': '#B4B4B4', 'align': 'center', 'valign': 'vcenter',
        })

        active_format = workbook.add_format({
            'bg_color': BG_LIGHT_GREEN, 'font_color': '#375623',
            'border': 1, 'border_color': '#B4B4B4', 'align': 'center', 'valign': 'vcenter',
        })

        summary_title = workbook.add_format({
            'bold': True, 'font_size': 14, 'font_color': 'white',
            'bg_color': SUCCESS_GREEN, 'align': 'left', 'valign': 'vcenter',
        })

        number_format = workbook.add_format({
            'border': 1, 'border_color': '#B4B4B4',
            'align': 'center', 'valign': 'vcenter', 'num_format': '#,##0',
        })

        percent_format = workbook.add_format({
            'border': 1, 'border_color': '#B4B4B4',
            'align': 'center', 'valign': 'vcenter', 'num_format': '0.0%',
        })

        date_format = workbook.add_format({
            'border': 1, 'border_color': '#B4B4B4',
            'align': 'center', 'valign': 'vcenter', 'num_format': 'yyyy-mm-dd',
        })

        # Skill Level Colors
        level_formats = {
            'beginner': workbook.add_format({
                'bg_color': '#D9D9D9', 'font_color': '#404040', 'bold': True,
                'border': 1, 'align': 'center', 'valign': 'vcenter'
            }),
            'intermediate': workbook.add_format({
                'bg_color': '#F4B084', 'font_color': '#843C0C', 'bold': True,
                'border': 1, 'align': 'center', 'valign': 'vcenter'
            }),
            'advanced': workbook.add_format({
                'bg_color': '#9BC2E6', 'font_color': '#1F4E78', 'bold': True,
                'border': 1, 'align': 'center', 'valign': 'vcenter'
            }),
            'expert': workbook.add_format({
                'bg_color': '#A9D08E', 'font_color': '#375623', 'bold': True,
                'border': 1, 'align': 'center', 'valign': 'vcenter'
            }),
        }

        sheet1 = workbook.add_worksheet('Skills Details')
        sheet1.set_tab_color(HEADER_BLUE)

        sheet1.merge_range('A1:H1', 'EMPLOYEE SKILLS & CAREER GROWTH TRACKER', title_format)
        sheet1.set_row(0, 35)

        filter_text = f"Report Date: {date.today().strftime('%Y-%m-%d')}"
        if self.department_id:
            filter_text += f" | Department: {self.department_id.name}"
        if self.skill_level:
            filter_text += f" | Level: {self.skill_level.title()}"

        sheet1.merge_range('A2:H2', filter_text, workbook.add_format({
            'italic': True, 'font_size': 10, 'align': 'center', 'valign': 'vcenter'
        }))
        sheet1.set_row(1, 20)
        sheet1.set_row(2, 10)

        headers = [
            ('Employee Name', 25), ('Department', 20), ('Skill Name', 25),
            ('Skill Level', 15), ('Cert. Date', 15), ('Valid Until', 15),
            ('Duration\n(Days)', 12), ('Status', 15),
        ]

        for col, (header, width) in enumerate(headers):
            sheet1.write(3, col, header, main_header)
            sheet1.set_column(col, col, width)
        sheet1.set_row(3, 30)

        row = 4
        for record in records:
            if record.is_expired:
                status, status_fmt = 'EXPIRED', expired_format
            elif record.is_expiring_soon:
                status, status_fmt = 'EXPIRING SOON', soon_format
            else:
                status, status_fmt = 'ACTIVE', active_format

            level_fmt = level_formats.get(record.skill_level or 'beginner', cell_center)

            sheet1.write(row, 0, record.employee_id.name or 'N/A', cell_format)
            sheet1.write(row, 1, record.department_id.name or 'N/A', cell_format)
            sheet1.write(row, 2, record.skill_name or 'N/A', cell_format)
            sheet1.write(row, 3,
                         dict(record._fields['skill_level'].selection).get(record.skill_level, 'N/A'),
                         level_fmt)
            sheet1.write(row, 4, record.certification_date or '', date_format)
            sheet1.write(row, 5, record.valid_until or '', date_format)
            sheet1.write(row, 6, record.skill_duration or 0, number_format)
            sheet1.write(row, 7, status, status_fmt)
            sheet1.set_row(row, 22)
            row += 1

        sheet2 = workbook.add_worksheet('Summary')
        sheet2.set_tab_color(SUCCESS_GREEN)

        sheet2.merge_range('A1:D1', 'SKILLS SUMMARY', title_format)
        sheet2.set_row(0, 30)

        sheet2.merge_range('A2:D2', f'Generated: {date.today().strftime("%B %d, %Y")}',
                           workbook.add_format({
                               'align': 'center',
                               'italic': True,
                               'font_color': '#666666',
                               'font_size': 10,
                           }))
        sheet2.set_row(1, 20)

        sheet2.set_row(2, 15)

        current_row = 3


        sheet2.merge_range(f'A{current_row + 1}:B{current_row + 1}',
                           'Number of Employees per Skill',
                           workbook.add_format({
                               'bold': True,
                               'font_size': 12,
                               'font_color': 'white',
                               'bg_color': SUCCESS_GREEN,
                               'align': 'left',
                               'valign': 'vcenter',
                           }))
        sheet2.set_row(current_row, 25)
        current_row += 1

        sheet2.write(current_row, 0, 'Skill Name', main_header)
        sheet2.write(current_row, 1, 'Employee Count', main_header)
        sheet2.set_column(0, 0, 35)
        sheet2.set_column(1, 1, 18)
        current_row += 1

        skill_data = {}
        for record in records:
            skill = record.skill_name or 'Unnamed Skill'
            employee = record.employee_id.id
            if skill not in skill_data:
                skill_data[skill] = set()
            skill_data[skill].add(employee)

        sorted_skills = sorted(skill_data.items(), key=lambda x: (-len(x[1]), x[0]))

        for idx, (skill_name, employees) in enumerate(sorted_skills):
            if idx % 2 == 0:
                row_format = cell_format
                num_format = number_format
            else:
                row_format = workbook.add_format({
                    'bg_color': '#F5F5F5',
                    'border': 1,
                    'border_color': '#B4B4B4',
                    'align': 'left',
                    'valign': 'vcenter',
                    'font_size': 10,
                })
                num_format = workbook.add_format({
                    'bg_color': '#F5F5F5',
                    'border': 1,
                    'border_color': '#B4B4B4',
                    'align': 'center',
                    'valign': 'vcenter',
                    'num_format': '#,##0',
                })

            sheet2.write(current_row, 0, skill_name, row_format)
            sheet2.write(current_row, 1, len(employees), num_format)
            current_row += 1

        if not sorted_skills:
            sheet2.write(current_row, 0, 'No skills found', cell_format)
            sheet2.write(current_row, 1, '-', cell_center)
            current_row += 1

        current_row += 2


        sheet2.merge_range(f'A{current_row + 1}:D{current_row + 1}',
                           'Skills Nearing Expiration',
                           workbook.add_format({
                               'bold': True,
                               'font_size': 12,
                               'font_color': 'white',
                               'bg_color': WARNING_YELLOW,
                               'align': 'left',
                               'valign': 'vcenter',
                           }))
        sheet2.set_row(current_row, 25)
        current_row += 1

        exp_headers = ['Employee Name', 'Skill Name', 'Valid Until', 'Expiration Status']
        for col, header in enumerate(exp_headers):
            sheet2.write(current_row, col, header, main_header)

        sheet2.set_column(2, 2, 15)
        sheet2.set_column(3, 3, 20)
        current_row += 1

        expiring_skills = records.filtered(
            lambda r: r.is_expiring_soon and r.valid_until
        ).sorted('valid_until')

        if expiring_skills:
            for idx, skill in enumerate(expiring_skills):
                days_left = (skill.valid_until - date.today()).days

                if idx % 2 == 0:
                    base_fmt = cell_format
                    date_fmt = date_format
                else:
                    base_fmt = workbook.add_format({
                        'bg_color': '#F5F5F5',
                        'border': 1,
                        'border_color': '#B4B4B4',
                        'align': 'left',
                        'valign': 'vcenter',
                        'font_size': 10,
                    })
                    date_fmt = workbook.add_format({
                        'bg_color': '#F5F5F5',
                        'border': 1,
                        'border_color': '#B4B4B4',
                        'align': 'center',
                        'valign': 'vcenter',
                        'num_format': 'yyyy-mm-dd',
                    })

                sheet2.write(current_row, 0, skill.employee_id.name or '-', base_fmt)
                sheet2.write(current_row, 1, skill.skill_name or '-', base_fmt)
                sheet2.write(current_row, 2, skill.valid_until, date_fmt)

                status_text = f'{days_left} days left'
                sheet2.write(current_row, 3, status_text, soon_format)
                current_row += 1
        else:
            sheet2.merge_range(f'A{current_row + 1}:D{current_row + 1}',
                               'No skills nearing expiration',
                               workbook.add_format({
                                   'align': 'center',
                                   'valign': 'vcenter',
                                   'font_color': SUCCESS_GREEN,
                                   'bg_color': BG_LIGHT_GREEN,
                                   'border': 1,
                                   'border_color': '#B4B4B4',
                                   'font_size': 11,
                               }))
            sheet2.set_row(current_row, 25)

        workbook.close()
        output.seek(0)
        file_data = output.read()
        output.close()

        filename = f'Skills_Report_{date.today().strftime("%Y%m%d_%H%M")}.xlsx'
        attachment = self.env['ir.attachment'].create({
            'name': filename,
            'type': 'binary',
            'datas': base64.b64encode(file_data),
            'mimetype': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        })

        return {
            'type': 'ir.actions.act_url',
            'url': f'/web/content/{attachment.id}?download=true',
            'target': 'self',
        }
