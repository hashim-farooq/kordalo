---
title: Moving, Issuing and Writing Off Stock (Stock Entry)
summary: How to move goods between warehouses, take out goods you used, lost or threw away, and add goods you got without a purchase.
app: kordalo
on_request: true
roles_any: [Stock User, Stock Manager]
keywords: [stock entry, transfer, move stock, godam se dukaan, warehouse transfer, material transfer, material issue, material receipt, damaged, kharab, zaya, wastage, loss, expired goods, samples, own use, write off]
---

# Moving, Issuing and Writing Off Stock (Stock Entry)

**Where:** Kordalo → **Stock** (in the column of icons on the left) → **Stock Entry**, or type `New Stock Entry` in the search bar.

## Choosing the type

Every stock entry has a **Stock Entry Type**:

- **Material Transfer**: move goods from one warehouse to another. Nothing is gained or lost.
- **Material Issue**: goods leave without a sale: damaged, expired, samples, own use. Their cost becomes an expense.
- **Material Receipt**: goods come in without a purchase, for example found stock or a gift.

To correct the quantity after a count, use **Stock Reconciliation** instead. Don't use a stock entry for sales or purchases.

## Moving goods to another warehouse

1. Open the **Stock Entry** list and click **Add Stock Entry**.
2. Choose **Material Transfer**.
3. Set **Default Source Warehouse** (from) and **Default Target Warehouse** (to).
4. Add the items and quantities.
5. Click **Save**, then **Submit**.

If goods are on the road for a while, tick **Add to Transit** and choose the transit warehouse as the target. When they arrive, open the entry and click **End Transit**.

## Writing off damaged or used goods

1. Start a new stock entry and choose **Material Issue**.
2. Set **Default Source Warehouse**.
3. Add the items and quantities. Say why in **Remarks** (**Other Info** tab).
4. **Save** and **Submit**.

The cost goes to the company's stock adjustment account, so it lowers your profit. To use another expense account, open the item row and change **Difference Account**; ask your accountant which one.

## Fixing a mistake

Open the submitted entry and click **Cancel**. Stock goes back as it was. Then click **Amend** to make a corrected copy.

## Common problems

- **"Insufficient Stock"**: the source warehouse doesn't have that much on that date. Check the warehouse, the unit and the date.
- **"Source warehouse is mandatory"** or **"Target warehouse is mandatory"**: fill the warehouse at the top or on the row.
