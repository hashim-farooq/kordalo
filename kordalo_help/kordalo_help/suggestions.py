"""Questions to start with, shown in the empty chat: a few that fit the person's job.

They are only examples of what to ask, picked from their roles; clicking one asks it.
"""

from kordalo_help import config
from kordalo_help.assistant import ADMIN_ROLE, asker_roles

MAX_SUGGESTIONS = 4

# First match wins: (any of these roles, questions about their business, questions about using Kordalo)
BY_JOB = (
	(
		{ADMIN_ROLE},
		["How is this month going compared with last month?", "Who owes me the most?"],
		["What should each of my staff do in Kordalo?", "How do I add a user for my cashier?"],
	),
	(
		{"Accounts Manager", "Accounts User"},
		["Which customer bills are overdue?", "How much cash and bank money do we have?"],
		["What should I check at the end of the month?", "How do I correct a wrong invoice?"],
	),
	(
		{"Stock Manager", "Purchase Manager", "Purchase User"},
		["Which items are running low?"],
		["How do I receive goods from a supplier?", "How do I correct stock after a count?"],
	),
	(
		{"Sales Manager", "Sales User"},
		["Which items have run out?"],
		[
			"How do I close the till?",
			"How do I give a discount?",
			"A customer brought goods back. What do I do?",
		],
	),
	(
		{"Stock User"},
		["Which items are running low?"],
		["How do I move stock to another warehouse?", "How do I write off damaged goods?"],
	),
)
# The admin's questions about the business are about money, which System Manager alone can't see.
ACCOUNTS_ROLES = {"Accounts Manager", "Accounts User"}
ANYONE = ["What can I do in Kordalo?", "How do I find something quickly?"]


def for_user(user: str) -> list[str]:
	roles = set(asker_roles(user))
	can_look_up = config.lookups_enabled() and any(
		provider.kind == "anthropic" for provider in config.configured_providers()
	)
	for wanted, business, guides in BY_JOB:
		if roles & wanted:
			if wanted == {ADMIN_ROLE} and not roles & ACCOUNTS_ROLES:
				business = []
			return [*(business if can_look_up else []), *guides][:MAX_SUGGESTIONS]
	return list(ANYONE)
