app_name = "farmex_finance"
app_title = "Farmex Finance"
app_publisher = "Pooja Vadher"
app_description = "Custom app "
app_email = "pooja@sanskartechnolab.com"
app_license = "mit"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "farmex_finance",
# 		"logo": "/assets/farmex_finance/logo.png",
# 		"title": "Farmex Finance",
# 		"route": "/farmex_finance",
# 		"has_permission": "farmex_finance.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/farmex_finance/css/farmex_finance.css"
app_include_js = [
	    "/assets/farmex_finance/js/common.js",
		"/assets/farmex_finance/js/accounts_receivable.js"
	]

# hooks.py

def override_sales_register(bootinfo=None):
	from erpnext.accounts.report.sales_register import sales_register
	from farmex_finance.overrides.sales_register_override import custom_get_invoices
	sales_register.get_invoices = custom_get_invoices

def override_buying_contoller(bootinfo=None):
	from erpnext.controllers.buying_controller import BuyingController
	from farmex_finance.overrides.override_buying_controller import update_valuation_rate
	BuyingController.update_valuation_rate = update_valuation_rate
	
def override_methods(bootinfo=None):
	override_sales_register()
	override_buying_contoller()

boot_session = "farmex_finance.hooks.override_methods"
# Override method
# include js, css files in header of web template
# web_include_css = "/assets/farmex_finance/css/farmex_finance.css"
# web_include_js = "/assets/farmex_finance/js/farmex_finance.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "farmex_finance/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
doctype_js = {
    "Journal Entry" : "public/js/common.js",
    "Sales Invoice" : "public/js/common.js",
    "Purchase Invoice" : "public/js/common.js"
}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "farmex_finance/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "farmex_finance.utils.jinja_methods",
# 	"filters": "farmex_finance.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "farmex_finance.install.before_install"
# after_install = "farmex_finance.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "farmex_finance.uninstall.before_uninstall"
# after_uninstall = "farmex_finance.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "farmex_finance.utils.before_app_install"
# after_app_install = "farmex_finance.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "farmex_finance.utils.before_app_uninstall"
# after_app_uninstall = "farmex_finance.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "farmex_finance.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# DocType Class
# ---------------
# Override standard doctype classes

# override_doctype_class = {
# 	"ToDo": "custom_app.overrides.CustomToDo"
# }

# Document Events
# ---------------
# Hook on document methods and events

doc_events = {
	# "*": {
	# 	"on_update": "method",
	# 	"on_cancel": "method",
	# 	"on_trash": "method"
	# },
    "Payment Entry":{
        "before_submit":"farmex_finance.api.validate_cheque_number",
        "on_submit":"farmex_finance.api._lock_cheque_number"
    },
    "Journal Entry":{
        "before_submit":"farmex_finance.api.validate_cheque_number",
        "on_submit":"farmex_finance.api._lock_cheque_number"
    }
}
# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"farmex_finance.tasks.all"
# 	],
# 	"daily": [
# 		"farmex_finance.tasks.daily"
# 	],
# 	"hourly": [
# 		"farmex_finance.tasks.hourly"
# 	],
# 	"weekly": [
# 		"farmex_finance.tasks.weekly"
# 	],
# 	"monthly": [
# 		"farmex_finance.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "farmex_finance.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "farmex_finance.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "farmex_finance.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["farmex_finance.utils.before_request"]
# after_request = ["farmex_finance.utils.after_request"]

# Job Events
# ----------
# before_job = ["farmex_finance.utils.before_job"]
# after_job = ["farmex_finance.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"farmex_finance.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

fixtures = [
    {"dt": "Custom Field", "filters": [["module", "in", ["Farmex Finance"]]]}, 
    {"dt": "Property Setter", "filters": [["module", "in", ["Farmex Finance"]]]}, 
    ]