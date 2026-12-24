app_name = "kordalo_control"
app_title = "Kordalo Control"
app_publisher = "Kordalo"
app_description = "Create and manage client sites, their companies and users"
app_email = "support@kordalo.com"
app_license = "gpl-3.0"

add_to_apps_screen = [
	{
		"name": app_name,
		"logo": "/assets/kordalo/images/kordalo-logo.svg",
		"title": "Clients",
		"route": "/app/client-site",
	}
]

after_install = "kordalo_control.install.after_install"
boot_session = "kordalo_control.install.boot_session"

scheduler_events = {
	"daily_long": ["kordalo_control.api.refresh_all", "kordalo_control.api.delete_old_help_gaps"],
}
