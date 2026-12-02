---
title: Importing Opening Stock (CSV)
summary: How to load the goods you have on your start date from a CSV file, per supplier and item, with cost and selling price.
app: trader_desk
roles_any: [Accounts User, Accounts Manager]
keywords: [opening stock, purana maal, stock import, csv, upload stock, initial stock, godam maal, starting stock, selling price]
---

# Importing Opening Stock (CSV)

**Where:** Trader Desk → **Setup** tab → **Import Opening Stock**.

## Before you start

- Create the items and suppliers first. Rows with an item or supplier Kordalo cannot find are skipped.
- If you want supplier-wise stock, turn on **Track stock separately for each supplier** in Setup **before** importing.
- If you keep your records in the trading Excel workbook, **Import Excel Workbook** does items, suppliers and stock in one step. See *Importing Your Excel Workbook*.

## Preparing the CSV file

Make a sheet with these column headings in the first row (the order does not matter):

| Column | Needed? | What to put |
|---|---|---|
| **Supplier** | Optional | Supplier name or ID. Leave empty for stock not owned by a supplier. |
| **Item** | Yes | Item code or item name. |
| **Opening Qty** | Yes | Quantity in the item's unit (for example Kg). |
| **Opening Cost / Unit** | Recommended | Cost per unit. |
| **Opening Selling Price / Unit** | Optional | Selling price per unit. |

Kordalo also accepts some other heading names, such as **Qty** or **Quantity**, **Cost** or **Rate**, and **Selling Price** or **Price**. Commas in numbers are fine.

In Excel, save the sheet with **File → Save As → CSV**. If you use the trading workbook, save its **Supplier-Item Stock** sheet as CSV.

## Importing

1. Open Trader Desk → **Setup** → **Import Opening Stock**.
2. Set the **Date**: your start date.
3. Under **Opening stock CSV**, choose the file.
4. Tick **Also update item selling prices** if your file has selling prices and you want them saved on the items.
5. Click **Import**.

A green message "Opening stock imported." appears. If some rows were skipped, a message lists the "Unknown suppliers" and "Unknown items". Create them and import just those rows again.

## What happens

- Kordalo adds up rows for the same item and warehouse and posts a **Stock Reconciliation** with **Purpose** "Opening Stock" (large files are split into several, each up to 100 rows).
- With supplier tracking on, each supplier's rows go into that supplier's own warehouse. Without it, all go into the default warehouse.
- The value is posted against the **Temporary Opening** account.
- With **Also update item selling prices**, the price is saved in the selling price list (usually **Standard Selling**). Quick Sale then fills it in.

## Only for items with no stock history

Opening stock can only be posted for an item in a warehouse that has **no stock movements yet**. If any row's item already has purchases, sales or earlier opening stock in that warehouse, the whole import stops with a message like "Rows ...: the items already have stock transactions in these warehouses, use the purpose Stock Reconciliation instead of Opening Stock". Nothing is saved.

What to do:

1. Remove those items from the CSV file and import the rest.
2. Correct the stock of the removed items with a normal stock count (see *Stock Reconciliation*).

So do not import the same file twice. If you need to undo an import, cancel its Stock Reconciliation (type `Stock Reconciliation List` in the search bar, open it, click **Cancel**) before any sales of those items.
