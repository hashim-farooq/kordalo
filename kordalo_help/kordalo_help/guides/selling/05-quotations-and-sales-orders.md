---
title: Quotations and Sales Orders
summary: How to give a customer a price offer, turn it into an order, deliver and bill an order in parts, and hold or close an order.
app: kordalo
on_request: true
roles_any: [Sales User, Sales Manager]
keywords: [quotation, quote, estimate, rate dena, price offer, sales order, order, booking, advance order, order lena, partial delivery, pending orders, hold order, close order]
---

# Quotations and Sales Orders

**Where:** Kordalo → **Selling** (in the column of icons on the left) → **Quotation** or **Sales Order**, or type `New Quotation` or `New Sales Order` in the search bar.

## Which one do I need?

- **Quotation**: a price offer. It changes no stock and no accounts.
- **Sales Order**: the customer said yes. It records what you promised and by when. It reserves nothing in the accounts, and stock only goes out when you deliver.
- **Sales Invoice**: the bill. A shop that sells over the counter can go straight to the invoice (or Trader Desk or the till) and skip the other two.

## Making a quotation

1. Open the **Quotation** list and click **Add Quotation**.
2. Leave **Quotation To** on **Customer** and choose the **Party**. To quote someone who is not a customer yet, choose **Lead**.
3. Set **Valid Till**, the last day the price holds.
4. Add the items with quantity and rate.
5. Click **Save**, then **Submit**. Print it or send it as a PDF from the print view.

If the customer says no, open the quotation and click **Set as Lost**.

## Turning it into an order

1. Open the submitted quotation.
2. Click **Create** → **Sales Order**. Everything is copied.
3. Set the **Delivery Date**.
4. Click **Save**, then **Submit**.

An expired quotation can't be ordered from unless **Allow Sales Order creation for expired Quotation** is on in the Selling settings.

## Delivering and billing an order

Open the submitted **Sales Order** and use **Create**:

- **Create** → **Delivery Note** when the goods leave.
- **Create** → **Sales Invoice** to bill.
- **Create** → **Payment** to record an advance.

The invoice and the payment need the **Accounts User** or **Accounts Manager** role. With only **Sales User**, ask your accountant to make them.

For a part delivery or part bill, lower the quantities on the new document before submitting. The order's status shows what is left: **To Deliver and Bill**, **To Deliver**, **To Bill** or **Completed**.

## Changing, holding or closing an order

- **Update Items**: change quantities, rates or add items on a submitted order.
- **Status** → **Hold**: pause it. **Resume** starts it again.
- **Status** → **Close**: the rest will not be delivered or billed. **Re-open** undoes it.

To see all open orders, filter the **Sales Order** list by **Status**, or type `Sales Order Analysis` in the search bar.
