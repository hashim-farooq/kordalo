---
title: Paying Suppliers and Receiving from Customers in Trader Desk
summary: How to record money paid to a supplier or received from a customer in Trader Desk, and how Kordalo matches it to open bills and invoices.
app: trader_desk
roles_any: [Accounts User, Accounts Manager]
keywords: [pay supplier, receive payment, receive from customer, payment, adaigi, wasooli, raqam, naqd, cash, bank, advance, peshgi, udhaar settle, khata clear]
---

# Paying Suppliers and Receiving from Customers in Trader Desk

**Where:** Trader Desk → **Pay Supplier** or **Receive from Customer** (top of the page). Also the **Pay** / **Receive** button on each row of the **Suppliers & Customers** tab.

## Paying a supplier

1. In Trader Desk, click **Pay Supplier**. (Or open the **Suppliers & Customers** tab, click **Suppliers**, and click **Pay** on the supplier's row; the supplier is then filled in for you.)
2. Check the **Supplier**.
3. Check the **Date**.
4. Type the **Amount** you paid.
5. Choose **Paid from**: the cash or bank account the money left from. The company's default cash/bank account (from Setup) is filled in if set.
6. Optionally type a **Note** (for example a cheque number or "paid by Ali").
7. Click **Save**.

A green message "Payment recorded." appears and the supplier's balance goes down.

## Receiving money from a customer

1. Click **Receive from Customer**, or click **Receive** on the customer's row in the **Suppliers & Customers** tab (with **Customers (Debtors)** selected).
2. Check the **Customer** and **Date**.
3. Type the **Amount** received.
4. Choose **Received into**: the cash or bank account the money went into.
5. Optionally type a **Note**.
6. Click **Save**.

## How the payment is matched to bills and invoices

Kordalo saves a normal **Payment Entry** and matches it to the party's open bills or invoices automatically, **oldest first**:

- Example: a customer owes three invoices of Rs 10,000 (1 March), Rs 5,000 (5 March) and Rs 8,000 (9 March). They pay Rs 12,000. Kordalo clears the 1 March invoice fully and Rs 2,000 of the 5 March invoice. Rs 3,000 is still due on 5 March, and 9 March is untouched.
- If the payment is more than all open bills or invoices, the extra stays on the party as an **advance**. It shows as **Advance** in the **Suppliers & Customers** tab and is used against the next bill or invoice when you match it.

When you pay or receive at the same time as a Quick Purchase or Quick Sale (using **Paid now from** / **Received now into**), that payment is matched to that same bill or invoice first.

## Cash or bank account must belong to the company

**Paid from** and **Received into** only list the company's **Cash** and **Bank** accounts. If you see "... is not a cash or bank account of ...", the account belongs to another company or is not a cash/bank account. Pick another, or ask your accountant to set the account type.

## Correcting a payment

Open the supplier's or customer's **Ledger** from the **Suppliers & Customers** tab, find the Payment Entry, open it and click **Cancel**. Then record the payment again with the right amount.
