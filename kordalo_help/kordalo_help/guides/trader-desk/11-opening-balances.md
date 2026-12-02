---
title: Opening Balances for Suppliers and Customers
summary: How to enter what you owed suppliers and what customers owed you on the day you start using Kordalo, including advances.
app: trader_desk
roles_any: [Accounts User, Accounts Manager]
keywords: [opening balance, purana khata, old balance, previous balance, udhaar, baqaya, carry forward, start balance, advance, peshgi]
---

# Opening Balances for Suppliers and Customers

**Where:** Trader Desk → **Setup** tab → **Enter Opening Balances**.

## When to use this

When you start using Kordalo, your old khata already has balances: money you owe suppliers and money customers owe you. Enter these once, dated on (or just before) your start date. After that, enter only new trades and payments.

Add the suppliers and customers first (see *Suppliers* and *Customers*).

## Entering opening balances

1. Open Trader Desk, check the **Company**, and open the **Setup** tab.
2. Click **Enter Opening Balances**.
3. In **Type**, choose **Supplier** or **Customer**. (Do suppliers and customers in two separate rounds.)
4. Set the **Date**: your start date.
5. In **Balances**, add one row per party:
   - **Supplier / Customer**: choose the party.
   - **Opening balance**: the amount.
6. Click **Post**.

A green message "Opening balances posted." appears. Check them on the **Suppliers & Customers** tab.

## Positive and negative amounts

- **Positive**: you owe the supplier, or the customer owes you. This is the normal case.
- **Negative**: an advance. You paid the supplier in advance, or the customer paid you in advance.

Example for suppliers: Rahim Traders 150,000 (you owe him), Karim & Sons −20,000 (you paid him 20,000 in advance).

Rows with a zero amount or no party are skipped.

## What happens in the accounts

Kordalo posts one **Journal Entry** with **Entry Type** "Opening Entry". Each party's balance goes to their receivable or payable account, and the difference goes to the **Temporary Opening** account. When all opening balances and opening stock are in, your accountant moves the Temporary Opening balance to capital.

## Mistakes and entering twice

Posting again adds new balances on top; it does not replace the old ones. If you made a mistake, open the Journal Entry (from the party's **Ledger** on the Suppliers & Customers tab), **Cancel** it, and post the balances again.

Supplier balances can also come from the Excel workbook import. The import skips suppliers that already have an opening balance, but entering them here adds a second one, so do not enter the same suppliers twice.

## Opening balances by invoice (optional)

If you want each old unpaid invoice listed separately (with its own date and number), your accountant can use the **Opening Invoice Creation Tool** in Kordalo instead (type `Opening Invoice Creation Tool` in the search bar). Use one method or the other for each party, not both.
