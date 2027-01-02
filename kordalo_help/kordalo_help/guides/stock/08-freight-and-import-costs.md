---
title: Adding Freight, Customs and Other Costs to Stock (Landed Cost)
summary: How to add transport, loading, customs or clearing charges to the cost of goods you already received, so profit is right.
app: kordalo
on_request: true
roles_any: [Stock Manager]
keywords: [landed cost, freight, kiraya, transport, loading, mazdoori, customs, duty, clearing, import cost, cost of goods, item cost]
---

# Adding Freight, Customs and Other Costs to Stock (Landed Cost)

**Where:** Kordalo → **Stock** (in the column of icons on the left) → **Tools** → **Landed Cost Voucher**.

## When to use it

Use it when transport, customs or loading is a separate bill, and you want it in the cost of the goods instead of as a plain expense. The goods' cost goes up, so profit on those items is real.

If the supplier puts the freight on the same bill, add it in the taxes and charges table of the **Purchase Invoice** instead.

## Adding the cost

1. First submit the **Purchase Receipt** (or the **Purchase Invoice** with **Update Stock** ticked).
2. Open **Landed Cost Voucher** and click **Add Landed Cost Voucher**.
3. In **Vouchers**, choose the document type and the receipt.
4. Click **Get Items**.
5. In **Landed Cost**, add a row for each charge: the account, a description and the amount.
6. In **Distribute Charges Based On** choose **Qty** or **Amount** (or **Distribute Manually**).
7. Click **Save**, check each item's share, then **Submit**.

This needs the **Stock Manager** role. The transporter's own bill is still entered as a Purchase Invoice; ask your accountant which account both should use, so the cost isn't counted twice.

If some of the goods were already sold, Kordalo also corrects the cost of those sales.
