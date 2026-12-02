---
title: Warehouses
summary: What warehouses are in Kordalo, which ones you get by default, how Trader Desk uses supplier warehouses, and how to add a new one.
app: kordalo
roles_any: [Stock User, Stock Manager, Accounts Manager]
keywords: [warehouse, godam, store, stores, location, shop, dukaan, supplier stock, stock location, new warehouse]
---

# Warehouses

**Where:** Kordalo → **Stock** (in the column of icons on the left) → **Warehouse**, or type `Warehouse List` in the search bar.

## What a warehouse is

A warehouse is any place you keep stock: your shop, a godown, a cold store. Every stock quantity in Kordalo belongs to one item **and** one warehouse. Each warehouse belongs to one company.

## Warehouses you already have

Every company starts with a group called **All Warehouses** containing:

- **Stores**: the main one. Most traders keep all their stock here.
- **Work In Progress**, **Finished Goods**: for manufacturing. You can ignore them.
- **Goods In Transit**: for goods on the way between places.

Names end with the company short code, for example `Stores - AB`.

## Supplier warehouses (Trader Desk)

If **Track stock separately for each supplier** is on in Trader Desk, Kordalo creates one warehouse per supplier the first time you buy from them. They sit under a group called **Supplier Stock**, are named after the supplier, and the **Stock Owner (Supplier)** field shows the supplier. Kordalo uses them to know whose goods are being sold. Do not rename, delete or reuse them for other stock.

## Adding a warehouse

1. Open the **Warehouse** list and click **Add Warehouse**.
2. Type the **Warehouse Name**, for example "Godown Jodia Bazar".
3. Check the **Company**.
4. Set **Parent Warehouse** to **All Warehouses** (or another group).
5. Leave **Is Group Warehouse** unticked (only groups can contain other warehouses; stock is kept in non-group warehouses).
6. Click **Save**. Kordalo adds the company's short code to the name, for example `Godown Jodia Bazar - AB`.

Adding warehouses needs the **Item Manager** role (the Owner and Accountant logins have it).

## Choosing the warehouse on documents

- **Sales Invoice**: tick **Update Stock**, then choose **Source Warehouse**.
- **Purchase Invoice**: tick **Update Stock**, then choose **Set Accepted Warehouse**.
- **Point of Sale**: the **Warehouse** on the POS Profile.
- **Stock Reconciliation**: the **Warehouse** on each row (or **Default Warehouse** at the top).
- **Trader Desk**: the **Default warehouse** on the Setup tab (or supplier warehouses when supplier tracking is on).

## Seeing stock in each warehouse

Use the **Stock Balance** report and filter **Warehouses**. See *Stock Balance and Stock Ledger Reports*.
