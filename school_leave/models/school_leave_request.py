from odoo import models, fields, api, _
from odoo.exceptions import UserError


class SchoolLeaveRequest(models.Model):
    _name = 'school.leave.request'
    _description = 'School Leave Request'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'create_date desc'

    name = fields.Char(string='Reference', required=True, copy=False, 
                       readonly=True, default=lambda self: _('New'))
    student_id = fields.Many2one('res.partner', string='Student', 
                                  required=True, tracking=True,
                                  domain=[('is_company', '=', False)])
    class_id = fields.Char(string='Class', required=True, tracking=True)
    leave_from = fields.Date(string='Leave From', required=True, tracking=True)
    leave_to = fields.Date(string='Leave To', required=True, tracking=True)
    reason = fields.Text(string='Reason', required=True, tracking=True)
    state = fields.Selection([
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected')
    ], string='State', default='draft', required=True, tracking=True)
    approver_id = fields.Many2one('res.users', string='Approved/Rejected By', 
                                   readonly=True, tracking=True)
    approval_date = fields.Datetime(string='Approval Date', readonly=True)
    
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('New')) == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code(
                    'school.leave.request') or _('New')
        return super().create(vals_list)

    @api.constrains('leave_from', 'leave_to')
    def _check_dates(self):
        for record in self:
            if record.leave_from and record.leave_to:
                if record.leave_from > record.leave_to:
                    raise UserError(_('Leave To date must be after Leave From date.'))

    def action_submit(self):
        """Submit leave request for approval"""
        for record in self:
            if record.state != 'draft':
                raise UserError(_('Only draft requests can be submitted.'))
            record.write({'state': 'submitted'})
            record.message_post(body=_('Leave request submitted for approval.'))

    def action_approve(self):
        """Approve leave request and send email"""
        for record in self:
            if record.state != 'submitted':
                raise UserError(_('Only submitted requests can be approved.'))
            record.write({
                'state': 'approved',
                'approver_id': self.env.user.id,
                'approval_date': fields.Datetime.now()
            })
            record.message_post(body=_('Leave request approved by %s', self.env.user.name))
            
            # Send email notification
            template = self.env.ref('school_leave.email_template_leave_approved', 
                                   raise_if_not_found=False)
            if template:
                template.send_mail(record.id, force_send=True)

    def action_reject(self):
        """Reject leave request"""
        for record in self:
            if record.state != 'submitted':
                raise UserError(_('Only submitted requests can be rejected.'))
            record.write({
                'state': 'rejected',
                'approver_id': self.env.user.id,
                'approval_date': fields.Datetime.now()
            })
            record.message_post(body=_('Leave request rejected by %s', self.env.user.name))

    def action_reset_to_draft(self):
        """Reset to draft state"""
        for record in self:
            record.write({
                'state': 'draft',
                'approver_id': False,
                'approval_date': False
            })
            record.message_post(body=_('Leave request reset to draft.'))