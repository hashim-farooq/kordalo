---
title: Importing Opening Stock (CSV)
summary: How to load the goods you have on your start date from a CSV file, per supplier and item, with cost and selling price.
app: trader_desk
roles_any: [Accounts User, Accounts Manager]
keywords: [opening stock, purana maal, stock import, csv, upload stock, initial stock, godam maal, starting stock, selling price, valuation rate required, at row, stock manager, not permitted]
---

# Importing Opening Stock (CSV)

**Where:** Trader Desk → **Setup** tab → **Import Opening Stock**.

**Who can use this:** users with the **Stock Manager** role (the Owner and Accountant presets). Without it the **Import Opening Stock** button is not shown.

## Before you start

- You need the **Stock Manager** role (the Owner and Accountant presets have it). Without it the **Import Opening Stock** button is hidden, and the import stops with "Posting opening stock needs the Stock Manager role. Ask the owner to add it to your user."
- **Also update item selling prices** needs the **Sales Master Manager** role (also in the Owner and Accountant presets). Without it, untick that box: otherwise the import can fail on a new price, and then nothing is saved.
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
| **Opening Cost / Unit** | Yes, in practice | Cost per unit. A row with a quantity but no cost stops the whole import (see below). |
| **Opening Selling Price / Unit** | Optional | Selling price per unit. |

Kordalo also accepts some other heading names, such as **Qty** or **Quantity**, **Cost** or **Rate**, and **Selling Price** or **Price**. Commas in numbers are fine. Rows with a zero or empty quantity are skipped. If the **Item** or **Opening Qty** heading is missing you see "Missing column: ...".

If the **Supplier** is empty, or **Track stock separately for each supplier** is off, the row goes into the default warehouse.

In Excel, save the sheet with **File → Save As → CSV**. If you use the trading workbook, save its **Supplier-Item Stock** sheet as CSV.

## Importing

1. Open Trader Desk → **Setup** → **Import Opening Stock**.
2. Set the **Date**: your start date (the same date you used for opening balances). It must be inside your fiscal year.
3. Under **Opening stock CSV**, choose the file.
4. Tick **Also update item selling prices** if your file has selling prices and you want them saved on the items. Leave it unticked if you do not have the **Sales Master Manager** role.
5. Click **Import**.

A green message "Opening stock imported." appears. If some rows were skipped, a message lists the "Unknown suppliers" and "Unknown items". Create them and import a file with just those rows (importing the whole file again would add the other rows twice).

If nothing is imported:

- **"No rows could be imported."**: no row had a known item and a quantity above zero.
- **"Valuation Rate required for Item ... at row ..."**: that item has no cost. Find the item named in the message in your file and fill in **Opening Cost / Unit** on its rows, then import again. Nothing was saved, so you can simply retry. The "row" number is not the Excel line: it counts the lines of the Stock Reconciliation Kordalo builds (one line per item and warehouse, after adding up duplicate rows and skipping unknown ones), so search for the item name instead.

## What happens

- Kordalo adds up rows for the same item and warehouse and posts a **Stock Reconciliation** with **Purpose** "Opening Stock" (large files are split into several, each up to 100 rows).
- With supplier tracking on, each supplier's rows go into that supplier's own warehouse. Without it, all go into the default warehouse.
- The value is posted against the **Temporary Opening** account.
- With **Also update item selling prices**, the price is saved in the selling price list (usually **Standard Selling**). Quick Sale then fills it in.

## Items that already have stock history

If an item already has purchases, sales or earlier opening stock in that warehouse, its row is still imported: Kordalo records it as a normal stock count (purpose **Stock Reconciliation**) instead of **Opening Stock**. The quantity in the file is **added** to the stock that is already there, and the item's cost becomes the average of the old stock and the file's cost. In the **Stock & Profit** tab these rows show as a negative **Loss** rather than **Received**.

For such items, use today's date (or a date after their last purchase or sale), not an earlier start date. An earlier date can count the later purchases and sales twice.

Because quantities are added, do not import the same file twice. If you need to undo an import, cancel its Stock Reconciliation (type `Stock Reconciliation List` in the search bar, open it, click **Cancel**) before any sales of those items.
