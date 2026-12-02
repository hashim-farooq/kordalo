---
title: Receiving Payments from Customers
summary: How to record money received from a customer with a Payment Entry, from an invoice or on its own, and match it to unpaid invoices.
app: kordalo
roles_any: [Accounts User, Accounts Manager]
keywords: [payment entry, receive payment, wasooli, collection, customer paid, raqam mili, cash received, bank transfer, cheque, advance from customer, outstanding]
---

# Receiving Payments from Customers

**Where:** Kordalo → **Accounts** (in the column of icons on the left) → **Payment Entry**, or type `New Payment Entry` in the search bar. Also from a submitted Sales Invoice → **Create** → **Payment**.

Trader Desk users can use **Receive from Customer** instead; it creates the same Payment Entry and matches it to the oldest invoices for you.

## From the invoice (easiest)

1. Open the submitted, unpaid **Sales Invoice**.
2. Click **Create** → **Payment** (the **Create** button is at the top right; it only shows **Payment** while something is still owed). A new **Payment Entry** opens with the customer, amount and invoice already filled in.
3. Choose **Mode of Payment** (for example **Cash**). Kordalo fills **Account Paid To** with the matching account. Check it is the right cash or bank account.
4. If the customer paid less than the full amount, change **Paid Amount**, and change the **Allocated** amount in the **Payment References** table to match.
5. For a bank payment, fill **Cheque/Reference No** and **Cheque/Reference Date**. They are required when the account is a bank account.
6. Save (**Ctrl + S**), then click **Submit**.

The invoice status changes to **Paid** or **Partly Paid**.

## A payment covering several invoices

1. Open the **Payment Entry** list and click **Add Payment Entry**.
2. Set **Payment Type** to **Receive**.
3. Set **Party Type** to **Customer** and choose the **Party**.
4. Check **Account Paid To** (your cash or bank account).
5. Type the **Paid Amount**.
6. Click **Get Outstanding Invoices**. A **Filters** window opens. The **From Date** starts 30 days back, so older invoices are left out: clear **From Date** or set it earlier. Keep **Allocate Payment Amount** ticked. Click **Get Outstanding Invoices** in the window. The unpaid invoices appear in **Payment References**.
7. Kordalo allocates the amount to the invoices, oldest first. Check the **Allocated** column, and remove rows you do not want to pay.
8. Save and **Submit**.

The **Get Outstanding Invoices** button only appears after **Party**, **Account Paid From** and **Account Paid To** are filled.

## Advance from a customer

If the customer pays before you make an invoice, make the Payment Entry without any invoice rows. The amount stays as **Unallocated Amount**, an advance. Later, on the customer's next Sales Invoice, open the **Payments** tab → **Advance Payments**, untick **Allocate Advances Automatically (FIFO)** if it is ticked, and click **Get Advances Received** to set it against the invoice. Or match it later with **Payment Reconciliation** (type `Payment Reconciliation` in the search bar).

## Cancelling a wrong payment

Open the Payment Entry, click **Cancel** and confirm. The invoices it paid become unpaid again. Then record the payment again correctly (or click **Amend** on the cancelled entry to make a corrected copy).

## Who can record payments

You need the **Accounts User** or **Accounts Manager** role to make Payment Entries. Without it, **Create** → **Payment** does not appear on the invoice.
