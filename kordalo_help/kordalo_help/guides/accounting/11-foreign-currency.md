---
title: Buying and Selling in Foreign Currency
summary: How to bill or pay in dollars or another currency, set the exchange rate, and what happens when the rate changes.
app: kordalo
on_request: true
roles_any: [Accounts User, Accounts Manager]
keywords: [foreign currency, dollar, usd, aed, multi currency, exchange rate, dollar rate, import, export, exchange gain, exchange loss, currency exchange]
---

# Buying and Selling in Foreign Currency

**Where:** On the invoice: **Currency and Price List** section. Rates: Kordalo → **Accounts** (in the column of icons on the left) → **Setup** → **Currency Exchange**.

## How it works

Your books are always in the company's own currency. An invoice can be in another currency: Kordalo stores the exchange rate on it and records both amounts.

## Before the first one: allow it

At first Kordalo refuses an invoice in another currency: "Party Account ... currency (...) and document currency (...) should be same". Choose one way, with your accountant:

- **The customer or supplier keeps one account in your own currency** (simplest): type `Accounts Settings` in the search bar, open the **Invoice and Billing** tab, tick **Allow multi-currency invoices against single party account** and save. Needs the **Accounts Manager** role.
- **They have an account in their currency**: for someone you always deal with in dollars, for example. See *A customer or supplier you always deal with in that currency* below.

## An invoice in another currency

1. Start the Sales Invoice or Purchase Invoice as usual.
2. Open **Currency and Price List** and choose the **Currency**.
3. Check the **Exchange Rate**: how much one unit of it is in your currency. Type the day's real rate.
4. Enter prices in the foreign currency, **Save** and **Submit**.

## Saving a rate for the day

1. Open **Currency Exchange** and click **Add Currency Exchange**.
2. Fill **Date**, **From Currency**, **To Currency** and **Exchange Rate**.
3. Click **Save**. New documents use it. Needs the **Accounts Manager** role.

## Paying at a different rate

When the rate on the payment is not the rate on the invoice, the difference is an exchange gain or loss. In the **Payment Entry** it goes to the **Exchange Gain / Loss Account** set on the **Company** (**Accounts** tab).

## A customer or supplier you always deal with in that currency

Do this before their first invoice. Once they have entries in one currency, it can't simply be changed.

1. In the **Chart of Accounts**, add an account under your receivables (for a supplier: payables). Choose **Receivable** or **Payable** as its **Account Type** and the foreign **Currency**.
2. Open the customer or supplier and choose the **Billing Currency**.
3. On the **Accounting** tab, add a row with your **Company** and that account (on a customer under **Default Accounts**, on a supplier under **Per-Company Accounts**).
4. Click **Save**.

## Common problems

- **"Party Account ... currency (...) and document currency (...) should be same"**: invoices in another currency are not allowed yet, or this customer's account is in another one. See *Before the first one: allow it* above.
- **The exchange rate is missing:** Kordalo found no rate for that day. Type it on the invoice, or add a **Currency Exchange** record.
- **"Accounting Entry for ... can only be made in currency: ..."**: the account or party is kept in another currency. Use that currency, or ask your accountant for the right account.
