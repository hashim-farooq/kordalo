---
title: Purchase Invoice (Supplier Bill)
summary: How to record a supplier's bill in Kordalo with a Purchase Invoice, receive the stock with it, mark it paid, and return goods.
app: kordalo
roles_any: [Accounts User, Accounts Manager, Purchase User, Purchase Manager]
keywords: [purchase invoice, supplier bill, vendor bill, khareed, khareedari, purchase, bill, maal aaya, update stock, debit note, purchase return, wapsi, wrong rate, galat rate, rate difference, overcharged, ziada rate]
---

# Purchase Invoice (Supplier Bill)

**Where:** Kordalo → **Buying** (in the column of icons on the left) → **Purchase Invoice**. Also **Accounts** → **Purchase Invoice**, or type `New Purchase Invoice` in the search bar.

Trader Desk users can use **Quick Purchase** instead; it creates the same Purchase Invoice and receives the stock.

Before you start you need the **Supplier** and the **Items** already created (see *Suppliers* and *Items and Units*). To make Purchase Invoices you need the **Accounts User** or **Accounts Manager** role; the Purchase User role can only view them.

## Recording a supplier bill

1. Open the **Purchase Invoice** list and click **Add Purchase Invoice**.
2. Choose the **Supplier**.
3. **Posting Date** is today. To use the date you actually bought, tick **Edit Posting Date and Time** and change it.
4. Optionally type the supplier's bill number in **Supplier Invoice No** and its date in **Supplier Invoice Date**.
5. Tick **Update Stock** (in the **Items** section) so the goods are added to stock with this bill. Choose **Set Accepted Warehouse** (usually **Stores**).
6. In **Items**, add one row per item: **Item**, **Accepted Qty**, **Rate**. **Amount** is worked out.
7. Check the **Grand Total**.
8. Click **Save** (or **Ctrl + S**), then click **Submit** and confirm with **Yes**.

The supplier's balance goes up by the bill amount, and the stock goes up if **Update Stock** is ticked.

## Bill already paid in cash

If you paid when you bought:

1. Tick **Is Paid** near the top.
2. Open the **Payments** tab. In the **Payments** section, choose **Mode of Payment** and **Cash/Bank Account** (the account the money left from), and check **Paid Amount**.
3. Save and **Submit**.

Otherwise, submit the bill and pay later (see *Paying Suppliers*).

## Why tick Update Stock

- **Ticked:** one document records both the bill and the goods coming in.
- **Not ticked:** the bill is recorded but stock does not go up. Use this only if you record goods separately with a **Purchase Receipt**.

## Returning goods to a supplier (Debit Note)

1. Open the original submitted Purchase Invoice.
2. Click **Create** → **Return / Debit Note**. A new invoice opens with **Is Return (Debit Note)** ticked and negative quantities.
3. Keep only the returned items and quantities (as negative numbers). Keep **Update Stock** ticked so the stock goes down.
4. If the original bill is not yet paid, untick **Update Outstanding for Self** so the return reduces what is due on that bill. If it is already paid, keep it ticked; the supplier then owes you that amount.
5. Save and **Submit**.

What you owe the supplier goes down by the return amount. Debit notes are listed in the **Purchase Invoice** list with the status **Return**.

## Fixing a submitted bill

Click **Cancel** and confirm, then **Amend** to make a corrected copy, save and submit it.

If you already paid against the bill, cancelling the bill does not cancel the payment: the payment is unlinked and stays as an advance to the supplier. Use it on the amended bill (**Payments** tab → **Advance Payments** → **Get Advances Paid**), or cancel that Payment Entry too if it was wrong.

Cancelling a bill that received stock also removes that stock, which fails if the stock was already sold and there is not enough left.

## Wrong rate on a bill after the goods were sold

If the supplier charged too much and the goods are already sold, cancelling the bill fails (the stock is no longer there). Reduce the bill with a Debit Note for the difference instead:

1. Open the submitted Purchase Invoice.
2. Click **Create** → **Return / Debit Note**.
3. **Untick Update Stock**, so no goods leave stock.
4. Keep only the item with the wrong rate. Leave its quantity as the original quantity in minus (for example -10), and change **Rate** to the overcharge per unit (for example 20 if you were billed 120 instead of 100).
5. If the bill is not yet paid, untick **Update Outstanding for Self** so the difference comes off that bill. If it is already paid, keep it ticked; the supplier then owes you the difference.
6. Save and **Submit**.

What you owe the supplier goes down by the difference. Because the goods were already sold, their cost in your reports does not change; ask your accountant if you want the cost corrected too. If the bill was too low (you owe more), ask your accountant to record the extra amount.
