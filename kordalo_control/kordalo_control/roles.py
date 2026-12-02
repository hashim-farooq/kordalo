"""Role presets for users created on client sites. Roles missing on a site are skipped."""

ROLE_PRESETS: dict[str, list[str]] = {
	"Owner": [
		"System Manager",
		"Accounts Manager",
		"Accounts User",
		"Sales Manager",
		"Sales User",
		"Purchase Manager",
		"Purchase User",
		"Stock Manager",
		"Stock User",
		"Item Manager",
		"Report Manager",
		"Sales Master Manager",
		"Purchase Master Manager",
		"HR User",
	],
	"Accountant": [
		"Accounts Manager",
		"Accounts User",
		"Auditor",
		"Sales Manager",
		"Sales User",
		"Purchase Manager",
		"Purchase User",
		"Stock Manager",
		"Stock User",
		"Item Manager",
		"Report Manager",
		"Sales Master Manager",
		"Purchase Master Manager",
		"HR User",
	],
	"Trader": ["Accounts User", "Sales User", "Purchase User", "Stock User", "HR User"],
	"Cashier": ["Sales User", "Stock User"],
}

PRESET_HELP = {
	"Owner": "Everything, including users and settings",
	"Accountant": "Companies, accounts, buying, selling, stock and reports",
	"Trader": "Trader Desk: buying, selling, payments, stock",
	"Cashier": "Point of Sale: open the till, sell, close and count cash",
}


def roles_for(preset: str) -> list[str]:
	if preset not in ROLE_PRESETS:
		raise ValueError(f"Unknown role preset: {preset}")
	return ROLE_PRESETS[preset]
