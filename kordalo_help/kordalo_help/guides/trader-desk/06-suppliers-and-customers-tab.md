---
title: Supplier and Customer Balances (Suppliers & Customers Tab)
summary: How to read supplier and customer balances in Trader Desk, what Payable, To Receive, Advance and Settled mean, and how to open a party's ledger.
app: trader_desk
roles_any: [Accounts User, Accounts Manager]
keywords: [supplier balance, customer balance, khata, udhaar, baqaya, payable, receivable, debtors, creditors, ledger, statement, advance, download csv, kitna dena baqi, kitna lena baqi, outstanding, owe, who owes]
---

# Supplier and Customer Balances (Suppliers & Customers Tab)

**Where:** Trader Desk → **Suppliers & Customers** tab.

**Who can use this:** users with the **Accounts User** or **Accounts Manager** role (the Owner, Accountant and Trader presets). Cashiers use the Point of Sale instead.

## Switching between suppliers and customers

At the top of the tab are two buttons:

- **Suppliers**: people you buy from.
- **Customers (Debtors)**: people you sell to.

The highlighted button is the one you are looking at. The period comes from the **From** and **To** boxes at the top of Trader Desk.

## What the columns mean

- **Name**: the supplier or customer. Click it to open their record.
- **Opening**: balance before the **From** date.
- **Purchases (Bills)** / **Sales (Invoices)**: bills or invoices posted in the period (amounts that increase the balance). An opening balance dated inside the period is counted here, not in **Opening**.
- **Payments Made** / **Payments Received**: payments in the period, plus returns (debit or credit notes) and anything else that reduces the balance.
- **Closing Balance**: balance at the **To** date.
- **Status**:
  - **Payable**: you owe this supplier.
  - **To Receive**: this customer owes you.
  - **Advance**: the balance is the other way round. You paid the supplier more than their bills, or the customer paid you more than their invoices.
  - **Settled**: nothing owed either way.

The **Total** row at the bottom adds up each column.

## Pay or receive from the table

Click **Pay** (suppliers) or **Receive** (customers) on a row. The payment window opens with that party already chosen. See *Paying Suppliers and Receiving from Customers in Trader Desk*.

## Seeing a party's full ledger (khata)

Click **Ledger** on a row. Kordalo opens the **General Ledger** report filtered to that supplier or customer, for the same company and period. It lists every bill, invoice, payment and opening entry with a running balance. You can print it or send it to the party as a statement.

## Downloading the balances

Click **Download CSV** to save the table as a file you can open in Excel.

## Opening balances

If a party's **Opening** looks wrong at your start date, the opening balance may not have been entered, or it is dated on or after the **From** date (then it shows under **Purchases (Bills)** / **Sales (Invoices)** instead). See *Opening Balances for Suppliers and Customers*.

## If a party is missing

Only suppliers or customers with at least one posted entry up to the **To** date are listed, so a new supplier with no bills yet does not appear. Check the **Company** and the **To** date at the top. If you see a "not permitted" message, you need the **Accounts User** role.
