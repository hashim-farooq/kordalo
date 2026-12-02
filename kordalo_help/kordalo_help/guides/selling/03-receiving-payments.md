---
title: Receiving Payments from Customers
summary: How to record money received from a customer with a Payment Entry, from an invoice or on its own, and match it to unpaid invoices.
app: kordalo
roles_any: [Accounts User, Accounts Manager]
keywords: [payment entry, receive payment, wasooli, collection, customer paid, raqam mili, cash received, bank transfer, cheque, advance from customer, outstanding]
---

# Receiving Payments from Customers

**Where:** Kordalo → **Accounting** → **Invoicing** → **Payments** → **Payment Entry**. Also from a submitted Sales Invoice → **Create** → **Payment**.

Trader Desk users can use **Receive from Customer** instead; it creates the same Payment Entry and matches it to the oldest invoices for you.

## From the invoice (easiest)

1. Open the submitted, unpaid **Sales Invoice**.
2. Click **Create** → **Payment**. A new **Payment Entry** opens with the customer, amount and invoice already filled in.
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
6. Click **Get Outstanding Invoices**, choose the date range and filters, and click to fetch. The unpaid invoices appear in **Payment References**.
7. Kordalo allocates the amount to the invoices. Check the **Allocated** column, and remove rows you do not want to pay.
8. Save and **Submit**.

## Advance from a customer

If the customer pays before you make an invoice, make the Payment Entry without any invoice rows. The amount stays as **Unallocated Amount**, an advance. Later, on the customer's next Sales Invoice, you can use the **Advance Payments** section (**Get Advances Received**) to set it against the invoice.

## Cancelling a wrong payment

Open the Payment Entry and click **Cancel**. The invoices it paid become unpaid again. Then record the payment again correctly.
