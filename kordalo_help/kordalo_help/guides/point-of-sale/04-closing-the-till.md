---
title: Closing the Till and Counting Cash (POS Closing Entry)
summary: How to close the till at the end of the shift, count the cash, and understand the difference between expected and counted amounts.
app: kordalo
roles_any: [Sales User, Sales Manager, Accounts User, Accounts Manager]
keywords: [close till, closing entry, pos closing, end of day, cash count, galla ginna, cash short, cash excess, kam, zyada, shift end, z report]
---

# Closing the Till and Counting Cash (POS Closing Entry)

**Where:** Point of Sale screen → **…** menu → **Close the POS** (shortcut **Shift + Ctrl + C**). Closing entries are listed under **Selling** → **POS** → **POS Closing Entry**.

## Closing the till at the end of the shift

1. On the Point of Sale screen, open the **…** menu and click **Close the POS**.
2. A new **POS Closing Entry** opens. **POS Opening Entry**, **Company**, **POS Profile**, **Cashier** and **Period End Date** are already filled in, and Kordalo loads the shift's sales.
3. Count the cash in the drawer.
4. In **Modes of Payment** → **Payment Reconciliation**, type the counted amount in **Closing Amount** for each payment method. Kordalo first fills **Closing Amount** with the expected amount, so always replace it with what you actually counted.
5. Look at **Difference** (see below).
6. Save, then click **Submit**.

The till is now closed. The next shift starts with a new opening entry.

## Expected amount, closing amount and difference

For each payment method the table shows:

- **Opening Amount**: what was in the drawer at the start.
- **Expected Amount**: opening amount plus payments taken during the shift.
- **Closing Amount**: what you counted.
- **Difference**: counted minus expected. Negative means cash is short (kam); positive means extra cash (zyada).

Example: opening Rs 2,000, cash sales Rs 18,500, expected Rs 20,500. You count Rs 20,300. Difference −200 (short by Rs 200).

Count again before submitting if the difference is large. Explain any difference to the owner.

## The summary on the closing entry

The **Linked Invoices** section lists every sale in the shift. **Totals** shows **Total Quantity**, **Net Total**, **Total Taxes and Charges** and **Grand Total** for the shift. You can print the closing entry as an end-of-day summary.

## If closing fails

If the closing entry shows **Failure Description** with an error, read the message, fix the cause (for example a missing account), and click **Retry**.

## Who can close the till

The cashier who opened the till can close it (Sales User role on sites set up with Point of Sale). If the cashier is not available, the owner or manager can open **Selling** → **POS** → **POS Closing Entry**, click **Add POS Closing Entry**, choose the cashier's **POS Opening Entry**, and complete the steps above.
