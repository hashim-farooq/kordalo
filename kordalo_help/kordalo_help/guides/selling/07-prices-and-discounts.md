---
title: Price Lists, Discounts and Offers
summary: How to keep different prices for different customers, give quantity discounts or free items automatically, and limit how much discount staff can give.
app: kordalo
on_request: true
roles_any: [Sales Master Manager, Purchase Master Manager, Sales Manager, Purchase Manager, Accounts Manager, Item Manager]
keywords: [price list, wholesale price, retail price, thok, parchoon, rate list, item price, special price, pricing rule, discount, offer, promotion, buy one get one, free item, quantity discount, max discount, price change]
---

# Price Lists, Discounts and Offers

**Where:** Kordalo → **Selling** (in the column of icons on the left) → **Items** → **Price List** or **Pricing Rule**. Single prices: type `Item Price List` in the search bar.

## How Kordalo picks a price

When you add an item to a sale, Kordalo looks for an **Item Price** in the sale's price list, for that item and unit. A price set for one customer wins over the general one. Then any matching **Pricing Rule** changes it. You can still type another rate unless it is blocked.

## Separate wholesale and retail prices

1. Open **Price List** and click **Add Price List**.
2. Type a **Price List Name**, for example "Wholesale". Choose the **Currency** and tick **Selling**.
3. Click **Save**, then **Add / Edit Prices** to enter the prices.
4. For each wholesale customer, open the customer and set **Price List** in the **Defaults** section.

Their sales then use the wholesale prices. At the till, the POS Profile's **Price List** is used.

Making price lists and prices needs the **Sales Master Manager** or **Purchase Master Manager** role.

## A special price for one customer

1. Open the **Item Price** list and click **Add Item Price**.
2. Choose the **Item Code**, **UOM** and **Price List**.
3. Choose the **Customer** and type the **Rate**.
4. To limit it in time, set **Valid From** and **Valid Up To**.
5. Click **Save**.

To change a price from a certain day, add a new Item Price with that **Valid From**; old bills don't change.

## Automatic discounts and free items

1. Open **Pricing Rule** and click **Add Pricing Rule**.
2. Type a **Title**. In **Apply On**, choose **Item Code**, **Item Group**, **Brand** or **Transaction** (the whole bill), and add the items or groups.
3. In **Price or Product Discount**, choose **Price** for a discount or **Product** for a free item.
4. Tick **Selling**. To limit it, choose **Applicable For** (for example **Customer Group**).
5. Set **Min Qty (As Per Stock UOM)** or **Min Amt** if it starts at a quantity or amount.
6. Fill the discount (**Discount Percentage**, **Discount Amount** or **Rate**) or the **Free Item** and **Qty**.
7. Set **Valid From** and **Valid Up To**, then click **Save**.

Making pricing rules needs the **Sales Manager**, **Purchase Manager**, **Accounts Manager** or **System Manager** role.

If two rules fit the same sale, Kordalo needs a **Priority** on them to know which one wins.

## Limiting discounts

Open the item → **Sales** tab → **Max Discount (%)**. A sale with a bigger discount on that item can't be saved. Changing an item needs the **Item Manager** role.

To stop staff selling below cost, turn on **Validate selling price for Item against purchase or valuation rate** in the Selling settings (type `Selling Settings` in the search bar).
