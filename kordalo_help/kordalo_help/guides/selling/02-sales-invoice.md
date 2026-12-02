---
title: Sales Invoice
summary: How to make, submit and print a Sales Invoice in Kordalo, including taking stock out, discounts and cash sales.
app: kordalo
roles_any: [Accounts User, Accounts Manager, Sales User, Sales Manager]
keywords: [sales invoice, bill, invoice, bikri, farokht, sale, bill banana, print invoice, update stock, discount, cash sale, credit sale, udhaar]
---

# Sales Invoice

**Where:** Kordalo → **Accounting** → **Invoicing** → **Receivables** → **Sales Invoice**. Also **Selling** → **Sales Invoice**, or type `New Sales Invoice` in the search bar.

Trader Desk users can use **Quick Sale** instead; it creates the same Sales Invoice for you.

## Making a Sales Invoice

1. Open the **Sales Invoice** list and click **Add Sales Invoice**.
2. Choose the **Customer**.
3. **Posting Date** is today. To use another date, tick **Edit Posting Date and Time** and change it.
4. Tick **Update Stock** so the goods are taken out of stock with this invoice. Then choose the **Source Warehouse** (usually **Stores**).
5. In **Items**, add one row per item:
   - **Item**: choose the item.
   - **Quantity**: how much.
   - **Rate**: price per unit. Kordalo fills it from the price list if a price is set.
   - **Amount** is worked out for you.
6. Check the **Grand Total** at the bottom.
7. Press **Ctrl + S** to save. The invoice is now a **Draft**.
8. Click **Submit** and confirm. The invoice is final.

Only submitted invoices count in the customer's balance, your sales and your stock.

## Why tick Update Stock

- **Update Stock ticked:** the invoice both bills the customer and takes the goods out of stock. This is what most traders want.
- **Not ticked:** the invoice only bills the customer. Stock does not go down unless you also make a **Delivery Note**. After submitting, the **Create** menu offers **Delivery Note** for this.

## Giving a discount

- **On one item:** in the item row, open the row details and fill **Discount Amount** (per unit) or **Discount (%) on Price List Rate with Margin**. These work when the item has a price list rate.
- **On the whole invoice:** further down, fill **Additional Discount Percentage** or **Additional Discount Amount**. **Apply Additional Discount On** sets whether it comes off the **Grand Total** or the **Net Total**.

## Cash sale in one step

To record payment on the invoice itself, tick **Include Payment (POS)** near the top. A **Payments** section appears where you choose the mode of payment (for example **Cash**) and amount. When you submit, the invoice is marked paid.

Otherwise, submit the invoice first and record the payment afterwards (see *Receiving Payments from Customers*).

## Invoice status

- **Draft**: saved, not submitted. Does not count yet.
- **Unpaid** / **Overdue**: submitted, not fully paid yet (Overdue after the **Payment Due Date**).
- **Partly Paid**: some payment received.
- **Paid**: fully paid.
- **Return** / **Credit Note Issued**: goods returned. See *Returns and Credit Notes*.
- **Cancelled**: cancelled, no longer counts.

## Printing or sharing the invoice

On a submitted invoice, click the printer icon (or press **Ctrl + P**) to open the print view. From there you can print or save as PDF.

## Fixing a submitted invoice

A submitted invoice cannot be edited. Click **Cancel**, then **Amend**. Kordalo makes a new draft copy (with "-1" after the number) that you can change and submit. If a payment is linked to the invoice, cancel the Payment Entry first.
