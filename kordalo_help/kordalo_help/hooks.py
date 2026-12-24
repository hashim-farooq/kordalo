app_name = "kordalo_help"
app_title = "Help"
app_publisher = "Kordalo"
app_description = "In-app guides with search and an AI help assistant"
app_email = "support@kordalo.com"
app_license = "gpl-3.0"

required_apps = ["kordalo"]

add_to_apps_screen = [
	{
		"name": app_name,
		"logo": "/assets/kordalo/images/kordalo-logo.svg",
		"title": app_title,
		"route": "/app/help",
	}
]

after_install = "kordalo_help.desk.after_migrate"
after_migrate = "kordalo_help.desk.after_migrate"

scheduler_events = {
	# Questions people asked are kept for the owner's inbox for 180 days.
	"daily": ["kordalo_help.assistant.delete_old_questions"],
}

# The "Ask" button on every desk screen.
app_include_js = ["/assets/kordalo_help/js/help_widget.js"]
app_include_css = ["/assets/kordalo_help/css/help_widget.css"]
