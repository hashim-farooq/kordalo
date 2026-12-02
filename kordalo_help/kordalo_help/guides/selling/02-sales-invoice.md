---
title: Sales Invoice
summary: How to make, submit and print a Sales Invoice in Kordalo, including taking stock out, discounts and cash sales.
app: kordalo
roles_any: [Accounts User, Accounts Manager, Sales User, Sales Manager]
keywords: [sales invoice, bill, invoice, bikri, farokht, sale, bill banana, print invoice, update stock, discount, cash sale, credit sale, udhaar, cancel invoice, amend, galat bill, net total, grand total, kul raqam]
---

# Sales Invoice

**Where:** Kordalo → **Selling** (in the column of icons on the left) → **Sales Invoice**. Also **Accounts** → **Sales Invoice**, or type `New Sales Invoice` in the search bar.

Trader Desk users can use **Quick Sale** instead; it creates the same Sales Invoice for you.

Before you start you need the **Customer** and the **Items** already created (see *Customers* and *Items and Units*). To make Sales Invoices you need the **Accounts User** role (on sites set up with Point of Sale, **Sales User** also works).

## Making a Sales Invoice

1. Open the **Sales Invoice** list and click **Add Sales Invoice**.
2. Choose the **Customer**.
3. **Posting Date** is today. To use another date, tick **Edit Posting Date and Time** and change it.
4. Tick **Update Stock** (in the **Items** section) so the goods are taken out of stock with this invoice. Then choose the **Source Warehouse** (usually **Stores**).
5. In **Items**, add one row per item:
   - **Item**: choose the item.
   - **Quantity**: how much.
   - **Rate**: price per unit. Kordalo fills it from the price list if a price is set.
   - **Amount** is worked out for you.
6. Check the **Grand Total** at the bottom. **Net Total** is the item amounts after discounts, before taxes; **Grand Total** is Net Total plus taxes and charges, and is what the customer pays (shown as **Rounded Total** when rounding is on).
7. Click **Save** (or press **Ctrl + S**). The invoice is now a **Draft**.
8. Click **Submit** and confirm with **Yes**. The invoice is final.

Only submitted invoices count in the customer's balance, your sales and your stock.

## Why tick Update Stock

- **Update Stock ticked:** the invoice both bills the customer and takes the goods out of stock. This is what most traders want.
- **Not ticked:** the invoice only bills the customer. Stock does not go down unless you also make a **Delivery Note**. After submitting, the **Create** menu offers **Delivery Note** for this.

## Giving a discount

- **On one item:** click the edit (pencil) icon at the right end of the item row to open the full row, and fill **Discount (%) on Price List Rate with Margin** or **Discount Amount** (per unit). These work when the item has a **Price List Rate**. You can also simply type a lower **Rate**.
- **On the whole invoice:** further down, fill **Additional Discount Percentage** or **Additional Discount Amount**. **Apply Additional Discount On** sets whether it comes off the **Grand Total** or the **Net Total**.

## Cash sale in one step

To record payment on the invoice itself, tick **Include Payment (POS)** near the top. Then open the **Payments** tab: in the **Payments** table choose the **Mode of Payment** (for example **Cash**) and type the **Amount**. If you have a POS Profile, its payment methods are filled in for you. When you submit, the invoice is marked **Paid**.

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

A submitted invoice cannot be edited. Cancelling and amending a Sales Invoice needs the **Accounts Manager** role (the Owner and Accountant presets have it; the Trader and Cashier presets do not).

With Accounts Manager: click **Cancel** and confirm, then click **Amend**. Kordalo makes a new draft copy (with "-1" after the number) that you can change, save and submit.

If a payment was received against the invoice, cancelling the invoice does not cancel the payment. The payment is unlinked and stays on the customer's account as an advance, which you can use on the amended invoice (**Payments** tab → **Advance Payments** → **Get Advances Received**). If the payment itself was wrong, cancel that Payment Entry too.

Cancelling an invoice that took stock out puts the stock back.

Without Accounts Manager:

- Ask the owner or accountant to cancel and amend it.
- Or, as an Accounts User, reverse it with **Create** → **Return / Credit Note** and make a new correct invoice (see *Returns and Credit Notes*).
- At the till, a cashier makes a return of a paid sale from **Recent Orders** → **Return** (see *Selling at the Till*).
