---
title: Fixing Mistakes (Edit, Cancel, Amend, Delete)
summary: How to correct a wrong invoice, payment or stock entry, what happens to its payment, when to use a return instead, and how to get back something deleted.
app: kordalo
on_request: true
keywords: [mistake, wrong entry, galat entry, correct, edit invoice, cancel, amend, delete, undo, wrong amount, wrong customer, wrong date, duplicate entry, restore, deleted by mistake, who changed this, history, rename, merge]
---

# Fixing Mistakes (Edit, Cancel, Amend, Delete)

**Where:** Open the document itself, for example Kordalo → **Accounts** (in the column of icons on the left) → **Sales Invoice** → the wrong invoice. The buttons are at the top right.

## Which way to use

| The document is | What to do |
|---|---|
| **Draft** | Change it and save, or delete it: **⋯** menu at the top right → **Delete** |
| **Submitted**, entered wrong | **Cancel**, then **Amend** |
| **Submitted**, but goods came back or the price was reduced later | Make a return, don't cancel (see *Returns and Credit Notes*) |
| **Submitted**, in a month that is already closed | Leave it, and ask your accountant for a correcting entry with today's date |

## Correcting a submitted document

1. Open it and click **Cancel**. Answer **Yes**.
2. Click **Amend**. A new draft with the same content opens; its number ends with `-1`.
3. Correct it, click **Save**, then **Submit**.

The cancelled one stays in the list for the record, but no longer counts in stock or accounts.

## When it says other documents are linked

If another document was made from it, for example a return of the invoice or an invoice of the order, a **Cancel All Documents** window lists them. **Cancel All** cancels them together. Read the list first: you then have to enter again what was right.

To do it by hand, cancel in the opposite order of making: first the return, then the invoice, then the delivery, then the order.

## When the invoice was already paid

Don't cancel the payment first. Cancelling an invoice leaves its payment alone: the money stays on the customer's or supplier's account as an advance. Use it on the corrected invoice before you submit: **Payments** tab → **Advance Payments** → **Get Advances Received** (on a Purchase Invoice: **Get Advances Paid**).

Cancel the **Payment Entry** only when the payment itself is wrong, for example the wrong amount.

## Who can cancel

- Sales Invoice: **Accounts Manager**.
- Purchase Invoice, Payment Entry and Journal Entry: **Accounts User** or **Accounts Manager**.
- Delivery Note: **Sales User** or **Stock User**. Purchase Receipt: **Purchase User** or **Stock User**. Stock Entry: **Stock User**.
- Deleting a draft Sales Invoice or Purchase Invoice also needs **Accounts Manager**; others can leave the draft, it does not count.

## Entered twice

Keep one and cancel the other. Check that the payment is on the one you keep. Don't make an opposite entry to balance it.

## A customer, supplier or item with a wrong or double name

To correct the name, open the record and choose **⋯** → **Rename**. Old documents follow the new name.

To join two records for the same person or item, rename one to the exact name of the other and tick **Merge with existing**. This can't be undone.

## Seeing who changed something

Open the document and scroll down to **Activity**: it shows who made, changed, submitted and cancelled it, and when.

## Getting back something deleted

A **System Manager** can type `Deleted Document List` in the search bar, open the record and click **Restore**. A cancelled document can't be made active again; use **Amend**.
