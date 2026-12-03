---
title: Accounts Receivable and Payable (Who Owes Whom)
summary: How to see which customers owe you and which suppliers you owe, invoice by invoice and by age, and how this compares with Trader Desk balances.
app: kordalo
roles_any: [Accounts User, Accounts Manager, Auditor]
keywords: [accounts receivable, accounts payable, debtors, creditors, udhaar, baqaya, outstanding, dues, wasooli list, ageing, overdue, customer balance, supplier balance, customer ledger summary, customer and supplier, set off, hisaab barabar]
---

# Accounts Receivable and Payable (Who Owes Whom)

**Where:** Kordalo → **Accounts** (in the column of icons on the left) → **Reports** → **Accounts Receivable** or **Accounts Payable**. The summaries are in **Selling** → **Reports** → **Accounts Receivable Summary** and **Buying** → **Reports** → **Accounts Payable Summary**. You can also type any of these names in the search bar.

## Accounts Receivable: customers who owe you

1. Open **Accounts Receivable**.
2. Check **Company** and **Report Date** (balances as at this date).
3. Optionally, for one customer: set **Party Type** to **Customer** first, then choose the customer in **Party** (the list stays empty until **Party Type** is set).

Each unpaid invoice is listed with the invoice amount, paid amount, **outstanding** amount and how many days old it is, split into age columns (for example 0-30, 31-60 days). Use it as your collection (wasooli) list.

**Ageing Based On** sets whether age is counted from the **Due Date** (the default) or the **Posting Date**.

From a customer's record you can also click **View** → **Accounts Receivable** to open this report for that customer only.

## Accounts Payable: suppliers you owe

Open **Accounts Payable**. It works the same way for supplier bills: what you owe, bill by bill, and how old each bill is. From a supplier's record, click **View** → **Accounts Payable** to see that supplier only.

## Totals per party

- **Accounts Receivable Summary** and **Accounts Payable Summary**: one line per customer or supplier with their total outstanding and ageing.
- **Customer Ledger Summary** and **Supplier Ledger Summary** (type the name in the search bar): one line per party with opening balance, invoiced, paid and closing balance for a date range.

## Trader Desk balances

Trader Desk → **Suppliers & Customers** shows the same balances in a simple table (Opening, Purchases or Sales, Payments, Closing Balance, Status). It reads the same ledger, so the closing balances match the summaries above.

## Advances

A customer who paid more than their invoices, or a supplier you paid in advance, shows a negative outstanding (in Trader Desk: status **Advance**). The party's total balance is correct, but the advance is not set against later invoices or bills by itself, so those still show as unpaid one by one. To match them, use **Get Advances Received** / **Get Advances Paid** on the new invoice, or the **Payment Reconciliation** tool (type `Payment Reconciliation` in the search bar). See *Receiving Payments* and *Paying Suppliers*.

## Same person is a customer and a supplier

Kordalo shows their customer balance in Accounts Receivable and their supplier balance in Accounts Payable, separately. To settle one against the other, make a Journal Entry with a **Creditors** row (**Party Type** Supplier, **Debit**) and a **Debtors** row (**Party Type** Customer, **Credit**) for the same amount. See *Journal Entries*.
