---
title: Journal Entries
summary: How to make a Journal Entry for adjustments, transfers and other entries that are not invoices or payments.
app: kordalo
roles_any: [Accounts User, Accounts Manager]
keywords: [journal entry, jv, journal voucher, adjustment, transfer, contra, cash to bank, debit, credit, naam, jama, opening entry, correction, customer and supplier, same party, set off, adjust balance, hisaab barabar, khata adjust, len den]
---

# Journal Entries

**Where:** Kordalo → **Accounts** (in the column of icons on the left) → **Journal Entry**, or type `New Journal Entry` in the search bar.

## When to use a Journal Entry

Use a Journal Entry for entries that are not a sale, purchase or party payment, for example:

- Moving cash to the bank (deposit) or bank to cash (withdrawal).
- The owner putting new capital into the business.
- Correcting an entry posted to the wrong account.
- Year-end adjustments by your accountant.

For everyday work, use the right screen instead: Sales Invoice, Purchase Invoice, Payment Entry, or Trader Desk (Trader Desk's expenses, drawings, wages and opening balances are saved as Journal Entries for you).

## Making a Journal Entry

1. Open the **Journal Entry** list and click **Add Journal Entry**.
2. Choose **Entry Type**. **Journal Entry** is the general type. Others include **Bank Entry**, **Cash Entry**, **Contra Entry** (cash ↔ bank) and **Opening Entry**. A **Bank Entry** also needs **Reference Number** and **Reference Date** (for example the cheque number and date).
3. Check the **Company** and set the **Posting Date**.
4. In **Accounting Entries**, add at least two rows. For each row:
   - **Account**: the account.
   - **Party Type** and **Party**: needed for customer or supplier accounts (Debtors, Creditors), and left empty for other accounts.
   - **Debit** or **Credit**: the amount.
5. The **Total Debit** must equal the **Total Credit**. If not, **Difference (Dr - Cr)** shows the gap.
6. Add a **User Remark** to explain the entry.
7. Click **Save**, then **Submit**, and answer **Yes** to confirm.

If Kordalo says "Total Debit must be equal to Total Credit", fix the amounts until **Difference (Dr - Cr)** is zero. Each row must have either a debit or a credit, not both and not neither. Making Journal Entries needs the **Accounts User** or **Accounts Manager** role.

## Example: depositing cash in the bank

Rs 100,000 cash deposited into Meezan Bank:

| Account | Debit | Credit |
|---|---|---|
| Meezan Bank - AB | 100,000 | |
| Cash - AB | | 100,000 |

## Same person is both your customer and your supplier

If someone buys from you and also sells to you, Kordalo keeps two balances: what they owe you (as a customer) and what you owe them (as a supplier). To settle one against the other, make a Journal Entry:

1. **Add Journal Entry**, **Entry Type** **Journal Entry**, check **Company** and **Posting Date**.
2. Row 1: **Account** `Creditors - AB`, **Party Type** **Supplier**, **Party** the supplier, **Debit** the amount to set off.
3. Row 2: **Account** `Debtors - AB`, **Party Type** **Customer**, **Party** the customer, **Credit** the same amount.
4. In **User Remark** write, for example, "Set off customer balance against supplier balance".
5. **Save** and **Submit**.

Use the smaller of the two balances as the amount. Example: Ali owes you Rs 30,000 as a customer and you owe Ali Rs 50,000 as a supplier. Set off Rs 30,000: afterwards Ali owes you nothing and you owe Ali Rs 20,000.

Both balances go down by the amount. To mark particular invoices or bills as settled, open each row (pencil icon) and choose **Reference Type** and **Reference Name**, or match them later with the **Payment Reconciliation** tool.

## Debit and credit in simple words

- **Debit** an asset or expense account to increase it (more cash, more expense).
- **Credit** an asset account to decrease it (less cash).
- **Credit** a liability, equity or income account to increase it (more owed, more capital, more income).

If unsure, ask your accountant before submitting.

## Cancelling a Journal Entry

Open it, click **Cancel** and answer **Yes**. To correct it, click **Amend** after cancelling, fix it, save and submit. Cancelled entries no longer count in any report.

For Journal Entries created by Trader Desk (expenses, drawings, wages, advances): cancelling the Journal Entry also removes the matching line from Trader Desk. If one entry holds several people's wages, all of them are removed, so re-enter the ones that were right. Then make the correct entry again in Trader Desk rather than with **Amend**.
