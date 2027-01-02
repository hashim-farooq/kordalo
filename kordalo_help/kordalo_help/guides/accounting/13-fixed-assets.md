---
title: Assets and Depreciation (Machines, Vehicles, Furniture)
summary: How to record things you own and use for years, spread their cost over time, and sell or scrap them.
app: kordalo
on_request: true
roles_any: [Accounts User, Accounts Manager]
keywords: [asset, fixed asset, machine, vehicle, gari, furniture, generator, depreciation, scrap, sell asset, asset register, repair]
---

# Assets and Depreciation (Machines, Vehicles, Furniture)

**Where:** Type `Asset List` in the search bar.

## Asset or expense?

Something you use for years (a machine, a vehicle, a freezer) is an asset. Its cost is spread over its life: that is depreciation. Small things you use up are ordinary expenses. Your accountant decides where the line is and how many years to use.

## Setting up

1. Type `New Asset Category` in the search bar. Name it, for example "Machinery", choose the accounts for your company, and save.
2. Make an item for it: untick **Maintain Stock**, tick **Is Fixed Asset** and choose the **Asset Category**.
3. Add a **Location** if you have none (type `New Location`).

## Recording an asset

1. Buy it with a **Purchase Invoice** or **Purchase Receipt** using that item.
2. Type `New Asset` in the search bar. Choose the **Item Code**, type the **Asset Name**, choose the **Location**, fill **Available for Use Date** (the day you start using it; depreciation starts from there) and link the purchase.
3. For something you already owned, choose **Existing Asset** in **Asset Type** and fill the purchase date and amount.
4. Tick **Calculate Depreciation** and, in the **Depreciation** tab, set the method, **Total Number of Depreciations** and **Frequency of Depreciation (Months)**.
5. Click **Save**, then **Submit**.

Recording an asset needs the **Accounts User** role; making its item needs **Item Manager**.

Kordalo then books the depreciation by itself on each date.

## Selling or scrapping

Open the asset. Use **Sell Asset** to make the sales invoice, or **Scrap Asset** if it is worth nothing. Kordalo works out the gain or loss.

Type `Fixed Asset Register` in the search bar for a list of all assets and their value today.
