---
title: Quick Sale
summary: How to sell goods in Trader Desk, including walk-in customers, selling by amount, discounts, choosing which supplier's stock to sell, and cash or credit sales.
app: trader_desk
roles_any: [Accounts User, Accounts Manager]
keywords: [quick sale, sell, sale, bikri, farokht, walk-in, cash sale, credit sale, udhaar, sell by amount, rupees, discount, riayat, supplier stock, customer invoice]
---

# Quick Sale

**Where:** Trader Desk → **Quick Sale** button (top of the page).

## Recording a sale

1. Open **Trader Desk** and check the **Company** at the top.
2. Click **Quick Sale**. A **Quick Sale** window opens.
3. Choose the **Customer**. If a walk-in customer is set in Setup, it is already filled in. You can leave it for a counter sale.
4. Check the **Date**.
5. In **Items**, add one row per item:
   - **Item**: choose the item. Kordalo fills **Rate (per unit)** with the item's selling price, if one is set.
   - **Quantity**: how much you sold, in the item's unit.
   - **Rate (per unit)**: the price per unit.
   - **Or amount**: use this instead of Quantity to sell by rupee amount (see below).
   - **Discount**: a discount in rupees for this row (see below).
6. Leave **Post the customer invoice** ticked.
7. If the customer paid now, choose the cash or bank account in **Received now into**. For a credit (udhaar) sale, leave it empty.
8. Click **Save Sale**.

A green message "Sale saved and stock delivered" shows the document number.

## Selling by amount (for example "Rs 500 of almonds")

When a customer asks for a rupee amount instead of a weight:

1. Choose the **Item** and make sure **Rate (per unit)** is correct (for example 2,000 per Kg).
2. Leave **Quantity** empty.
3. Type the rupee amount in **Or amount** (for example 500).

Kordalo works out the quantity as amount ÷ rate (500 ÷ 2,000 = 0.25 Kg), rounded to 3 decimals. If you fill in **Quantity**, the **Or amount** box is ignored.

## Giving a discount

Type the discount in rupees in the row's **Discount** box. Kordalo turns it into a percentage of quantity × rate and lowers the rate on the invoice. The discount cannot be more than the full row amount. Each row has its own discount; there is no separate discount for the whole sale in Quick Sale.

## Choosing which supplier's stock to sell

This only applies when **Track stock separately for each supplier** is on (Setup tab). The window then has an extra column, **From supplier stock**.

- **Choose a supplier**: the goods are taken from that supplier's stock only. If that supplier has no warehouse yet, you see "Supplier ... has no stock of ...".
- **Leave it empty**: Kordalo takes from any supplier's stock, oldest stock first, and uses the default warehouse last. One row can be split over several suppliers; the invoice then shows one line per supplier.

The supplier choice is what makes the **Stock & Profit** tab show profit per supplier correctly.

## Cash sale or credit sale

- **Received now into** filled: Kordalo saves the invoice and a payment for the full invoice amount into that account.
- **Received now into** empty: the full amount is added to what the customer owes you. Collect later with **Receive from Customer**.
- Part paid? Leave it empty, save, then use **Receive from Customer** for the part received.

## Post the customer invoice: ticked or not

- **Ticked (normal):** Kordalo creates a **Sales Invoice** that also takes the stock out.
- **Not ticked:** only a **Delivery Note** is made. Stock goes out but no invoice is posted, so the customer's balance and your sales figures in the accounts do not change. It shows as "Sale (no invoice)" in the Today tab. Use this only when goods leave before you bill them.

## Things to check if it does not save

- **"Choose a customer, or set a walk-in customer in Setup."**: pick a customer, or ask an Accounts Manager to set **Walk-in customer** on the Setup tab.
- **"Not enough stock of ... to complete this sale."**: you are selling more than is in stock (or in the chosen supplier's stock). Check the **Stock & Profit** tab, or record the purchase first.
- **"Add at least one item with a quantity."**: each row needs a quantity, or an amount and a rate.
- **"Item ... does not keep stock."** or **"is disabled"**: fix the item first.

## Correcting a sale

Click the document number in the **Today** tab, then **Cancel** it and enter the sale again. If a payment was saved with it, cancel that Payment Entry first. To take goods back from a customer after the sale, make a return instead (see *Returns and Credit Notes*).
