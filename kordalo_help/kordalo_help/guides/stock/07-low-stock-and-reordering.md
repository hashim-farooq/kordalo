---
title: Low Stock and Reordering
summary: How to set a minimum level for an item, get a purchase request automatically when stock is low, and see what to order.
app: kordalo
on_request: true
roles_any: [Stock User, Stock Manager, Item Manager, Purchase User, Purchase Manager]
keywords: [low stock, reorder, re-order level, minimum stock, kam stock, khatam, out of stock, maal khatam, what to order, kya mangwana hai, safety stock, auto request, projected qty, slow moving, ageing, dead stock]
---

# Low Stock and Reordering

**Where:** On the item: Kordalo → **Stock** (in the column of icons on the left) → **Item** → open the item → **Inventory** tab → **Auto re-order**. Report: **Stock** → **Reports** → **Stock Projected Qty**.

## Setting a minimum level

1. Open the item → **Inventory** tab → **Auto re-order**.
2. Add a row: in **Request for** choose the warehouse.
3. Type the **Re-order Level** (order when stock falls to this) and the **Re-order Qty** (how much to order).
4. Leave **Material Request Type** on **Purchase**.
5. Click **Save**.

Changing items needs the **Item Manager** role.

## Automatic purchase requests

1. Type `Stock Settings` in the search bar and open the **Stock Planning** tab.
2. Turn on **Raise Material Request when stock reaches re-order level**. Turn on **Notify by email on creation of automatic Material Request** if you want an email (email must be set up).
3. Click **Save**.

Once a day Kordalo then makes a **Material Request** for each item at or below its level. Open it and click **Create** → **Purchase Order**. This needs the **Stock Manager** role.

## Seeing what to order

- **Stock Projected Qty**: stock now, plus what is ordered, minus what is promised to customers.
- `Itemwise Recommended Reorder Level` (type it in the search bar): suggests a level from how fast the item sells.
- **Stock Ageing**: how old your stock is. Use it to find slow goods before you order more.

If you count stock by hand in Trader Desk's **Stock Register**, its demand sheet lists the items that have run out (see *Stock Register*).
