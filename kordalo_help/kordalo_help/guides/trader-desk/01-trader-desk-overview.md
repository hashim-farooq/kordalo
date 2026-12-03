---
title: Trader Desk Overview
summary: What Trader Desk is, who can open it, what each tab and button does, and how the Company, From and To boxes work.
app: trader_desk
roles_any: [Accounts User, Accounts Manager]
keywords: [trader desk, dashboard, not permitted, tile missing, access, ijazat, tabs, overview, dukaan, karobar, hisaab, daily work, from date, to date]
---

# Trader Desk Overview

**Where:** Apps screen → **Trader Desk**, or inside Kordalo click **Trader Desk** in the column of icons on the left (address ending in `/desk/trader-desk`).

## What Trader Desk is for

Trader Desk is one page for a trader's daily work: buying goods, selling goods, paying suppliers, collecting from customers, cash expenses and staff wages. Behind every button it creates the normal Kordalo records (Sales Invoice, Purchase Invoice, Payment Entry, Journal Entry, stock entries). So your stock, ledgers and all Kordalo reports always match what you enter in Trader Desk.

## Who can open Trader Desk

You need one of these roles: **Accounts User**, **Accounts Manager** or **System Manager**. Only people with one of them see the **Trader Desk** tile on the apps screen. The Owner, Accountant and Trader user presets all include Accounts User. The Cashier preset does not: cashiers use the till (Point of Sale) instead.

If the **Trader Desk** tile is missing, you don't have one of those roles (ask the owner), or Trader Desk is not installed on your site.

The **Today** and **Stock & Profit** tabs also need the **Stock User** role (Accounts Managers do not need it), because they read the stock ledger.

Only an **Accounts Manager** or **System Manager** can change the settings on the **Setup** tab and import an Excel workbook (the Owner and Accountant presets).

A few jobs need one more role on top of these:

- **Import Opening Stock** and the Excel workbook import post a Stock Reconciliation: needs **Stock Manager** (the Owner and Accountant presets have it). Without it the two import buttons are not shown.
- The Excel workbook import also creates suppliers and selling prices: needs **Purchase Master Manager** and, if you save prices, **Sales Master Manager** (both in the Owner and Accountant presets).
- Adding employees and **Save Daily Wages** on the **Staff** tab: needs **HR User** (in the Owner, Accountant and Trader presets).

If you see "Not permitted" or "You need the ... permission ...", a user with the System Manager role can add the missing role on your User record (see *Adding Users and Roles*).

## The boxes at the top: Company, From, To

- **Company**: which company you are working in. All tabs and buttons use this company. It starts as Trader Desk's main company (the first one set up), not your session default, and goes back to it when you reload the page. See *Switching Company*.
- **From** and **To**: the period for the tabs. They start as the first day of this month and today.

The pop-up windows (Quick Sale, Quick Purchase, payments, expenses) have their own **Date** box, which starts as today, not the **To** date. Change it there when you enter an older entry.

The **Today** tab and the **Staff** tab use the **To** date as "the day". The **Suppliers & Customers**, **Stock & Profit** and **Expenses & Drawings** tabs use the whole From–To period.

## The buttons at the top

- **Quick Sale**: sell goods to a customer. See *Quick Sale*.
- **Quick Purchase**: buy goods from a supplier. See *Quick Purchase*.
- **Pay Supplier**: record money you paid a supplier. See *Paying Suppliers and Receiving from Customers in Trader Desk*.
- **Receive from Customer**: record money a customer paid you.

## The tabs

- **Today**: the day's sales, cost, profit, cash and who owes whom, plus a list of the day's trades.
- **Suppliers & Customers**: each supplier's or customer's opening balance, bills or invoices, payments and closing balance, with **Pay**/**Receive** and **Ledger** buttons.
- **Stock & Profit**: stock and profit by supplier, by item, or by supplier and item.
- **Expenses & Drawings**: cash expenses (rent, electricity, transport) and money the owner takes out.
- **Staff**: daily wages and salary advances.
- **Setup**: settings for this company, opening balances, opening stock and Excel import.

Each tab has its own guide.

## Clicking a reference

Most tables show a **Reference** column with a document number (for example a Sales Invoice or Journal Entry). Click it to open the full Kordalo document, where you can print it, see its ledger entries, or cancel it.
