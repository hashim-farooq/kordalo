---
title: Production: Recipes (BOM) and Work Orders
summary: How to record making or packing goods from raw materials, so raw stock goes down, finished stock goes up, and the cost is right.
app: kordalo
on_request: true
roles_any: [Manufacturing User, Manufacturing Manager, Stock User, Stock Manager]
keywords: [production, manufacturing, bom, bill of materials, recipe, work order, raw material, finished goods, packing, repack, roasting, mix, banana, wastage, process loss, assemble, cost of making]
---

# Production: Recipes (BOM) and Work Orders

**Where:** Type `BOM List`, `Work Order List` or `New Stock Entry` in the search bar.

## Which way fits me?

- **Trader Desk's Stock Register**: only quantities (how much went in, came out and was lost). See *Stock Register*.
- **A Repack stock entry**: now and then you turn some goods into others, such as opening a 25 kg sack into 1 kg packets.
- **BOM and Work Order**: you make the same product regularly and want its cost and planned quantities.

## Repacking without a recipe

1. Type `New Stock Entry` in the search bar.
2. Choose the **Stock Entry Type** **Repack**.
3. Add a row for what you use, with its source warehouse.
4. Add a row for what you get, with its target warehouse, and mark it as the finished item.
5. Click **Save**, then **Submit**. The cost of what you used moves to what you made.

If you got less than you used, enter the real quantities: the loss goes into the cost of the finished goods.

## Making a recipe (BOM)

1. Type `New BOM` in the search bar.
2. Choose the **Item to Manufacture** and the **Quantity (Output Qty)** the recipe makes.
3. Add the raw materials and quantities in **Components**.
4. If some weight is always lost, type it in **% Process Loss**.
5. Click **Save**, then **Submit**.

A submitted BOM can't be edited. For a change, click **New Version**. If material prices changed, click **Update Cost**.

## Making a batch (Work Order)

1. Type `New Work Order` in the search bar.
2. Choose the **Item To Manufacture**, the **BOM No** and the **Qty To Manufacture**.
3. Check the **Work-in-Progress Warehouse** and **Target Warehouse**. If you don't move materials to the work area first, tick **Skip Material Transfer to WIP Warehouse**.
4. Click **Save**, then **Submit**.
5. Click **Start** to take the materials, and **Finish** when it is made. Each opens a stock entry: check it and submit it.

Raw materials go down, finished goods go up, and the cost per unit is worked out from what was used.

Making BOMs and Work Orders needs the **Manufacturing User** role.
