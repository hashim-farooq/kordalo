---
title: Credit Limits, Payment Terms and Chasing Late Payments
summary: How to limit how much a customer may owe, set when bills are due, and see and chase overdue customers.
app: kordalo
on_request: true
roles_any: [Accounts User, Accounts Manager, Sales User, Sales Master Manager]
keywords: [credit limit, udhaar limit, udhaar band, credit band, payment terms, due date, 30 days, overdue, late payment, recovery, wasooli, reminder, dunning, ageing, installments, qist, block customer, freeze customer]
---

# Credit Limits, Payment Terms and Chasing Late Payments

**Where:** On the customer: Kordalo → **Selling** (in the column of icons on the left) → **Customer** → open the customer → **Accounting** tab. Terms: **Accounts** → **Setup** → **Payment Terms Template**.

## Limiting how much a customer may owe

1. Open the customer → **Accounting** tab.
2. In **Credit & Overdue Limits**, add a row: choose the **Company** and type the **Credit Limit**.
3. Click **Save**.

Changing a customer needs the **Sales User** or **Sales Master Manager** role; an accounts role alone only lets you look.

A sale that takes them over the limit is stopped with "Credit limit has been crossed for customer ...". To allow it, take a payment first or raise the limit. People with the role in **Role allowed to bypass credit limit** (Accounts Settings → **Credit Limits** tab) can go over it.

To stop all dealings with a customer, tick **Disabled** on the customer's **Settings** tab.

## Setting when bills are due

1. Open **Payment Terms Template** and click **Add Payment Terms Template**.
2. Type a **Template Name**, for example "30 days".
3. Add a row for each part: its share in percent and its credit days. Two rows of 50% make two instalments.
4. Click **Save**.
5. Choose it in **Payment Terms Template** on the customer, so new invoices use it.

Making the template needs the **Accounts User** or **Accounts Manager** role; choosing it on the customer needs **Sales User** or **Sales Master Manager**.

On one invoice you can simply change the **Payment Due Date**.

## Who is late?

Open **Accounts** → **Reports** → **Accounts Receivable**. It shows each unpaid invoice and how many days old it is. Unpaid invoices past their due date have the status **Overdue** in the Sales Invoice list.

You can also ask the Help assistant "who owes me the most?" if your role can see balances.

## Reminding a customer

- Print or send the customer's statement from the **General Ledger** (see *General Ledger (Account and Party Statements)*).
- For a formal reminder with a late fee, open an overdue invoice and click **Create** → **Dunning**.

Agree the due date when you sell, write it on the bill, and remind a few days before it: that works better than chasing later.
