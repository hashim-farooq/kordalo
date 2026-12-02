---
title: Stock Reconciliation (Stock Count and Opening Stock)
summary: How to correct stock after a physical count, or enter opening stock by hand, with a Stock Reconciliation.
app: kordalo
roles_any: [Stock User, Stock Manager]
keywords: [stock reconciliation, stock count, stock taking, physical count, ginti, maal ginna, shortage, kami, wastage, damage, correct stock, adjust stock, opening stock]
---

# Stock Reconciliation (Stock Count and Opening Stock)

**Where:** Kordalo → **Stock** → **Tools** → **Stock Reconciliation**.

## When to use it

- **After a physical count**: your counted stock differs from Kordalo (shortage, wastage, drying, damage). The reconciliation sets the stock to what you counted.
- **Opening stock**: entering what you have on your start date. (Trader Desk users can import opening stock from a file instead; see *Importing Opening Stock*.)

## Correcting stock after a count

1. Open **Stock Reconciliation** and click **Add Stock Reconciliation**.
2. Check the **Company**.
3. Set **Purpose** to **Stock Reconciliation**.
4. **Posting Date** is today. To use the count date, tick **Edit Posting Date and Time** and change it.
5. Optionally choose **Default Warehouse** for all rows.
6. Add one row per item counted:
   - **Item Code** and **Warehouse**.
   - **Quantity**: what you counted (not the difference).
   - **Valuation Rate**: leave as filled in, unless your accountant says otherwise.
7. To load every item in a warehouse at once, click **Fetch Items from Warehouse**, then change the quantities to your count.
8. Save, check the **Difference Amount**, then **Submit**.

Each row shows **Current Qty** (what Kordalo had) and **Quantity Difference**. The value of the difference goes to the **Difference Account** (usually **Stock Adjustment**). In the Trader Desk **Stock & Profit** tab, shortages appear as **Loss Qty** and **Loss Value**.

## Entering opening stock by hand

1. Make a new Stock Reconciliation.
2. Set **Purpose** to **Opening Stock**.
3. Set the **Posting Date** to your start date (tick **Edit Posting Date and Time**).
4. Add rows with **Item Code**, **Warehouse**, **Quantity** and **Valuation Rate** (cost per unit). The cost is required for opening stock.
5. Save and **Submit**.

For opening stock, the **Difference Account** is usually **Temporary Opening**.

**Opening Stock** only works for items that have no stock movements yet in that warehouse. Otherwise Kordalo shows "the items already have stock transactions in these warehouses, use the purpose Stock Reconciliation instead of Opening Stock". In that case use **Purpose** **Stock Reconciliation** as described above.

## Mistakes

A submitted reconciliation can be cancelled (**Cancel**) and corrected with **Amend**, as long as later transactions do not depend on it. If in doubt, ask your accountant.
