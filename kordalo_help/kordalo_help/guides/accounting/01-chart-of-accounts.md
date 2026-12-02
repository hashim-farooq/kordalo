---
title: Chart of Accounts
summary: How the chart of accounts is organised, how to add a bank, cash or expense account, and how to open an account's ledger.
app: kordalo
roles_any: [Accounts Manager, Accounts User]
keywords: [chart of accounts, accounts, coa, ledger accounts, add account, bank account, cash account, expense account, khata, account head, hisaab ke khatay]
---

# Chart of Accounts

**Where:** Kordalo → **Accounts** (in the column of icons on the left) → **Chart of Accounts**, or type `Chart of Accounts` in the search bar.

## How the chart is organised

The chart of accounts is a tree. At the top are five types (root types):

- **Asset** (Application of Funds): things you own, such as **Cash**, **Bank Accounts**, **Debtors** (customers who owe you), **Stock In Hand**, **Employee Advances**.
- **Liability** (Source of Funds): what you owe, such as **Creditors** (suppliers), **Duties and Taxes**, loans.
- **Equity**: the owner's capital, **Retained Earnings**, and **Owner Drawings** (added by Trader Desk when first used).
- **Income**: **Sales**, **Service**, other income.
- **Expense**: **Cost of Goods Sold**, **Salary**, **Office Rent**, **Utility Expenses**, **Freight and Forwarding Charges** and many more.

Accounts with a folder icon are **groups**; they only add up the accounts inside them. You post entries only to non-group accounts. Account names end with the company short code, for example `Cash - AB`.

Choose the **Company** at the top of the tree if you have more than one.

## Adding an account (for example a bank account)

1. Open **Chart of Accounts**.
2. Click the group the new account belongs under, for example **Bank Accounts** (inside **Application of Funds (Assets)** → **Current Assets**), or **Indirect Expenses** (inside **Expenses**) for a new expense. Click the arrow next to a group to open it.
3. Click **Add Child** (it shows only on group accounts).
4. Type the **New Account Name**, for example "Meezan Bank" or "Loading and Unloading".
5. Leave **Is Group** unticked.
6. Set **Account Type**:
   - **Bank** for a bank account, **Cash** for a cash box. Trader Desk only shows accounts with type Cash or Bank in its **Paid from** / **Received into** boxes.
   - Leave empty for a normal expense account.
7. Click **Create New**.

New expense accounts appear in the Trader Desk **Expense type** list the next time you open or reload Trader Desk.

Adding accounts needs the **Accounts User** or **Accounts Manager** role. If you do not see **Add Child**, check that you clicked a group, not a single account.

## Opening an account's ledger

Click an account in the tree, then click **View Ledger**. This opens the **General Ledger** report for that account for the current fiscal year (see *General Ledger*).

## Renaming or disabling an account

Click the account in the tree, then **Update Account Name / Number** to rename it. To stop using it, click **Edit** to open the account form, tick **Disable** and save. Accounts that already have entries cannot be deleted ("Account with existing transaction can not be deleted"), only disabled.

## Who should change the chart

Only your accountant or an **Accounts Manager** should add, move or change accounts. A wrong account type can make reports and Trader Desk lists wrong.
