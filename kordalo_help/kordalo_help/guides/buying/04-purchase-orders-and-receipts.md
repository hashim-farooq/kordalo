---
title: Purchase Orders and Receiving Goods
summary: How to ask for goods, compare supplier prices, order, receive goods before the bill arrives, and bill them later.
app: kordalo
on_request: true
roles_any: [Purchase User, Purchase Manager, Stock User, Stock Manager]
keywords: [purchase order, po, order to supplier, maal mangwana, purchase receipt, grn, goods received, receive goods, maal aya, material request, request for quotation, rfq, supplier quotation, compare prices, short delivery, rejected goods]
---

# Purchase Orders and Receiving Goods

**Where:** Kordalo → **Buying** (in the column of icons on the left) → **Material Request**, **Request for Quotation**, **Supplier Quotation**, **Purchase Order** or **Purchase Receipt**.

## Which steps do I need?

Use only what helps you:

1. **Material Request**: the store or shop asks for goods.
2. **Request for Quotation** and **Supplier Quotation**: ask several suppliers for a price and compare.
3. **Purchase Order**: you order. No stock or money moves yet.
4. **Purchase Receipt**: goods arrive. Stock goes up.
5. **Purchase Invoice**: the supplier's bill. You now owe them.

A small shop can go straight to a **Purchase Invoice** with **Update Stock** ticked, or Trader Desk's Quick Purchase.

## Ordering

1. Open the **Purchase Order** list and click **Add Purchase Order**. (From a request: open the **Material Request** and click **Create** → **Purchase Order**.)
2. Choose the **Supplier** and the **Required By** date.
3. Add the items, quantities and rates, and check **Set Target Warehouse**.
4. Click **Save**, then **Submit**. Print it or send the PDF to the supplier.

To change a submitted order, use **Update Items**. To stop waiting for the rest, use **Status** → **Close**.

## Receiving goods

1. Open the **Purchase Order** and click **Create** → **Purchase Receipt**.
2. Type the supplier's challan number in **Supplier Delivery Note**.
3. Change the quantities to what really arrived. For damaged goods you refuse, fill the rejected quantity on the row and choose a **Rejected Warehouse**.
4. Check **Accepted Warehouse**.
5. Click **Save**, then **Submit**. Stock goes up now.

Receiving more than you ordered is refused, unless an allowance is set in **Over Delivery/Receipt Allowance (%)** in Stock Settings.

## When the bill comes

1. Open the **Purchase Receipt** (status **To Bill**) and click **Create** → **Purchase Invoice**.
2. Check the rates against the supplier's bill and type their bill number.
3. **Save** and **Submit**. Leave **Update Stock** off, because the goods are already in.

This needs the **Accounts User** or **Accounts Manager** role. A **Purchase User** can look at purchase invoices but not make them: give the bill to your accountant.

To find goods received but not billed yet, type `Received Items To Be Billed` in the search bar.

## Comparing supplier prices

1. Make a **Request for Quotation**, add the items and the suppliers, and submit it.
2. For each answer, click **Create** → **Supplier Quotation** and enter their prices.
3. Open **Buying** → **Reports** → **Supplier Quotation Comparison** to see them side by side.
4. From the best one, click **Create** → **Purchase Order**.

## Sending goods back

Open the **Purchase Receipt** and click **Create** → **Purchase Return**. If it was billed, make the return from the Purchase Invoice (see *Purchase Invoice*).
