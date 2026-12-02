---
title: Paying Suppliers
summary: How to record a payment to a supplier with a Payment Entry, against one bill, several bills or as an advance.
app: kordalo
roles_any: [Accounts User, Accounts Manager]
keywords: [pay supplier, supplier payment, adaigi, payment entry, cash paid, bank transfer, cheque, advance to supplier, peshgi, settle bill, udhaar chukana]
---

# Paying Suppliers

**Where:** Kordalo → **Accounts** (in the column of icons on the left) → **Payment Entry**, or type `New Payment Entry` in the search bar. Also from a submitted Purchase Invoice → **Create** → **Payment**.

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
6. Click **Get Outstanding Invoices**. In the **Filters** window, the **From Date** starts 30 days back, so older bills are left out: clear **From Date** or set it earlier. Keep **Allocate Payment Amount** ticked and click **Get Outstanding Invoices**.
7. Check the **Allocated** amounts in **Payment References**, and remove rows you do not want to pay.

The **Get Outstanding Invoices** button only appears after **Party**, **Account Paid From** and **Account Paid To** are filled.
8. Save and **Submit**.

## Advance to a supplier

To pay before you get the bill, make the Payment Entry without any bill rows. The amount stays as **Unallocated Amount**. When the bill comes, open the Purchase Invoice's **Payments** tab → **Advance Payments**, untick **Set Advances and Allocate (FIFO)** if it is ticked, and click **Get Advances Paid** to set the advance against it. Or match it later with **Payment Reconciliation** (type `Payment Reconciliation` in the search bar).

## Cancelling a wrong payment

Open the Payment Entry, click **Cancel** and confirm. The bills it paid become unpaid again. Record the payment again correctly (or click **Amend** on the cancelled entry to make a corrected copy).

## Who can record payments

You need the **Accounts User** or **Accounts Manager** role to make Payment Entries. Without it, **Create** → **Payment** does not appear on the bill.
