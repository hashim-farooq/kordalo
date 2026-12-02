---
title: Items and Units (Kg vs Nos)
summary: How to add an item, choose the right unit (Kg for goods sold by weight, Nos for pieces), sell in a second unit such as Box, set its selling price, and how its cost is worked out (FIFO or Moving Average).
app: kordalo
roles_any: [Stock User, Stock Manager, Item Manager, Sales User, Purchase User, Accounts User]
keywords: [item, product, maal, cheez, new item, add item, unit, uom, kg, kilo, gram, nos, pieces, adad, dana, weight, wazan, selling price, rate, qeemat, price list, box, dabba, carton, packet, second unit, conversion factor, fifo, moving average, average cost, lagat, valuation]
---

# Items and Units (Kg vs Nos)

**Where:** Kordalo → **Stock** (in the column of icons on the left) → **Item**. Also **Selling** → **Items** → **Item**, or type `Item List` in the search bar.

**Before you start:** adding or changing items needs the **Item Manager** role (the Owner and Accountant presets have it; the Trader and Cashier presets do not). Filling **Standard Selling Rate** on a new item also needs **Sales Master Manager** (Owner and Accountant have it); without it the save fails, so leave that field empty.

## Adding an item

1. Open the **Item** list and click **Add Item**. A small window opens.
2. **Item Code** (mandatory): a short unique name, for example `ALMOND-MAMRA` or simply `Mamra Almonds`.
3. **Item Name**: the name shown on invoices (if left empty, the code is used).
4. **Item Group** (mandatory): a category, for example **Products** or your own group like "Dry Fruits".
5. **Default Unit of Measure** (mandatory): the unit you count stock in. See the next section. This is the most important choice.
6. Keep **Maintain Stock** ticked for goods you buy and sell. (Untick only for services.)
7. Click **Save**. To set a selling price at the same time, click **Edit Full Form** instead and see *Setting the selling price* below.

Adding items needs the **Item Manager** role (the Owner and Accountant presets have it; the Trader and Cashier presets do not).

In Trader Desk, the **Import Excel Workbook** button can create items in bulk from your workbook.

## Choosing the unit: Kg or Nos

- **Kg**: for goods sold by weight (dry fruits, spices, rice, sugar). Kg allows decimals, so you can sell 0.25 Kg or 2.5 Kg.
- **Gram**: also allows decimals. Use it only if your prices are per gram.
- **Nos** (numbers) or **Unit**: for goods sold as whole pieces (packets, boxes, bottles). These are **whole numbers only**: you cannot sell 2.5 Nos.

If you try to buy or sell a fraction of an item whose unit is Nos, Kordalo stops you with "Row 1: Quantity (2.5) cannot be a fraction. To allow this, disable 'Must be Whole Number' in UOM Nos." Do not change the Nos unit; use Kg for items really sold by weight.

Whether a unit allows decimals is set on the unit itself: **Stock** → **Setup** → **Unit of Measure (UOM)** → open the unit → **Must be Whole Number**.

Choose the unit carefully before the first purchase. Once an item has stock transactions, Kordalo does not let you change its **Default Unit of Measure** ("Default Unit of Measure for Item ... cannot be changed directly because you have already made some transaction(s) with another UOM"). Then make a new item with the right unit and disable the old one.

## Setting the selling price

Quick Sale, Point of Sale and Sales Invoices fill in the price from the selling price list (usually **Standard Selling**).

- **For a new item:** on the full form (**Edit Full Form**), fill **Standard Selling Rate** before the first save. The field disappears after the item is saved. This needs the **Sales Master Manager** role; without it leave the field empty, or the save fails.
- **For an existing item:** type `Item Price List` in the search bar, click **Add Item Price**, choose the **Item Code**, check the **UOM**, choose the **Price List** (**Standard Selling**) and type the **Rate**. Save. To change a price, open the existing Item Price for that item and price list and change **Rate**.

Adding or changing selling prices needs the **Sales Master Manager** role. The Owner and Accountant presets have it; the Trader and Cashier presets do not. If you get "Not permitted", ask the owner to set the price or add that role (see *Adding Users and Roles*).

The opening stock import and the Excel workbook import can also set selling prices.

## Selling in a second unit (for example Kg and Box)

An item counts stock in one unit (its **Default Unit of Measure**, for example **Kg**), but you can also buy or sell it in other units, such as a **Box** of 5 Kg.

1. Open the item and go to the **UOM** tab.
2. In the **UOM Conversion Details** table, the default unit is already there with **Conversion Factor** 1.
3. Add a row: **UOM** = **Box**, **Conversion Factor** = 5 (how many Kg in one Box). Save.

If the unit you need (for example "Packet") is not in the list, create it first: **Stock** → **Setup** → **Unit of Measure (UOM)** → **Add UOM**.

To sell in the second unit:

- **Sales Invoice:** in the item row, open the full row (pencil icon) and change **UOM** to **Box**. Kordalo fills **UOM Conversion Factor** and takes 5 Kg out of stock for each Box.
- **Till (Point of Sale):** click the item in the cart, and in **Item Details** change **UOM** to **Box**.

The price per Box is the price per Kg times the conversion factor, unless you set a separate Item Price for the Box (choose **Box** in the Item Price's **UOM**).

## How stock cost is worked out

You do not type the cost on the item. Kordalo works out the cost (**Valuation Rate**) from your purchases and opening stock, using a valuation method:

- **FIFO** (first in, first out): the default set up for every company. Each sale is costed at the price of the oldest stock still in hand.
- **Moving Average**: each purchase updates the item's average cost, and each sale is costed at that average.

Kordalo uses the item's own **Valuation Method** (**Inventory** tab on the item) if one is set; otherwise the company's **Default Stock Valuation Method** (Company record → **Stock and Manufacturing** tab). Items created by Trader Desk's **Import Excel Workbook** are set to **Moving Average**. Trader Desk's **Calculate average cost automatically** setting is explained in *Trader Desk Setup and Settings*.

The company's method cannot be changed once its items without their own method have stock transactions ("Can't change the valuation method, as there are transactions against some items which do not have its own valuation method"), so decide before your first purchase.

## Stopping an item

To stop using an item without deleting it, open it and tick **Disabled**, then save. It no longer appears for new sales and purchases, but its history stays.
