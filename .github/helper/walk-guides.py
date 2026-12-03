"""Click through every "where to click" path in the Help guides in a real browser.

Logs in to a client site as its owner, then for each "**A** → **B** → **C**" path that starts at an
icon in the left column it clicks the icon, the sidebar entry and the item, and checks that a real
screen opened (no "Not Found" / "Not Permitted"). Trader Desk tabs and buttons are checked on the
Trader Desk page. Run by smoke-test.sh inside the Playwright image on the compose network.

Usage: python walk-guides.py <guides dir>   (env: SITE_URL, LOGIN_USER, LOGIN_PASSWORD; the site's name must resolve, e.g. --add-host)
"""

import os
import re
import sys
from pathlib import Path

from playwright.sync_api import TimeoutError as PlaywrightTimeout
from playwright.sync_api import sync_playwright

BOLD = re.compile(r"\*\*(.+?)\*\*")
CHAIN = re.compile(r"\*\*[^*\n]+?\*\*(?:\s*\([^)\n]*\))?(?:\s*→\s*\*\*[^*\n]+?\*\*(?:\s*\([^)\n]*\))?)+")
TRADER_DESK = re.compile(r"Trader Desk\s*→\s*(.+?)(?:[.;]\s|$)", re.M)
ERROR_TEXT = ("Page Not Found", "Not Permitted", "Insufficient Permission", "Something went wrong")


def guide_paths(root: Path) -> tuple[list[tuple[str, list[str]]], list[tuple[str, list[str]]]]:
	menu, trader = [], []
	for file in sorted(root.rglob("*.md")):
		if file.name in ("FORMAT.md", "README.md"):
			continue
		text = file.read_text(encoding="utf-8").split("\n---", 1)[-1]
		name = str(file.relative_to(root))
		for match in CHAIN.finditer(text):
			if re.search(r"Trader Desk\s*→\s*$", text[max(0, match.start() - 20) : match.start()]):
				continue
			chain = re.sub(r"(\*\*)\s*\([^)]*\)", r"\1", match.group(0))
			menu.append((name, [m.group(1).strip() for m in BOLD.finditer(chain)]))
		for match in TRADER_DESK.finditer(text):
			labels = []
			for part in re.split(r"\s*→\s*", match.group(1)):
				found = BOLD.search(part)
				if not found:
					break
				labels.append(found.group(1).strip())
			if labels:
				trader.append((name, labels))
	return menu, trader


def screen_ok(page) -> str | None:
	body = page.locator("body").inner_text(timeout=10_000)
	for text in ERROR_TEXT:
		if text in body:
			return f'the screen says "{text}"'
	return None


def settle(page) -> None:
	"""Wait for the screen, not for network idle: reports and the till keep a live connection open."""
	page.wait_for_load_state("domcontentloaded")
	page.wait_for_timeout(1200)


def open_kordalo(page, base: str) -> None:
	"""Apps screen -> the Kordalo tile, which fills the left column with its icons (as a person would)."""
	page.goto(base + "/desk", wait_until="domcontentloaded")
	page.get_by_text("Kordalo", exact=True).first.click()
	page.locator(
		"button.dock-item[aria-label='Selling'], button.dock-item[aria-label='Accounts']"
	).first.wait_for(timeout=20_000)


def walk_menu(page, base: str, labels: list[str], docks: set[str]) -> str | None:
	open_kordalo(page, base)
	icon = page.locator(f'button.dock-item[aria-label="{labels[0]}"]')
	if not icon.count():
		return f"no {labels[0]!r} icon in the left column"
	icon.first.click()
	settle(page)
	for label in labels[1:3]:
		item = page.locator(".sidebar-item-label", has_text=re.compile(rf"^\s*{re.escape(label)}\s*$"))
		if not item.count():
			return f"no {label!r} in the sidebar after {' → '.join(labels[: labels.index(label)])}"
		before = page.url
		item.first.click()
		settle(page)
		if page.url != before:
			break  # opened a screen; later steps are buttons on that screen
	return screen_ok(page)


