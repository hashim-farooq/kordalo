---
title: Stock and Profit by Supplier and Item (Stock & Profit Tab)
summary: How to read stock quantities, stock value, sales, cost and profit per supplier and per item in Trader Desk.
app: trader_desk
roles_any: [Accounts User, Accounts Manager]
keywords: [stock and profit, maal, stock, munafa, profit by item, profit by supplier, closing stock, average cost, loss, wastage, kami, margin, stock left, remaining stock, cost calculation, different rates]
---

# Stock and Profit by Supplier and Item (Stock & Profit Tab)

**Where:** Trader Desk → **Stock & Profit** tab.

**Who can use this:** users with **Accounts User** and **Stock User**, or **Accounts Manager** (the Owner, Accountant and Trader presets). Cashiers use the Point of Sale instead.

## Choosing how to group

Use the drop-down at the top of the tab:

- **Supplier × Item**: one row for each supplier and item (default).
- **By Supplier**: one row per supplier, money columns only.
- **By Item**: one row per item, all suppliers together.

The period comes from **From** and **To** at the top of Trader Desk.

Rows are grouped by supplier only when **Track stock separately for each supplier** is on (Setup tab). If it is off, the Supplier column shows **Not assigned**, because all stock sits in the company warehouse.

## What the columns mean

- **Opening Qty** / **Opening Value**: stock before the **From** date, and its cost.
- **Received Qty** / **Purchases**: goods that came in during the period (purchases, opening stock and other stock receipts), at cost. Purchase returns reduce it.
- **Sold Qty** / **Sales**: goods that left stock on sales in the period, and the sale value on submitted Sales Invoices (after discounts, before tax).
- **Cost of Sales**: what the sold goods cost you.
- **Loss Qty** / **Loss Value**: stock written off with a Material Issue, or changed by a stock count (Stock Reconciliation other than opening stock): wastage, shortage, damage. A count that finds *more* stock than expected shows here as a negative loss.
- **Closing Qty**: stock at the **To** date.
- **Avg Cost**: closing stock cost per unit.
- **Closing at Cost**: closing stock value at cost.
- **Closing at Sale Price**: closing quantity × the item's current selling price (from the default selling price list, usually **Standard Selling**).
- **Profit**: Sales minus Cost of Sales.
- **Margin %**: Profit as a percentage of Sales.

The **Total** row adds up the money columns.

## Why profit can look wrong

- **Items with no cost:** if goods came in at a zero rate, their cost of sales is zero and profit looks too high. Check the rate on purchases and opening stock.
- **Sales without supplier choice:** when supplier tracking is on and the supplier is left empty in Quick Sale, Kordalo takes the oldest stock first. Profit then goes to whichever supplier's stock was used.
- **Goods delivered without an invoice:** a Quick Sale saved with **Post the customer invoice** unticked counts in **Sold Qty** and **Cost of Sales**, but not in **Sales**, until it is invoiced.
- **A negative Loss after importing opening stock:** opening stock for an item that already had stock history is posted as a normal stock count, so it shows as a negative **Loss Qty** / **Loss Value** instead of under **Received**. The closing stock is still right.
- **Closing at Sale Price is empty or zero:** no selling price is set for the item. Set one (see *Items and Units*), or import prices with the opening stock.

## If you see an error instead of the table

This tab reads both the stock ledger and the accounts. A user needs the **Stock User** role (or Accounts Manager) as well as **Accounts User**. The Trader preset has both. If you get a "not permitted" message, ask your owner to add **Stock User**.

## Downloading the table

Click **Download CSV** to save the table for Excel.
