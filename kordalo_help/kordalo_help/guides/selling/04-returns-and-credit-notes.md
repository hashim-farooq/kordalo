---
title: Returns and Credit Notes (Sales)
summary: How to take goods back from a customer or reduce what they owe, using a Return / Credit Note made from the original Sales Invoice.
app: kordalo
roles_any: [Accounts User, Accounts Manager]
keywords: [return, sales return, credit note, maal wapsi, wapas, refund, customer return, damaged goods, kharab maal]
---

# Returns and Credit Notes (Sales)

**Where:** Open the submitted **Sales Invoice** → **Create** → **Return / Credit Note**. Credit notes are listed in the **Sales Invoice** list with the status **Return**.

## When to use a return

Use a Return / Credit Note when a customer brings goods back (wrong item, damaged, extra), or when you agree to reduce what they owe for an invoice. It reduces the customer's balance and, if you tick **Update Stock**, puts the goods back in stock.

Do not cancel the original invoice for a return. Cancel only when the invoice itself was a mistake.

## Making a return

1. Open the original submitted **Sales Invoice**.
2. Click **Create** → **Return / Credit Note**. A new invoice opens with **Is Return (Credit Note)** ticked and **Return Against** set to the original invoice. The quantities are shown as negative numbers.
3. Remove the item rows that were not returned, and change quantities to what came back (keep them negative, for example −2).
4. Make sure **Update Stock** is ticked if the goods came back into your warehouse.
5. Decide **Update Outstanding for Self** (see below).
6. Save, then **Submit**.

The return itself shows the status **Return**. The customer's balance goes down by the return amount.

## Update Outstanding for Self (unpaid invoices)

A new return has **Update Outstanding for Self** ticked. That means the credit stays on the return as a separate credit, and the original invoice still shows its full unpaid amount.

- **Original invoice not yet paid:** untick **Update Outstanding for Self** before saving. The return then reduces what is due on the original invoice, and if the whole invoice is returned it shows **Credit Note Issued**.
- **Original invoice already paid:** keep it ticked, then refund the customer (below) or let the credit be used on a later invoice.

If you left it ticked by mistake, you can match the credit against the invoice later with **Payment Reconciliation** (type `Payment Reconciliation` in the search bar).

## Refunding cash to the customer

If the customer had already paid and you give money back:

1. Open the submitted credit note.
2. Click **Create** → **Payment**. A Payment Entry opens to pay the customer.
3. Choose the cash or bank account, save and **Submit**.

If you do not refund cash, the credit stays on the customer's account. To use it against another unpaid invoice, match them with **Payment Reconciliation** (type `Payment Reconciliation` in the search bar).

## Returns in Trader Desk

Trader Desk has no return button. Make the return from the Sales Invoice as above. Open the invoice from the Trader Desk **Today** tab (click its **Reference**) or from the Sales Invoice list.
