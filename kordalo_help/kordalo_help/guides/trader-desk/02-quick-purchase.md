---
title: Quick Purchase
summary: How to record goods bought from a supplier in Trader Desk, paid now or on credit, with or without the vendor bill.
app: trader_desk
roles_any: [Accounts User, Accounts Manager]
keywords: [quick purchase, buy, purchase, khareed, khareedari, maal aaya, goods received, vendor bill, supplier bill, credit purchase, udhaar khareed, cash purchase]
---

# Quick Purchase

**Where:** Trader Desk → **Quick Purchase** button (top of the page).

**Who can use this:** users with the **Accounts User** or **Accounts Manager** role (the Owner, Accountant and Trader presets). Cashiers use the Point of Sale instead.

## Recording a purchase

Before you start: the supplier and the items must already exist in Kordalo (Quick Purchase cannot create them), and each item must have **Maintain Stock** ticked. See *Suppliers* and *Items and Units*.

1. Open **Trader Desk** and check the **Company** at the top.
2. Click **Quick Purchase**. A **Quick Purchase** window opens.
3. Choose the **Supplier**.
4. Check the **Date**. It starts as today. Change it if you are entering an older purchase.
5. In **Items**, add one row for each item (click **Add row** for each new row):
   - **Item**: choose the item.
   - **Quantity**: how much you bought, in the item's unit (for example Kg).
   - **Rate (per unit)**: the price per unit. When you pick an item, Kordalo fills in the item's current average cost as a hint, if the box is empty. Change it to the real price. If the item has no stock yet the box stays empty: always type the rate, otherwise the goods come in at zero cost and your profit figures will be wrong.
6. Leave **Post the vendor bill** ticked (see below).
7. If you paid now, choose the cash or bank account in **Paid now from**. If you will pay later (on credit, udhaar), leave it empty.
8. Click **Save Purchase**.

A green message "Purchase saved and stock received" shows the document number. The stock is now in your warehouse and, if you posted the bill, the supplier's balance goes up.

## Paid now or on credit

- **Paid now from** filled: Kordalo saves the bill and also a payment for the full bill amount from that cash or bank account. The supplier's balance does not change overall (bill and payment cancel out).
- **Paid now from** empty: the full amount is added to what you owe the supplier. Pay later with **Pay Supplier**.
- Paid part now? Leave **Paid now from** empty, save the purchase, then use **Pay Supplier** for the part you paid.

## Post the vendor bill: ticked or not

- **Ticked (normal):** Kordalo creates a **Purchase Invoice** that also receives the stock. The supplier balance and your accounts are updated.
- **Not ticked:** Kordalo creates only a **Purchase Receipt**. The stock comes in, but no bill is posted and the supplier balance does not change. Use this only when goods arrive before the bill. In the **Today** tab it shows as "Purchase (no bill)". The **Paid now from** box is hidden in this case.

When the bill arrives: click the Purchase Receipt number in the **Today** tab, click **Create** → **Purchase Invoice**, check the rates, click **Save**, then **Submit**. Do not use Quick Purchase again for the same goods, or the stock is counted twice.

## Where the stock goes

- If **Track stock separately for each supplier** is on (Setup tab), the goods go into that supplier's own warehouse, which Kordalo creates the first time (under a group called **Supplier Stock**).
- If it is off, the goods go into the company's default warehouse (the one set in Setup, or **Stores**).

## Things to check if it does not save

- **"Add at least one item with a quantity."**: every row needs an item and a quantity above zero.
- **"Item ... does not keep stock."**: the item's **Maintain Stock** tick is off. Quick Purchase is only for stock items.
- **"Item ... is disabled."**: enable the item first.
- **"Rate cannot be negative."**: fix the rate.
- **"Unknown supplier ..."**: the supplier does not exist. Create it first (see *Suppliers*).
- **"... is not a cash or bank account of ..."**: choose another account in **Paid now from**.
- **"... has no warehouse to keep stock in."**: the company has no warehouse. Ask your accountant to add one, or set **Default warehouse** on the Setup tab.

## Correcting a mistake

1. Set the **To** date to the day of the purchase and open the **Today** tab.
2. Click the document number in **Reference**.
3. If you paid with it (**Paid now from**), cancel that payment first: on the bill, open the **Connections** section, click **Payment Entry**, open the payment and click **Cancel**.
4. Back on the bill, click **Cancel** and confirm.
5. Enter the purchase again correctly.

Cancelling also takes the stock back out, so do it before that stock is sold. If the goods are already sold or you are sending some back to the supplier, do not cancel: on the Purchase Invoice click **Create** → **Return / Debit Note** instead.
