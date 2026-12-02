---
title: Cash Expenses and Owner Drawings
summary: How to record shop expenses (rent, electricity, transport) and money the owner takes out, from the Trader Desk Expenses & Drawings tab.
app: trader_desk
roles_any: [Accounts User, Accounts Manager]
keywords: [expense, kharcha, kharchay, rent, kiraya, bijli, electricity, gas, transport, rickshaw, kiraya gari, loading, palledari, petrol, chai, chai pani, tea, mehman, phone, mobile, stationery, repair, salary, tankhwah, which account, expense type, drawing, owner drawing, ghar kharch, personal use, cash out]
---

# Cash Expenses and Owner Drawings

**Where:** Trader Desk → **Expenses & Drawings** tab → **Add Expense** or **Owner Drawing**.

**Who can use this:** users with the **Accounts User** or **Accounts Manager** role (the Owner, Accountant and Trader presets). Cashiers cannot.

## Adding an expense

Use this for money spent on running the business: rent, electricity, transport, loading, tea, stationery and so on.

1. Open the **Expenses & Drawings** tab.
2. Click **Add Expense**.
3. Check the **Date**.
4. Choose the **Expense type**. This is the expense account, for example `Office Rent - AB`, `Utility Expenses - AB` or `Freight and Forwarding Charges - AB`.
5. Type the **Amount**.
6. Choose **Paid from**: the cash or bank account the money came out of. Your default cash/bank account (from Setup) is filled in if set.
7. Optionally write a **Note** (for example "June rent" or "rickshaw for delivery").
8. Click **Save**.

A green message "Entry recorded." appears and the entry shows in the table.

See *Which expense type to choose* below. The **Expense type** list shows all the company's expense accounts except stock-related ones (such as Cost of Goods Sold and Stock Adjustment). If the type you need is missing, ask your accountant to add an expense account (see *Chart of Accounts*).

If it does not save: "Choose an expense account of ..." means **Expense type** is empty or wrong; "Enter an amount greater than zero." means the amount is missing.

Daily wages and salary advances for workers set up on the **Staff** tab are entered there, not here (see *Daily Wages and Salary Advances*).

## Which expense type to choose

The standard chart of accounts gives every new company these expense accounts. The list shows them with your company's short code at the end (for example `Office Rent - AB`).

| Expense | Expense type |
|---|---|
| Shop or godown rent (kiraya) | **Office Rent** |
| Electricity (bijli), gas, water | **Utility Expenses** |
| Phone, mobile, internet | **Telephone Expenses** |
| Tea, chai-pani, food for guests or customers | **Entertainment Expenses** |
| Transport to deliver goods, rickshaw, loading (palledari), freight | **Freight and Forwarding Charges** |
| Your own travel (bus fare, petrol for a trip) | **Travel Expenses** |
| Monthly salary paid in one amount | **Salary** |
| Shop repairs, cleaning | **Office Maintenance Expenses** |
| Paper, receipt books, printing | **Print and Stationery** |
| Bank charges | **Bank Charges** |
| Anything else small | **Miscellaneous Expenses** |

Daily wages and salary advances go on the **Staff** tab instead (it also posts to **Salary**).

## Recording an owner drawing

Use this when the owner takes money from the business for personal or household use (ghar kharch). It is not a business expense, so it does not reduce profit.

1. On the **Expenses & Drawings** tab, click **Owner Drawing**.
2. Check the **Date**, type the **Amount**, choose **Paid from**, and add a **Note** if you like.
3. Click **Save**.

Kordalo posts drawings to an equity account called **Owner Drawings**. It creates this account the first time it is needed.

## The table of entries

The tab lists expenses and drawings made in Trader Desk between the **From** and **To** dates (up to 200 entries, newest first). Journal Entries made elsewhere in Kordalo are not listed here.

Columns: **Date**, **Type** (Expense or Owner Drawing), **Account**, **Paid From**, **Note**, **Amount** and **Reference**. **Reference** is the Journal Entry Kordalo created. Click it to open it.

The **Total** row adds up the amounts.

## What happens in the accounts

Each entry is saved as a submitted **Journal Entry**: the expense (or Owner Drawings) account goes up and the cash or bank account goes down by the same amount. Expenses appear in the **Profit and Loss** report; drawings appear in the **Balance Sheet** under equity.

## Correcting an entry

1. Click the **Reference** number to open the Journal Entry.
2. Click **Cancel**. The cancelled entry no longer counts in your accounts or reports.
3. The row disappears from the Trader Desk table at the same time.
4. Add the entry again correctly.
