{
    'name': 'School Leave Management',
    'version': '19.0.1.0.0',
    'category': 'Education',
    'summary': 'Manage student leave requests with approval workflow',
    'description': """
        School Leave Management System
        ==============================
        * Students can request leave
        * Teachers/Principals can approve or reject
        * Email notifications on approval
        * State-based workflow
    """,
    'author': 'Rishan M',
	'website': 'www.zbeanztech.com',
	"license": "LGPL-3",
    'depends': ['base', 'mail'],
    'data': [
        'security/_security.xml',
        'security/ir.model.access.csv',
        'data/_email_template.xml',
        'views/_views.xml',
        'views/_menu.xml',
    ],
    'installable': True,
    'application': True,
}
