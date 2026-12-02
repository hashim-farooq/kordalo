---
title: Quick Sale
summary: How to sell goods in Trader Desk, including walk-in customers, selling by amount, discounts, choosing which supplier's stock to sell, and cash or credit sales.
app: trader_desk
roles_any: [Accounts User, Accounts Manager]
keywords: [quick sale, sell, sale, bikri, farokht, walk-in, cash sale, credit sale, udhaar, sell by amount, rupees, discount, riayat, supplier stock, customer invoice, cancel sale, galat sale, ghalat entry, correct sale, wapsi, credit note, rate missing]
---

# Quick Sale

**Where:** Trader Desk → **Quick Sale** button (top of the page).

**Who can use this:** users with the **Accounts User** or **Accounts Manager** role (the Owner, Accountant and Trader presets). Cashiers sell at the till (Point of Sale) instead.

## Recording a sale

Before you start: the items must already exist with **Maintain Stock** ticked, and there must be stock to sell (record the purchase or opening stock first). For a named customer, create the customer first (see *Customers*).

1. Open **Trader Desk** and check the **Company** at the top.
2. Click **Quick Sale**. A **Quick Sale** window opens.
3. Choose the **Customer**. If a walk-in customer is set in Setup, it is already filled in; keep it for a counter sale.
4. Check the **Date**.
5. In **Items**, add one row per item (click **Add row** for each new row):
   - **Item**: choose the item. Kordalo fills **Rate (per unit)** with the item's selling price, if one is set.
   - **From supplier stock**: only shown when supplier tracking is on (see below).
   - **Quantity**: how much you sold, in the item's unit.
   - **Rate (per unit)**: the price per unit. If no selling price is set for the item, this stays empty: type it. Kordalo refuses to save a row with no rate.
   - **Or amount**: use this instead of Quantity to sell by rupee amount (see below).
   - **Discount**: a discount in rupees for this row (see below).
6. Leave **Post the customer invoice** ticked.
7. **Received now into** already shows your default cash/bank account, if one is set in Setup. Keep it if the customer paid now, or pick another account. For a credit (udhaar) sale, **clear this box** so it is empty.
8. Click **Save Sale**.

A green message "Sale saved and stock delivered" shows the document number.

## Selling by amount (for example "Rs 500 of almonds")

When a customer asks for a rupee amount instead of a weight:

1. Choose the **Item** and make sure **Rate (per unit)** is correct (for example 2,000 per Kg).
2. Leave **Quantity** empty.
3. Type the rupee amount in **Or amount** (for example 500).

Kordalo works out the quantity as amount ÷ rate (500 ÷ 2,000 = 0.25 Kg), rounded to 3 decimals. If you fill in **Quantity**, the **Or amount** box is ignored. A row with an amount but no rate is skipped.

Selling by amount gives part quantities, so the item's unit must allow decimals (for example **Kg**). If the unit is **Nos**, Kordalo refuses a quantity like 0.25; see *Items and Units*.

## Giving a discount

Type the discount in rupees in the row's **Discount** box. Kordalo turns it into a percentage of quantity × rate and lowers the rate on the invoice. A discount bigger than the row amount is treated as the full row amount (the row becomes free). Each row has its own discount; there is no separate discount for the whole sale in Quick Sale.

## Choosing which supplier's stock to sell

This only applies when **Track stock separately for each supplier** is on (Setup tab). The window then has an extra column, **From supplier stock**.

- **Choose a supplier**: the goods are taken from that supplier's stock only. If that supplier has no warehouse yet, you see "Supplier ... has no stock of ...".
- **Leave it empty**: Kordalo takes from any supplier's stock, starting with the supplier whose stock of that item came in first, and uses the default warehouse last. One row can be split over several suppliers; the invoice then shows one line per supplier.

The supplier choice is what makes the **Stock & Profit** tab show profit per supplier correctly.

## Cash sale or credit sale

- **Received now into** filled: Kordalo saves the invoice and a payment for the full invoice amount into that account. This box starts filled with your default cash/bank account.
- **Received now into** empty: the full amount is added to what the customer owes you. Collect later with **Receive from Customer**.
- Part paid? Clear the box, save, then use **Receive from Customer** for the part received.

## Post the customer invoice: ticked or not

- **Ticked (normal):** Kordalo creates a **Sales Invoice** that also takes the stock out.
- **Not ticked:** only a **Delivery Note** is made. Stock goes out but no invoice is posted, so the customer's balance and your sales figures in the accounts do not change. It shows as "Sale (no invoice)" in the Today tab. The **Received now into** box is hidden. Use this only when goods leave before you bill them.

To bill it later: click the Delivery Note number in the **Today** tab, click **Create** → **Sales Invoice**, check the rates, click **Save**, then **Submit**. Do not use Quick Sale again for the same goods, or the stock goes out twice.

## Things to check if it does not save

- **"Choose a customer, or set a walk-in customer in Setup."**: pick a customer, or ask an Accounts Manager to set **Walk-in customer** on the Setup tab.
- **"Not enough stock of ... to complete this sale."**: you are selling more than is in stock (or in the chosen supplier's stock). Check the **Stock & Profit** tab, or record the purchase first. When supplier tracking is off, Quick Sale only sells from the **Default warehouse** (Setup tab, or **Stores**); stock in other warehouses is not used.
- **"Supplier ... has no stock of ..."**: nothing has ever been bought from that supplier. Clear **From supplier stock** or choose another supplier.
- **"Add at least one item with a quantity."**: each row needs a quantity, or an amount and a rate.
- **"Enter a rate for ...; it would be sold for nothing."**: type the **Rate (per unit)** for that item. To have it filled in next time, set the item's selling price (see *Items and Units*).
- **"... cannot be a fraction"**: the item's unit is whole numbers only (for example **Nos**). Sell whole quantities, or change the item's unit.
- **"Unknown customer ..."**: create the customer first.
- **"Item ... does not keep stock."** or **"is disabled"**: fix the item first.

## Correcting a sale

A saved sale cannot be edited. Cancelling the Sales Invoice needs the **Accounts Manager** role (the Owner and Accountant presets have it; the Trader and Cashier presets do not).

If you have Accounts Manager:

1. Set the **To** date to the day of the sale, open the **Today** tab and click the document number in **Reference**.
2. If money was received with it (**Received now into**), cancel that payment first: on the invoice, open the **Connections** section, click **Payment Entry**, open the payment and click **Cancel**. (If you skip this, the payment stays on the customer as an advance.)
3. Back on the invoice, click **Cancel** and confirm. The stock comes back.
4. Enter the sale again correctly.

If you do not have Accounts Manager (for example the Trader preset):

- Ask the owner or accountant to cancel the invoice as above, then enter the sale again yourself.
- Or reverse it yourself with a return: open the invoice, click **Create** → **Return / Credit Note**, keep all items, **Save** and **Submit**. The stock comes back and the customer's balance goes down. Then enter the sale again correctly. If the customer had paid, the return leaves that money as an amount you owe the customer; refund it or use it on the new sale (see *Returns and Credit Notes*).

A cashier at the till cannot cancel either; they make a return of the paid sale from **Recent Orders** (see *Selling at the Till*).

A "Sale (no invoice)" is a **Delivery Note**. Users with Sales User or Stock User (the Trader preset) can cancel it: open it from **Reference** and click **Cancel**.

To take goods back from a customer after the sale, make a return: on the Sales Invoice click **Create** → **Return / Credit Note** (see *Returns and Credit Notes*).
