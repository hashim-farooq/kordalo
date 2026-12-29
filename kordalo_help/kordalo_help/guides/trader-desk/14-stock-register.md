---
title: Stock Register (Daily Stock Count)
summary: How to keep the daily stock count in Kordalo like the Excel sheet, with opening, issued, received and closing, the demand list, daily purchase, warehouse slip, roasting and packing, and importing the Stock Count workbook.
app: trader_desk
roles_any: [Accounts User, Accounts Manager]
keywords: [stock count, stock register, godown, warehouse, issued, received, opening stock, closing stock, demand sheet, daily purchase, moongphali, roasting, packing, kaju, chura, sungri, recount, urdu, maal, ginti, stock ki ginti, saman]
---

# Stock Register (Daily Stock Count)

**Where:** **Trader Desk** → **Stock Register**

## What the Stock Register is for

It replaces the daily Stock Count Excel sheet. For each item and day it keeps the **Opening** stock, what was **Issued**, what was **Received** and the **Closing** stock. The closing stock becomes the next day's opening by itself.

It counts quantities only. It does not create invoices and does not change the stock, profit or accounts shown in Trader Desk and other Kordalo screens. Sales and purchases still go through Quick Sale and Quick Purchase.

You need the **Accounts User**, **Accounts Manager** or **System Manager** role.

## Enter the day's issued and received

1. Open the **Stock Count** tab and choose the **Date**.
2. Type in the **Issued** or **Received** box of the item. You can type a sum, such as 1+1+1.
3. Leave the box, or press Enter to go to the next item. It saves by itself and the closing stock changes.

To fix an old day, choose its date and change the number. All later days change with it. You cannot enter a future day.

## Closing stock is wrong or below zero

A closing stock below zero is shown in red: more was issued than the register had. Count the goods, then click **Recount** on the item and type what is really there. The register continues from that number and shows the difference under the closing stock.

## See the whole month and download it

Open the **Month Sheet** tab and choose **From** and **Date** (at most 62 days). It shows every day side by side, like the Excel sheet. **Download CSV** saves it as a file. Days before an item was first counted are empty.

## What has run out (Demand Sheet)

The **Demand Sheet** tab lists every item with no stock left at the end of the chosen date, with its Urdu name and supplier. **Print** gives a list with empty columns for goods received, per and cost.

## Daily Purchase

The **Daily Purchase** tab lists everything entered as **Received** in the period. The supplier and the weight per pack are filled in from the item; change them for that day if they were different, and type the cost. For goods counted in pieces, the gross quantity is the number of pieces. These costs are only a note: they are not posted to the accounts.

## Warehouse Slip

The **Warehouse Slip** tab shows what came in and what went out on the day, in Urdu. **Print** prints it. **Print Blank Slip** prints an empty slip to fill in by hand.

## Roasting, frying, shelling and packing

1. Open the **Production** tab. The first time, click **Set Up Production Sheets**.
2. Click **Add Entry**, choose the process, and enter the weight that went in.
3. Enter the weight that came out, or leave it empty and click **Edit** later, when it is weighed.

Kordalo works out the loss (sungri, chura, chilka) and its percentage. A batch without a finished weight is not counted as a loss. For cartons opened into 1 kg packs, leave the packs empty and Kordalo works them out from the carton weight.

The **Packing Dept.** tab adds up the packs made each day. Production does not change the stock count: also enter the bags as **Issued** on the **Stock Count** tab.

## Add items and suppliers

Open the **Items & Suppliers** tab and click **Add Item**, or **Edit** on an item. You can set the Urdu name, the weight per pack, up to three suppliers, and the opening stock with its date. Choose **Pieces** as the weight unit for goods that are counted, not weighed. To stop using an item, tick **Disabled**.

## Import the Stock Count workbook

Only an **Accounts Manager** or **System Manager** can do this.

1. Open the **Items & Suppliers** tab and click **Import Stock Count Workbook**.
2. Choose the Excel file (.xlsx). Kordalo shows what it found and what needs checking.
3. Click **Import**.

It reads the items, every day's issued and received, Urdu names, suppliers, and the roasting and packing sheets. You can import a newer copy of the same workbook later: only new items and days are added, and nothing already in Kordalo is changed.
