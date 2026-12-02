---
title: Importing Your Excel Workbook
summary: How to bring your trading Excel workbook into Kordalo in one step, creating suppliers and items and posting opening stock and supplier balances, with Kg as the default unit.
app: trader_desk
roles_any: [Accounts Manager]
keywords: [excel, workbook, xlsx, import, upload, purana record, migrate, Supplier-Item Stock, Supplier Ledger Summary, Profit Entries, Suppliers-New, kg, gram, weight]
---

# Importing Your Excel Workbook

**Where:** Trader Desk → **Setup** tab → **Import Excel Workbook**. Only an **Accounts Manager** or **System Manager** can use it.

## What the import reads

The workbook must be an Excel file (**.xlsx**). Kordalo reads these sheets (tabs), by exact name:

- **Supplier-Item Stock**: opening stock per supplier and item. Columns starting with **Supplier**, **Item**, **Opening Stock Qty**, **Opening Cost** and **Opening Selling Price**.
- **Supplier Ledger Summary**: each supplier's opening balance. Columns starting with **Supplier** and **Opening Balance**.
- **Profit Entries**: your past trades. Used only to find supplier and item names and to see which items are sold by weight. These past trades are **not** imported.
- **Suppliers-New**: a list of supplier names (third column, from row 3).

A sheet that is missing is simply skipped. Column headings may be in any of the first 10 rows.

## Step 1: Preview

Nothing is saved until you press **Import**.

1. Open Trader Desk, check the **Company**, and open the **Setup** tab.
2. Click **Import Excel Workbook**.
3. Under **Workbook (.xlsx)**, choose your file.
4. Set the **Opening date**: your start date.
5. Check **Unit for goods sold by weight**: **Kg** (default) or **Gram**. Choose the unit your sheet's quantities and rates are in.
6. Leave **Also set item selling prices** ticked to save the selling prices from the sheet.

A **What will happen** box shows:

- How many suppliers and items were found, and which new ones will be created.
- How many new items are sold by weight and will use the chosen unit.
- How many opening stock rows will be posted, and their value at cost.
- Rows that will be skipped (see below).
- The supplier opening balances and their total.
- How many Profit Entries rows were found and not imported.

## Step 2: Import

If the preview looks right, click **Import**. A message then says how many suppliers and items were created, how many opening stock rows were posted, whether opening balances were posted, and how many stock rows were skipped.

The import runs as one step. If anything fails, nothing is saved, so you can fix the sheet and try again.

## Which items get Kg (sold by weight)

A new item is treated as sold by weight if any of its quantities in **Supplier-Item Stock** or **Profit Entries** has decimals (for example 2.5), or if it has a value in the Profit Entries "sales without gram" column. These items get the unit you chose (**Kg** by default), which allows decimal quantities. Other new items get the site's default unit (usually **Nos**, whole numbers only).

Check new items after the import. If an item got the wrong unit, fix it before you buy or sell it (see *Items and Units*).

## Rows that are skipped

- **No cost**: "rows have a quantity but no cost and will be skipped". Fill in **Opening Cost / Unit** in the sheet and import again.
- **Already stocked**: rows where that supplier and item already have stock in Kordalo. This stops stock being doubled if you import twice.

If an item had stock movements before but its stock is now zero, it is not skipped, and the import stops with a message like "the items already have stock transactions in these warehouses". Nothing is saved. Remove that row from the **Supplier-Item Stock** sheet, import again, and correct that item's stock with a stock count (see *Stock Reconciliation*).

## Importing again

You can safely import the same workbook again after fixing it. Existing suppliers and items are not duplicated, and stock rows that already have stock are skipped. **But supplier opening balances are posted again every time**, so they would be doubled. Before importing a second time, either remove the opening balance amounts from the **Supplier Ledger Summary** sheet, or cancel the earlier opening balance Journal Entry first.

## After the import

1. Check the **Suppliers & Customers** tab for supplier balances.
2. Check the **Stock & Profit** tab for opening stock.
3. Enter customer opening balances with **Enter Opening Balances** (the workbook import only does suppliers).
4. From the opening date on, enter new trades with **Quick Purchase** and **Quick Sale**.
