---
title: Paying Suppliers
summary: How to record a payment to a supplier with a Payment Entry, against one bill, several bills or as an advance.
app: kordalo
roles_any: [Accounts User, Accounts Manager]
keywords: [pay supplier, supplier payment, adaigi, payment entry, cash paid, bank transfer, cheque, advance to supplier, peshgi, settle bill, udhaar chukana]
---

# Paying Suppliers

**Where:** Kordalo → **Accounting** → **Invoicing** → **Payments** → **Payment Entry**. Also from a submitted Purchase Invoice → **Create** → **Payment**.

Trader Desk users can use **Pay Supplier** instead. It creates the same Payment Entry and settles the oldest bills first.

## Paying one bill

1. Open the submitted, unpaid **Purchase Invoice**.
2. Click **Create** → **Payment**. A **Payment Entry** opens with **Payment Type** **Pay**, the supplier, the amount and the bill filled in.
3. Choose the **Mode of Payment** (for example **Cash**). Check **Account Paid From**: the cash or bank account the money left from.
4. If you paid only part, change **Paid Amount** and the **Allocated** amount in **Payment References**.
5. For a bank payment, fill **Cheque/Reference No** and **Cheque/Reference Date** (required for bank accounts).
6. Save, then **Submit**.

The bill becomes **Paid** or **Partly Paid**.

## One payment for several bills

1. Open the **Payment Entry** list and click **Add Payment Entry**.
2. Set **Payment Type** to **Pay**.
3. Set **Party Type** to **Supplier** and choose the **Party**.
4. Check **Account Paid From**.
5. Type the **Paid Amount**.
6. Click **Get Outstanding Invoices** and fetch the supplier's unpaid bills.
7. Check the **Allocated** amounts in **Payment References**.
8. Save and **Submit**.

## Advance to a supplier

To pay before you get the bill, make the Payment Entry without any bill rows. The amount stays as **Unallocated Amount**. When the bill comes, use the **Advance Payments** section on the Purchase Invoice (**Get Advances Paid**) to set the advance against it, or match it later with **Payment Reconciliation** (in **Invoicing** → **Payments**).

## Cancelling a wrong payment

Open the Payment Entry and click **Cancel**. The bills it paid become unpaid again. Record the payment again correctly.
