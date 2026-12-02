---
title: Trader Desk Setup and Settings
summary: What each Trader Desk setting does (supplier-wise stock, average cost, walk-in customer, default cash account, default warehouse) and who can change them.
app: trader_desk
roles_any: [Accounts Manager]
keywords: [setup, settings, supplier ownership, supplier wise stock, track stock per supplier, average cost, moving average, fifo, valuation method, lagat, walk-in customer, counter customer, default cash, default warehouse, godam, har supplier ka stock alag, separate stock per supplier]
---

# Trader Desk Setup and Settings

**Where:** Trader Desk → **Setup** tab.

**Who can use this:** anyone who can open Trader Desk can view this tab, but only an **Accounts Manager** or **System Manager** (the Owner and Accountant presets) can change the settings.

## Each company has its own settings

The Setup tab shows "Settings for" the company chosen at the top of Trader Desk. To set up another company, change the **Company** box first. Only an **Accounts Manager** or **System Manager** can change settings. Other users see "Only an Accounts Manager can change these settings."

After changing anything, click **Save Settings**. A green message "Settings saved." appears.

## Track stock separately for each supplier

Tick this if you keep goods on behalf of suppliers (consignment or commission trade), or simply want to know whose goods you are selling and how much profit each supplier's goods make.

When it is on:

- Each supplier gets their own warehouse, created the first time you buy from them. These warehouses sit under a group called **Supplier Stock**, and each shows the supplier in **Stock Owner (Supplier)**.
- **Quick Purchase** puts goods into that supplier's warehouse.
- **Quick Sale** shows a **From supplier stock** column so you can choose whose goods you are selling. Left empty, the oldest stock is used first.
- **Stock & Profit** shows figures per supplier.

When it is off, all goods go into one default warehouse.

Turn it on **before** you enter opening stock and purchases. Stock already in the default warehouse is not moved to supplier warehouses when you switch it on. If you turn it off later, Quick Sale only sells from the default warehouse, so stock left in supplier warehouses can no longer be sold from Trader Desk.

## Calculate average cost automatically

Moving Average means every purchase updates the item's weighted-average cost, and every sale and loss is valued at that average. When ticked, Trader Desk sets the **Default Valuation Method** in Stock Settings to **Moving Average**. The company's own **Default Stock Valuation Method** must also say Moving Average (see *How stock cost is worked out* below). Saving it needs the **Stock Manager** role. If stock transactions already exist, Kordalo refuses with "Can't change the valuation method, as there are transactions against some items which do not have its own valuation method", so set it before you start.

The tick shows whether Stock Settings already uses Moving Average. Unticking it does not switch the method back, so after saving the box is ticked again.

## How stock cost is worked out

Kordalo values stock with **FIFO** (first in, first out) by default: setup sets every company's **Default Stock Valuation Method** to FIFO, and each sale is costed at the price of the oldest stock in hand. With **Moving Average**, each sale is costed at the current average cost instead.

For each item Kordalo uses, in this order:

1. The item's own **Valuation Method** (item → **Inventory** tab). Items created by **Import Excel Workbook** are set to **Moving Average**.
2. Otherwise the company's **Default Stock Valuation Method** (Company record → **Stock and Manufacturing** tab).

The company setting is used before the Stock Settings one. So after ticking **Calculate average cost automatically**, check the company's **Default Stock Valuation Method** too; if it still says **FIFO**, ask an Accounts Manager or System Manager to change it to **Moving Average** before the first purchase.

## Walk-in customer

Choose the customer used for counter sales (for example a customer named "Walk-in" or "Cash Customer"). **Quick Sale** fills it in automatically, and if you leave the customer empty in Quick Sale, this one is used. Create the customer first (see *Customers*).

## Default cash / bank

The cash or bank account filled in for you in the **Paid from** and **Received into** boxes (payments, expenses, wages, advances) and in Quick Sale's **Received now into**. Quick Purchase's **Paid now from** always starts empty. You can still pick another account each time.

Only the company's cash and bank accounts are listed. If your bank account is missing, ask your accountant to set its **Account Type** to **Bank** (see *Chart of Accounts*).

## Default warehouse

The warehouse used for purchases and sales when supplier tracking is off (and as the last fallback when it is on). If empty, Trader Desk uses the company's **Stores** warehouse. Only warehouses of this company are listed.

## Perpetual inventory note

At the bottom, the tab tells you whether perpetual inventory is on for the company:

- **On**: "Stock movements post to the accounts". Buying and selling stock also updates the Stock In Hand and Cost of Goods Sold accounts. This is the normal setting.
- **Off**: stock movements do not post to the accounts. Your stock quantities are still kept, but the Balance Sheet will not show stock value from them. Ask your accountant; the switch is **Enable Perpetual Inventory** on the Company record.

## Opening balances and stock buttons

The **Opening balances & stock** section has three buttons:

- **Enter Opening Balances**: what you owe suppliers and what customers owe you on your start date. See *Opening Balances for Suppliers and Customers*.
- **Import Opening Stock**: load opening stock from a CSV file. See *Importing Opening Stock*.
- **Import Excel Workbook**: load suppliers, items, opening stock and supplier balances from your trading workbook. See *Importing Your Excel Workbook*.
