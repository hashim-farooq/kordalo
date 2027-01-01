---
title: Importing Lists from Excel
summary: How to add or change many customers, suppliers, items or prices at once from an Excel or CSV file, and how to fix rows that fail.
app: kordalo
on_request: true
roles_any: [System Manager]
keywords: [import, excel, csv, bulk upload, upload items, upload customers, many items, data import, template, update prices, bulk update, google sheet, migrate, purana data, old software]
---

# Importing Lists from Excel

**Where:** Kordalo → **Setup** (in the column of icons on the left) → **Data** → **Data Import**. Or open a list, for example `Item List`, and choose **⋯** → **Import**. This needs the **System Manager** role.

## Before you start

- Import in this order: items and units first, then customers and suppliers, then prices, then opening balances and stock.
- Try with 3 to 5 rows first.
- For opening stock and an old Excel workbook, Trader Desk has its own import buttons, which are easier.

## Adding many records

1. Open **Data Import** and click **Add Data Import**.
2. Choose the **Document Type**, for example **Item**, and **Insert New Records** in **Import Type**.
3. Click **Download Template**. Click **Select Mandatory**, tick any other fields you need, and export a **Blank Template**.
4. Fill the file in Excel: one row per record, and don't change the headings. Write dates as they are shown in Kordalo, and names (groups, units, warehouses) exactly as they are in Kordalo.
5. Upload it under **Upload file** and click **Next**.
6. Look at the **Preview**: each column should be matched to the right field.
7. **Fix issues** lists what is wrong, with the row numbers. Correct the file and upload it again, or skip those rows.
8. Start the import and wait for the result.

## Changing many records at once

Use it for example to change many prices.

1. Choose **Update Existing Records** in **Import Type**.
2. In **Download Template**, take the existing records, with the fields you want to change. The file then has an **ID** column: never change it.
3. Change the values, upload and import.

An empty cell can clear the value in Kordalo, so leave out the columns you don't want to change.

## When some rows fail

The result says how many rows worked. Read the reason next to each failed row, click **Download Failed Rows**, correct only those and import that file. Don't import the whole file again, or you get the good rows twice.

## Undoing an import

There is no undo button. In the list, filter on **Created On** today, tick the wrong records, and choose **Actions** → **Delete** (or **Cancel** first, if they were submitted).
