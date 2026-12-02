---
title: Selling at the Till
summary: How to make a sale on the Point of Sale screen, from choosing the customer and items to taking payment and printing the receipt.
app: kordalo
roles_any: [Sales User, Sales Manager, Accounts User, Accounts Manager]
keywords: [pos, point of sale, till, counter sale, cash sale, checkout, receipt, rasid, barcode, scan, change, discount, new order, recent orders]
---

# Selling at the Till

**Where:** Kordalo → **Selling** → **POS** → **POS** (the Point of Sale screen). The till must be open first (see *Opening the Till*).

## Making a sale

1. **Customer**: at the top of the cart, search and choose the customer (**Search by customer name, phone, email.**). If the POS Profile has a default customer, it is already chosen. You must pick a customer before adding items.
2. **Items**: on the left, search for an item (**Search by item code, serial number or barcode**) or pick from the list. You can filter by **Item Group**. Clicking an item adds it to the cart. Scanning a barcode also adds it.
3. **Quantity**: click the item in the cart to open **Item Details**, and change **Quantity** (for example 2.5 for 2.5 Kg). You can also use the number pad.
4. Repeat for every item. Check the **Grand Total**.
5. Click **Checkout**.
6. Choose the payment method (for example **Cash**) and type the amount the customer gave. Kordalo shows the **Change Amount** to give back.
7. Click **Complete Order**.

The sale is saved and submitted, and the stock goes down.

## After the sale: receipt and next customer

After **Complete Order** you see the order summary with:

- **Print Receipt**: print the receipt.
- **Email Receipt**: email it to the customer.
- **New Order**: start the next sale.

You can also click **New Invoice** at the top at any time to start a new sale.

## Discounts

- **Discount on the whole sale:** in the cart, click **Add Discount** and type the discount percentage.
- **Discount or price change on one item:** open the item in the cart. You can only change the rate or discount if the POS Profile allows it (**Allow User to Edit Rate**, **Allow User to Edit Discount**).

## Finding an earlier sale

Click **Recent Orders** at the top. Search by invoice number or customer name. Click a sale to see it, print the receipt again, or start a return.

## Common messages

- **"You must select a customer before adding an item."**: choose the customer first.
- **"You cannot submit the order without payment."**: enter the amount paid before **Complete Order**.
- **"Price is not set for the item."**: the item has no price in the POS Profile's price list. Ask the manager to set a selling price (see *Items and Units*).
- **Not Available** on an item: there is no stock of it in the till's warehouse.

## Other menu options

The **…** menu at the top has **Open Form View** (open the current sale as a normal Sales Invoice form) and **Close the POS** (end your shift, see *Closing the Till*).
