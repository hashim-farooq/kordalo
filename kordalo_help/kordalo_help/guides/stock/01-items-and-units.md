---
title: Items and Units (Kg vs Nos)
summary: How to add an item, choose the right unit (Kg for goods sold by weight, Nos for pieces), and set its selling price.
app: kordalo
roles_any: [Stock User, Stock Manager, Item Manager, Sales User, Purchase User, Accounts User]
keywords: [item, product, maal, cheez, new item, add item, unit, uom, kg, kilo, gram, nos, pieces, adad, dana, weight, wazan, selling price, rate, qeemat, price list]
---

# Items and Units (Kg vs Nos)

**Where:** Kordalo → **Stock** → **Setup** → **Item**. Also **Selling** → **Items & Pricing** → **Item**, or type `Item List` in the search bar.

## Adding an item

1. Open the **Item** list and click **Add Item**. A quick-entry window opens.
2. **Item Code**: a short unique name, for example `ALMOND-MAMRA` or simply `Mamra Almonds`.
3. **Item Name**: the name shown on invoices (can be the same as the code).
4. **Item Group**: a category, for example **Products** or your own group like "Dry Fruits".
5. **Default Unit of Measure**: the unit you count stock in. See the next section. This is the most important choice.
6. Keep **Maintain Stock** ticked for goods you buy and sell. (Untick only for services.)
7. Click **Save**, or **Edit Full Form** to set more.

In Trader Desk, the **Import Excel Workbook** button can create items in bulk from your workbook.

## Choosing the unit: Kg or Nos

- **Kg**: for goods sold by weight (dry fruits, spices, rice, sugar). Kg allows decimals, so you can sell 0.25 Kg or 2.5 Kg.
- **Gram**: also allows decimals. Use it only if your prices are per gram.
- **Nos** (numbers) or **Unit**: for goods sold as whole pieces (packets, boxes, bottles). These are **whole numbers only**: you cannot sell 2.5 Nos.

If you try to buy or sell a fraction of an item whose unit is Nos, Kordalo stops you with a message that the quantity must be a whole number. Change the item's unit to Kg if it is really sold by weight.

Whether a unit allows decimals is set on the unit itself: **Stock** → **Setup** → **Unit of Measure (UOM)** → **Must be Whole Number**.

Choose the unit carefully before the first purchase. Once an item has stock transactions, Kordalo does not let you change its **Default Unit of Measure** directly.

## Setting the selling price

Quick Sale, Point of Sale and Sales Invoices fill in the price from the selling price list (usually **Standard Selling**).

- **For a new item:** on the full form, fill **Standard Selling Rate** before the first save.
- **For an existing item:** open **Selling** → **Items & Pricing** → **Item Price**, click **Add Item Price**, choose the **Item Code**, the **Price List** (**Standard Selling**) and type the **Rate**. Save. To change a price, open the existing Item Price and change **Rate**.

The opening stock import and the Excel workbook import can also set selling prices.

## Cost of an item

You do not type the cost on the item. Kordalo works out the cost (**Valuation Rate**) from your purchases and opening stock. With **Calculate average cost automatically** on in Trader Desk, it is the weighted average of everything bought.

## Stopping an item

To stop using an item without deleting it, open it and tick **Disabled**. It no longer appears for new sales and purchases, but its history stays.
