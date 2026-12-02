---
title: Purchase Invoice (Supplier Bill)
summary: How to record a supplier's bill in Kordalo with a Purchase Invoice, receive the stock with it, mark it paid, and return goods.
app: kordalo
roles_any: [Accounts User, Accounts Manager, Purchase User, Purchase Manager]
keywords: [purchase invoice, supplier bill, vendor bill, khareed, khareedari, purchase, bill, maal aaya, update stock, debit note, purchase return, wapsi]
---

# Purchase Invoice (Supplier Bill)

**Where:** Kordalo → **Buying** → **Purchase Invoice**. Also **Accounting** → **Invoicing** → **Payables** → **Purchase Invoice**, or type `New Purchase Invoice` in the search bar.

Trader Desk users can use **Quick Purchase** instead; it creates the same Purchase Invoice and receives the stock.

## Recording a supplier bill

1. Open the **Purchase Invoice** list and click **Add Purchase Invoice**.
2. Choose the **Supplier**.
3. **Posting Date** is today. To use the date you actually bought, tick **Edit Posting Date and Time** and change it.
4. Optionally type the supplier's bill number in **Supplier Invoice No** and its date in **Supplier Invoice Date**.
5. Tick **Update Stock** so the goods are added to stock with this bill. Choose **Set Accepted Warehouse** (usually **Stores**).
6. In **Items**, add one row per item: **Item**, **Accepted Qty**, **Rate**. **Amount** is worked out.
7. Check the **Grand Total**.
8. Save (**Ctrl + S**), then click **Submit**.

The supplier's balance goes up by the bill amount, and the stock goes up if **Update Stock** is ticked.

## Bill already paid in cash

If you paid when you bought:

1. Tick **Is Paid** near the top.
2. In the **Payments** section, choose **Mode of Payment** and **Cash/Bank Account**, and check **Paid Amount**.
3. Save and **Submit**.

Otherwise, submit the bill and pay later (see *Paying Suppliers*).

## Why tick Update Stock

- **Ticked:** one document records both the bill and the goods coming in.
- **Not ticked:** the bill is recorded but stock does not go up. Use this only if you record goods separately with a **Purchase Receipt**.

## Returning goods to a supplier (Debit Note)

1. Open the original submitted Purchase Invoice.
2. Click **Create** → **Return / Debit Note**. A new invoice opens with **Is Return (Debit Note)** ticked and negative quantities.
3. Keep only the returned items and quantities (as negative numbers). Keep **Update Stock** ticked so the stock goes down.
4. Save and **Submit**.

What you owe the supplier goes down by the return amount. Debit notes are listed under **Invoicing** → **Payables** → **Debit Note**.

## Fixing a submitted bill

Click **Cancel**, then **Amend** to make a corrected copy, and submit it. If you already paid against the bill, cancel that Payment Entry first. Cancelling a bill that received stock also removes that stock, which fails if the stock was already sold and there is not enough left.
