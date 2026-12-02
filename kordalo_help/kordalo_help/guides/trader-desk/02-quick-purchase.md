---
title: Quick Purchase
summary: How to record goods bought from a supplier in Trader Desk, paid now or on credit, with or without the vendor bill.
app: trader_desk
roles_any: [Accounts User, Accounts Manager]
keywords: [quick purchase, buy, purchase, khareed, khareedari, maal aaya, goods received, vendor bill, supplier bill, credit purchase, udhaar khareed, cash purchase]
---

# Quick Purchase

**Where:** Trader Desk → **Quick Purchase** button (top of the page).

## Recording a purchase

1. Open **Trader Desk** and check the **Company** at the top.
2. Click **Quick Purchase**. A **Quick Purchase** window opens.
3. Choose the **Supplier**.
4. Check the **Date**. It starts as today. Change it if you are entering an older purchase.
5. In **Items**, add one row for each item:
   - **Item**: choose the item.
   - **Quantity**: how much you bought, in the item's unit (for example Kg).
   - **Rate (per unit)**: the price per unit. When you pick an item, Kordalo fills in the item's current average cost as a hint, if the box is empty. Change it to the real price.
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

## Where the stock goes

- If **Track stock separately for each supplier** is on (Setup tab), the goods go into that supplier's own warehouse, which Kordalo creates the first time (under a group called **Supplier Stock**).
- If it is off, the goods go into the company's default warehouse (the one set in Setup, or **Stores**).

## Things to check if it does not save

- **"Add at least one item with a quantity."**: every row needs an item and a quantity above zero.
- **"Item ... does not keep stock."**: the item's **Maintain Stock** tick is off. Quick Purchase is only for stock items.
- **"Item ... is disabled."**: enable the item first.
- **"Rate cannot be negative."**: fix the rate.

## Correcting a mistake

Open the document from the **Today** tab (click its number in **Reference**), then use **Cancel** on that document. After cancelling, enter the purchase again correctly. Cancelling also removes the stock it added, so do it before that stock is sold if you can. If a payment was made with it, cancel the payment (Payment Entry) first.
