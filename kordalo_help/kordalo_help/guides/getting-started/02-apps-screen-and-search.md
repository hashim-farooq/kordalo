---
title: Finding Your Way Around (Apps Screen and Search Bar)
summary: What the apps screen shows, how the left sidebar works, and how to open any list, form or report from the search bar.
app: kordalo
keywords: [apps screen, tile missing, not permitted, trader desk tile, desk, home, sidebar, menu, search bar, awesome bar, ctrl+k, find, open report, navigation, kahan hai, dhoondna]
---

# Finding Your Way Around (Apps Screen and Search Bar)

**Where:** After you log in → the apps screen (address ending in `/desk`). Inside Kordalo: the column of icons on the far left, the sidebar next to it, and **Search** at the top of the sidebar.

## The apps screen

After logging in you see the apps screen. Every office user sees the same tiles:

- **Kordalo**: the full system: accounts, selling, buying, stock, setup and reports.
- **Trader Desk** (if installed): quick purchases, quick sales, supplier balances, stock and profit, expenses and daily wages, all on one page.
- **Help**: these guides and the help assistant.

Click a tile to open it. A tile showing does not mean you can use that app:

- Opening **Trader Desk** without the **Accounts User** or **Accounts Manager** role gives a **Not permitted** message. Cashiers use the Point of Sale instead (Kordalo → **Selling** → **POS**). To use Trader Desk, ask a user with the System Manager role to add the role (see *Adding Users and Roles*).
- If the **Trader Desk** tile is missing, Trader Desk is not installed on your site. Roles do not hide it.

To come back to the apps screen from anywhere, click the logo at the top of the left column of icons (its tooltip says **All apps**), or go to your Kordalo address ending in `/desk` (for example `https://yourshop.kordalo.com/desk`).

## The left column of icons and the sidebar

Inside **Kordalo** there are two parts on the left:

1. **A narrow column of icons** (the dock). Each icon is one area. Point at an icon to see its name: **Setup**, **Accounts**, **Selling**, **Buying** and **Stock**. (Areas a trading business doesn't use, such as Manufacturing and Projects, are hidden.) Click one to switch area. If you do not see the column, move the pointer to the very left edge of the window and it slides out (this is the **Floating** dock setting under user menu → **Settings** → **Appearance**). You can also click the area name at the top of the sidebar and pick from **Modules**.
2. **The sidebar** next to it, listing the pages of that area. Extra links sit under headings (such as **Reports** or **Setup**) that you click to open.

What the main areas contain:

- **Accounts**: Chart of Accounts, Sales Invoice, Purchase Invoice, Payment Entry, Journal Entry; **Reports** (General Ledger, Trial Balance, Profit and Loss, Balance Sheet, Accounts Receivable, Accounts Payable and more); **Setup** (Company, Fiscal Year, Mode of Payment and more).
- **Selling**: Customer, Quotation, Sales Order, Delivery Note, Sales Invoice; **Reports** (including Accounts Receivable Summary and Gross Profit); **Items** (Item, Price List); **POS** (POS, POS Profile).
- **Buying**: Supplier, Purchase Order, Purchase Receipt, Purchase Invoice and more; **Reports** (including Accounts Payable Summary); **Items** (Item, Price List).
- **Stock**: Item, Warehouse, Stock Entry, Stock Reconciliation, Purchase Receipt, Delivery Note; **Reports** (Stock Ledger, Stock Balance and more); **Setup** (Unit of Measure (UOM) and more).
- **Setup**: Company, Users; **Access** (Role, User Permissions); **Printing**; **Settings**.

You only see the areas and pages your roles allow.

At the bottom of the sidebar are your picture (or initials), name and email. Click it for the user menu: **Settings**, **Reload** and **Logout**.

## The search bar (Awesome Bar)

The search is the fastest way to open anything.

1. Click **Search** at the top of the sidebar, or press **Ctrl + K** (on a Mac: **⌘ + K**). A box opens that says **Search or type a command**.
2. Start typing what you want, for example `Sales Invoice`, `Stock Balance` or `General Ledger`.
3. Pick from the list that appears and press **Enter**.

Useful things to type:

- A list: `Customer List`, `Item List`, `User List`, `Company List`.
- A new record: `New Sales Invoice`, `New Customer`, `New Item`.
- A report: `Stock Balance`, `Accounts Receivable`, `Profit and Loss`.
- A name: type a customer, supplier or item name to open its record.

If **Search** is missing from the sidebar, open the user menu → **Settings** → **Preferences** and turn on **Show search bar**, then reload the page.

## Lists, forms and the "Add" button

- A **list** shows many records (for example all Sales Invoices). Use the filters at the top to narrow it.
- To make a new record, click the **Add** button at the top right of a list (for example **Add Customer**).
- A **form** shows one record. Click **Save** at the top right (or press **Ctrl + S**). Until you save, the form shows **Not Saved**. If you leave out a mandatory field, a **Missing Fields** message lists what to fill in.
- Some records (invoices, payments, journal entries, stock reconciliations) must also be **submitted**. A saved but not submitted record is a **Draft** and does not count in your accounts or stock yet. After saving, the button at the top right changes to **Submit**. Click it and answer **Yes** to "Permanently Submit ...?".
- A submitted record cannot be edited. To correct it, click **Cancel** (answer **Yes**), then **Amend**: this makes a new draft copy you can fix, save and submit.
