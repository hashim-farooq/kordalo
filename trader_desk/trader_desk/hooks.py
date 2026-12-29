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
		# Only shown to people who can open it (cashiers use the Point of Sale instead).
		"has_permission": "trader_desk.install.can_use_trader_desk",
	}
]

after_install = "trader_desk.install.after_install"
after_migrate = ["trader_desk.install.after_install", "trader_desk.install.sync_all_left_columns"]

# A Company's "Delete Transactions" clears invoices and entries; the stock register is a count of real
# goods and is kept.
company_data_to_be_ignored = [
	"Trader Stock Item",
	"Trader Stock Movement",
	"Trader Production Process",
	"Trader Production Entry",
]

doc_events = {
	"Journal Entry": {"on_cancel": "trader_desk.journal.forget_cancelled_journal"},
	# The Trader Desk icon in Kordalo's left column only for people who can open it.
	"User": {"validate": "trader_desk.install.sync_left_column"},
}
