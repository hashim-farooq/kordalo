---
title: Selling at the Till
summary: How to make a sale on the Point of Sale screen, from choosing the customer and items to taking payment and printing the receipt.
app: kordalo
roles_any: [Sales User, Sales Manager, Accounts User, Accounts Manager]
keywords: [pos, point of sale, till, counter sale, cash sale, checkout, receipt, rasid, barcode, scan, change, discount, new order, recent orders, split payment, part cash, cash and card, do tarah payment, return, wapsi, refund, paise wapas, loose, weight, kg, customer name, select customer, customer naam, partial payment, part payment, udhaar, credit sale, sell by amount, rupay ka maal]
---

# Selling at the Till

**Where:** Kordalo → **Selling** (in the column of icons on the left) → **POS** → **POS** (the Point of Sale screen), or type `Point of Sale` in the search bar. The till must be open first (see *Opening the Till*).

## Making a sale

1. **Customer**: at the top of the cart, search and choose the customer (**Search by customer name, phone, email.**). If the POS Profile has a default customer, it is already chosen. You must pick a customer before adding items.
2. **Items**: on the left, search for an item (**Search by item code, serial number or barcode**) or pick from the list. You can filter by **Item Group**. Clicking an item adds it to the cart. Scanning a barcode also adds it.
3. **Quantity**: click the item in the cart to open **Item Details**, and change **Quantity** (for example 2.5 for 2.5 Kg). You can also use the number pad.
4. Repeat for every item. Check the **Grand Total**.
5. Click **Checkout**.
6. The full bill is usually already filled into the default payment method (for example **Cash**), which is selected. Type the amount the customer gave. If the customer gave more than the bill, Kordalo shows the **Change Amount** to give back; if less, it shows the **Remaining Amount**.
7. Click **Complete Order**.

The sale is saved and submitted, and the stock goes down.

## Splitting a payment (part cash, part card or bank)

1. After **Checkout**, the default method (for example **Cash**) is already selected and shows the full bill. Change its amount to what was paid that way, for example 600 of a 1,000 bill. (If it is not selected, click it once; clicking a selected method again unselects it.)
2. Click the second method. Kordalo fills in the **Remaining Amount** (400) for you, as long as that method's amount is empty. Change it if needed.
3. Check that **Paid Amount** matches the **Grand Total**, then click **Complete Order**.

Only the payment methods in your POS Profile's **Payment Methods** table are shown. The ready-made profile has only **Cash**; ask the manager to add another method (see *POS Profile*).

## Customer pays only part now (rest on credit)

This works only if the till's POS Profile has **Allow Partial Payment** ticked (an Accounts Manager sets it). Then:

1. At **Checkout**, type only the amount the customer paid now.
2. Click **Complete Order**. The sale is saved as **Partly Paid** and the rest shows in the customer's balance.

Without that setting you get "Partial Payment in POS Transactions are not allowed." Collecting the rest later is done by the owner or accountant (Trader Desk → **Receive from Customer**), not at the till.

## Selling by amount ("Rs 500 ka maal")

The till sells by quantity. Divide the amount by the price per Kg and type that quantity, e.g. Rs 500 at Rs 2,000 per Kg → **0.25**. (Quick Sale in Trader Desk has an **Or amount** box that does this for you, but it needs the Accounts User role.)

## After the sale: receipt and next customer

After **Complete Order** you see the order summary with:

- **Print Receipt**: print the receipt.
- **Email Receipt**: email it to the customer.
- **New Order**: start the next sale.

You can also click **New Invoice** at the top at any time to start a new sale.

## Discounts

- **Discount on the whole sale:** in the cart, click **Add Discount** and type the discount percentage. The **Add Discount** button only appears if the POS Profile has **Allow User to Edit Discount** ticked.
- **Discount or price change on one item:** click the item in the cart and change **Rate** or **Discount (%)**. This only works if the POS Profile allows it (**Allow User to Edit Rate**, **Allow User to Edit Discount**). Otherwise you see "Editing … is not allowed as per POS Profile settings".

## Finding an earlier sale

1. Click **Recent Orders** at the top.
2. The status filter next to the search box starts on **Draft**. Change it to **Paid** to see completed sales.
3. Search by invoice number or customer name.
4. Click a sale to see it. Then click **Print Receipt** to print it again, or **Return** to take goods back.

Click **Hide Recent Orders** to go back to selling.

## Returning a sale (refund at the till)

A cashier cannot cancel a sale, but can make a return of it.

1. Click **Recent Orders**, change the status filter from **Draft** to **Paid**, and click the sale.
2. Click **Return**. The **Return** button only shows for fully paid sales (not for Unpaid, Partly Paid or Overdue ones, or for a return).
3. The cart opens with a return for that sale: the same items with minus quantities. To return only some goods, click an item you are not taking back and press **Remove** on the number pad, or change its **Quantity** (keep it a minus number).
4. Click **Checkout**. The payment screen shows the refund as a minus amount in the payment method used for the sale. If you changed the items, make the amount match the new **Grand Total**.
5. Give the customer the money back and click **Complete Order**.

The returned goods go back into stock, and the return shows with status **Return** in **Recent Orders**. If all items of a sale were already returned, you see "All the items have been already returned."

## Common messages

- **"You must select a customer before adding an item."**: choose the customer first.
- **"You cannot submit the order without payment."**: enter the amount paid before **Complete Order**.
- **"Price is not set for the item."**: the item has no price in the POS Profile's price list. Ask the manager to set a selling price (see *Items and Units*).
- **"Item Code: … is not available under warehouse …"** (**Not Available**): there is no stock of it in the till's warehouse. Receive the stock first.
- **"Stock quantity not enough for Item Code: …"**: you asked for more than is in stock. Lower the quantity.
- **"You cannot submit empty order."**: add at least one item.

## Other menu options

The **…** menu at the top has **Open Form View** (open the current sale as a normal Sales Invoice form) and **Close the POS** (end your shift, see *Closing the Till*).
