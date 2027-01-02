---
title: Batches, Expiry Dates and Serial Numbers
summary: How to track expiry dates with batches, track single pieces with serial numbers, and find stock that is about to expire.
app: kordalo
on_request: true
roles_any: [Stock User, Stock Manager, Item Manager]
keywords: [batch, expiry, expiry date, expire, lot, lot number, serial number, serial no, imei, warranty, near expiry, purana maal, fifo, shelf life]
---

# Batches, Expiry Dates and Serial Numbers

**Where:** On the item: Kordalo → **Stock** (in the column of icons on the left) → **Item** → open the item → **Inventory** tab → **Serial Nos / Batches**. Lists: **Stock** → **Serial & Batch** → **Batch No** or **Serial No**.

## Batch or serial number?

- **Batch**: many units that came together and expire together, such as a carton lot of food.
- **Serial number**: one number per single piece, such as a machine or a phone.

Turn on only what you need: every purchase and sale of that item will then ask for it.

## Switching it on for your Kordalo (once)

Batches and serial numbers are off at first. Until you do this, saving an item with them says "... is disabled in Stock Settings".

1. Type `Stock Settings` in the search bar and open the **Serial & Batch Item** tab.
2. Tick **Activate Serial / Batch No for Item** and click **Save**.

This needs the **Stock Manager** role.

## Turning it on for an item

This needs the **Item Manager** role.

1. Open the item and go to the **Inventory** tab → **Serial Nos / Batches**.
2. For batches tick **Has Batch No**. Tick **Automatically Create New Batch** if Kordalo should number them, and **Has Expiry Date** if they expire. **Shelf Life In Days** fills the expiry date for you.
3. For single pieces tick **Has Serial No**. A **Serial Number Series** lets Kordalo number them.
4. Click **Save**.

Do this before the item's first stock movement. Once an item has stock entries, these ticks can't be changed: make a new item and move the stock to it.

## Buying and selling

- When you receive goods, give the batch or serial numbers on the item row. If they are created automatically, leave it empty.
- To set a batch's **Expiry Date**, open the batch (**Batch No** list).
- When you sell, choose the batch or serial number on the row, or let Kordalo pick it. The order it picks in is **Pick Serial / Batch Based On** in Stock Settings (**FIFO**, **LIFO** or **Expiry**).

## Finding stock that will expire

Type `Batch Item Expiry Status` in the search bar: it shows each batch and the days left. `Batch-Wise Balance History` shows how much of each batch is left.

Take expired goods out with a **Material Issue** (see *Moving, Issuing and Writing Off Stock (Stock Entry)*).
