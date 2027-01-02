---
title: Delivery Notes
summary: How to send goods to a customer before the bill, bill them later, and take delivered goods back.
app: kordalo
on_request: true
roles_any: [Stock User, Stock Manager, Sales User]
keywords: [delivery note, challan, delivery challan, dispatch, maal bhejna, send goods, bill later, to bill, transporter, sales return, delivery return]
---

# Delivery Notes

**Where:** Kordalo → **Selling** (in the column of icons on the left) → **Delivery Note** (also under **Stock**), or type `New Delivery Note` in the search bar.

## When to use one

Use a Delivery Note (challan) when goods leave before you make the bill. Stock goes down when it is submitted. The customer owes nothing yet: that happens on the Sales Invoice.

If you bill and hand over the goods together, you don't need it. Use a **Sales Invoice** with **Update Stock** ticked.

## Making a delivery note

1. From an order: open the **Sales Order** and click **Create** → **Delivery Note**. Otherwise open the **Delivery Note** list and click **Add Delivery Note**, then choose the **Customer**.
2. Check **Set Source Warehouse**: the place the goods leave from.
3. Check the items and quantities.
4. To record the truck, open the **More Info** tab and fill **Transporter Info**.
5. Click **Save**, then **Submit**.

To print it without prices, tick **Print Without Amount** before printing.

## Billing it later

1. Open the submitted delivery note. Its status is **To Bill**.
2. Click **Create** → **Sales Invoice**.
3. Check it, **Save** and **Submit**.

This needs the **Accounts User** or **Accounts Manager** role. Without it, tell your accountant the delivery note's number.

Leave **Update Stock** off on that invoice: the stock already went out. To find everything delivered but not billed, type `Delivered Items To Be Billed` in the search bar.

## When goods come back

1. Open the submitted delivery note.
2. Click **Create** → **Sales Return**.
3. Keep only the rows that came back, with negative quantities.
4. **Save** and **Submit**. The goods are back in stock.

If it was already billed, make the return from the invoice instead (see *Returns and Credit Notes (Sales)*).

## Common problems

- **"... units of ... needed in ... to complete this transaction."** There is not enough stock in that warehouse. Check the quantity, the unit and the warehouse, or record the purchase first.
- **You can't make an invoice from it:** it is still a draft, or already fully billed (status **Completed**).