def main() -> int:
	root = Path(sys.argv[1])
	base = os.environ["SITE_URL"].rstrip("/")
	menu, trader = guide_paths(root)
	failures, checked = [], 0
	with sync_playwright() as p:
		browser = p.chromium.launch()
		context = browser.new_context(viewport={"width": 1440, "height": 900})
		page = context.new_page()
		login = context.request.post(
			base + "/api/method/login",
			data={"usr": os.environ["LOGIN_USER"], "pwd": os.environ["LOGIN_PASSWORD"]},
		)
		if not login.ok:
			print(f"login failed: HTTP {login.status}")
			return 1
		open_kordalo(page, base)
		docks = {
			page.locator("button.dock-item").nth(i).get_attribute("aria-label") or ""
			for i in range(page.locator("button.dock-item").count())
		}
		print(f"left column: {', '.join(sorted(d for d in docks if d))}")
		areas = docks - {"Notifications", "Search", "User Menu", ""}
		expected = {"Setup", "Accounts", "Selling", "Buying", "Stock", "Trader Desk"}
		if areas != expected:
			print(f"FAIL left column shows {sorted(areas)}, expected only {sorted(expected)}")
			failures.append("left column")

		# Trader Desk is also an icon in Kordalo's left column, and it opens Trader Desk.
		try:
			open_kordalo(page, base)
			page.locator('button.dock-item[aria-label="Trader Desk"]').first.click()
			page.wait_for_url(re.compile(r"/trader-desk"), timeout=15_000)
			print("ok   left column → Trader Desk opens Trader Desk")
		except PlaywrightTimeout:
			print(f"FAIL left column Trader Desk icon did not open Trader Desk (at {page.url})")
			failures.append("trader desk icon")

		# The Help tab is on every desk screen and opens the assistant panel there.
		# ... and tells the assistant which screen you are on.
		for path, expected_screen in (
			("/desk/sales-invoice/new", "sales invoice"),
			("/desk/trader-desk", "trader desk"),
			("/desk/stock", "stock"),
		):
			page.goto(base + path, wait_until="domcontentloaded")
			try:
				page.locator("button.kh-tab").wait_for(timeout=15_000)
				settle(page)
				page.locator("button.kh-tab").click()
				page.locator(".kh-panel:not([hidden]) textarea").wait_for(timeout=5_000)
				screen = page.locator(".kh-panel-screen").inner_text()
				if expected_screen not in screen.lower():
					print(f"FAIL Help tab on {path} thinks the screen is {screen!r}")
					failures.append(f"help screen {path}")
				else:
					print(f"ok   Help tab on {path} (screen: {screen})")
				page.locator(".kh-panel-close").click()
			except PlaywrightTimeout:
				print(f"FAIL Help tab missing or not opening on {path}")
				failures.append(f"help tab {path}")

		for name, labels in menu:
			if labels[0] not in docks:
				continue  # not a menu path (e.g. a field or button name)
			checked += 1
			error = "timed out"
			for _attempt in range(2):  # one retry: a slow first load is not a wrong path
				try:
					error = walk_menu(page, base, labels, docks)
					break
				except PlaywrightTimeout:
					error = "timed out"
			status = "ok  " if not error else "FAIL"
			print(f"{status} {name}: {' → '.join(labels)}{'' if not error else '  -- ' + error}")
			if error:
				failures.append(name)

		page.goto(base + "/desk/trader-desk", wait_until="domcontentloaded")
		page.wait_for_timeout(1500)
		body = page.locator("body").inner_text()
		for name, labels in trader:
			checked += 1
			missing = [label for label in labels if label not in body]
			# Labels inside dialogs (opened by a button) are only checked when a tab is clicked first.
			for label in list(missing):
				# Only what is visible on the page: the left column also has labels like "Setup".
				tab = page.get_by_text(labels[0], exact=True).locator("visible=true")
				if tab.count():
					try:
						tab.first.click(timeout=10_000)
					except PlaywrightTimeout:
						continue
					page.wait_for_timeout(800)
					if label in page.locator("body").inner_text():
						missing.remove(label)
			status = "ok  " if not missing else "FAIL"
			print(
				f"{status} {name}: Trader Desk → {' → '.join(labels)}{'' if not missing else '  -- not on screen: ' + ', '.join(missing)}"
			)
			if missing:
				failures.append(name)
		browser.close()
	menu_checked = checked - len(trader)
	print(
		f"{checked} paths clicked through ({menu_checked} menu, {len(trader)} Trader Desk), {len(failures)} failed"
	)
	if menu_checked < 30:
		print("FAIL: too few menu paths were clicked; the walk did not reach Kordalo's left column")
		return 1
	return 1 if failures else 0


if __name__ == "__main__":
	sys.exit(main())
