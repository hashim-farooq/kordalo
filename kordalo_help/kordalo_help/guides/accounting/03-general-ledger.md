---
title: General Ledger (Account and Party Statements)
summary: How to use the General Ledger report to see every entry in an account, or a customer's or supplier's full statement (khata).
app: kordalo
roles_any: [Accounts User, Accounts Manager, Auditor]
keywords: [general ledger, gl, ledger, khata, statement, account statement, party ledger, customer statement, supplier statement, hisaab, cash book, bank book]
---

# General Ledger (Account and Party Statements)

**Where:** Kordalo → **Accounts** (in the column of icons on the left) → **Reports** → **General Ledger**, or type `General Ledger` in the search bar.

## What the General Ledger shows

Every submitted accounting entry, one line each, with date, account, debit, credit, running balance, the party, and the document (voucher) that made it. It starts with the **Opening** balance and ends with the **Closing** balance for the period.

## A customer's or supplier's statement (khata)

1. Open **General Ledger**.
2. Check **Company**, **From Date** and **To Date**.
3. Set **Party Type** to **Customer** or **Supplier**.
4. Choose the **Party**.
5. The report shows all invoices, payments, returns and opening balances for that party, with a running balance. It refreshes by itself when you change a filter.

If the list is empty, widen **From Date** and **To Date**: by default the report covers only the last month.

Faster ways to get the same report:

- On the customer or supplier record, click **View** (top right) → **Accounting Ledger**.
- In Trader Desk → **Suppliers & Customers**, click **Ledger** on the party's row.

## Cash book or bank book

1. Open **General Ledger**.
2. In **Account**, choose your cash account (for example `Cash - AB`) or bank account.
3. Set the dates.

You now see every amount in and out of that account, like a cash book.

## Useful options

- **Categorize by**: group lines by voucher, account or party (**Categorize by Voucher (Consolidated)** shows one line per document).
- **Show Remarks**: add the remarks column (useful for Trader Desk notes).
- **Show Cancelled Entries**: include cancelled entries (normally hidden).

## Printing, PDF and Excel

Use the **⋯** menu at the top right: **Print**, **PDF**, or **Export** (Excel or CSV). Printing or exporting needs permission to print or export, which most accounting roles have. A printed party ledger is a good statement to send a customer or supplier.
