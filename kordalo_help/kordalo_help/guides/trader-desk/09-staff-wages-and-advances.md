---
title: Daily Wages and Salary Advances
summary: How to set each worker's daily wage, pay the day's wages, give salary advances and deduct them, from the Trader Desk Staff tab.
app: trader_desk
roles_any: [Accounts User, Accounts Manager]
keywords: [wages, daily wage, mazdoori, dihari, tankhwah, salary, staff, worker, mulazim, advance, peshgi, salary advance, deduct advance, kaat]
---

# Daily Wages and Salary Advances

**Where:** Trader Desk → **Staff** tab.

**Who can use this:** users with the **Accounts User** or **Accounts Manager** role; adding employees and saving daily wages also need **HR User** (the Owner, Accountant and Trader presets have all of these). Cashiers cannot.

## Who appears on the Staff tab

The Staff tab lists every **Employee** of the selected company whose **Status** is **Active**. If it says "No active employees.", add your workers as Employees first (see below).

The day used is the **To** date at the top of Trader Desk. The tab says "Wages for ..." with that date.

## Adding a worker as an Employee

You need the **HR User** role to add employees. If you see "Not permitted", a user with the System Manager role can add **HR User** to your User record.

1. In the search bar, type `New Employee` and press Enter.
2. Fill in the required fields: **First Name**, **Gender**, **Date of Birth**, **Date of Joining** and **Company**. Leave **Status** as **Active**.
3. Optionally fill **Daily Wage** (it is just below **Date of Joining**). Trader Desk uses it to pre-fill the wage.
4. Press **Ctrl+S** or click **Save**.

When a worker leaves, set their **Status** to **Left** so they no longer appear.

## Setting daily wages

1. Open the **Staff** tab.
2. Type each worker's normal daily rate in the **Daily wage** column.
3. Click **Save Daily Wages**.

This only saves the rate on each Employee record. It does not pay anyone.

Saving daily wages also needs the **HR User** role. Without it you see "You need the 'write' permission on Employee ..."; you can still pay wages by typing them in **Wage today** each day.

## Paying the day's wages

1. Set the **To** date at the top to the day you are paying for.
2. In **Wage today**, check or change each worker's wage for that day. It starts as their daily wage. Clear it (or put 0) for anyone who did not work.
3. If a worker has an advance to repay, type how much to deduct in **Deduct from advance**. (This box is only open when **Advance outstanding** is more than zero.)
4. Click **Pay Wages**.
5. Choose **Paid from** (the cash or bank account) and click **Pay**.

A green message "Wages paid for N employee(s)." appears. Paid workers show **Paid today** and their boxes are locked for that day.

The cash paid is the wage minus the advance deducted. For example: wage Rs 1,500, deduct Rs 500 from advance → Rs 1,000 cash paid, and the advance outstanding goes down by Rs 500.

Rules:

- Each worker can be paid only once per day. Paying again gives "... has already been paid for ...".
- You cannot deduct more than the advance outstanding, or more than the day's wage. Kordalo lowers the deduction to the smaller of the two.
- If no one has a wage above zero you see "Enter a wage for at least one employee."

## Giving a salary advance (peshgi)

1. On the worker's row, click **Give Advance**.
2. Check the **Date** (it starts as the **To** date at the top), type the **Amount**, choose **Paid from**, and add a **Note** if you like.
3. Click **Save**.

A green message "Advance recorded." appears. The worker's **Advance outstanding** goes up. Deduct it later from wages with **Deduct from advance**.

## Recent wage payments

Under the table, **Recent wage payments** lists the last 30 wage payments: **Date**, **Employee**, **Wage**, **Advance Deducted**, **Cash Paid** and **Reference** (the Journal Entry).

## What happens in the accounts

- Wages are posted to the **Salary** expense account and reduce the cash or bank account. One Journal Entry covers all workers paid together that day.
- Advances are posted to the **Employee Advances** account (an asset: money the worker owes you). Deductions reduce it.

Kordalo creates the **Salary** or **Employee Advances** account if the company does not have one.

## Correcting a wage payment or advance

1. Click the **Reference** to open the Journal Entry and click **Cancel**. This corrects the accounts.
2. Trader Desk removes its own record of that wage payment or advance at the same moment, so the worker no longer shows **Paid today** and a cancelled advance no longer counts in **Advance outstanding**.
3. Then enter the payment or advance again correctly.

One Journal Entry can hold the wages of several workers paid together. Cancelling it reverses all of them, so pay each of them again.
