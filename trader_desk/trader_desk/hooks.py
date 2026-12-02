app_name = "trader_desk"
app_title = "Trader Desk"
app_publisher = "Kordalo"
app_description = "Quick trades, supplier-wise stock and profit, expenses and daily wages"
app_email = "support@kordalo.com"
app_license = "gpl-3.0"

required_apps = ["kordalo"]

add_to_apps_screen = [
	{
		"name": app_name,
		"logo": "/assets/kordalo/images/kordalo-logo.svg",
		"title": app_title,
		"route": "/app/trader-desk",
	}
]

after_install = "trader_desk.install.after_install"
after_migrate = "trader_desk.install.after_install"

doc_events = {
	"Journal Entry": {"on_cancel": "trader_desk.journal.forget_cancelled_journal"},
}
