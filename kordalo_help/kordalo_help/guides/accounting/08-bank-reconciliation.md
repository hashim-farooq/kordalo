---
title: Bank Accounts and Matching the Bank Statement
summary: How to add a bank account, import the bank statement, match it to your entries, and record bank charges.
app: kordalo
on_request: true
roles_any: [Accounts User, Accounts Manager]
keywords: [bank, bank account, bank statement, reconciliation, reconcile, match, bank charges, cheque, clearance, clearance date, cheque bounce, online transfer, iban, bank ka hisaab]
---

# Bank Accounts and Matching the Bank Statement

**Where:** Kordalo → **Accounts** (in the column of icons on the left) → **Banking** → **Bank Account** or **Bank Clearance**. The matching screen is the **Banking** link in the same section.

## Adding a bank account

1. First add the ledger account under **Bank Accounts** in the Chart of Accounts (see *Chart of Accounts*).
2. Open **Bank Account** and click **Add Bank Account**.
3. Type the **Account Name** and choose the **Bank**.
4. Tick **Is Company Account**, choose the **Company** and the ledger account in **Company Account**.
5. Fill **IBAN** and **Bank Account No** if you want them on record.
6. Click **Save**.

## Matching with a bank statement

Use a computer: the Banking screen doesn't work on a phone.

1. Open the **Banking** screen and choose the company, the bank account and the dates.
2. Click **Import Bank Statement** and upload the file from your bank (CSV, Excel or PDF). Check the columns and import.
3. Back on the matching screen, pick a bank line on one side and the matching Kordalo entry on the other, then match them.
4. If Kordalo has no entry for a bank line, create it there: **Record Payment** for a customer or supplier, **Bank Entry** for charges or profit, **Transfer** between your own accounts.

When every line is matched, the bank's balance and Kordalo's agree, apart from cheques that have not cleared yet.

## The simple way: clearance dates

Without importing a file:

1. Open **Bank Clearance**.
2. Choose the **Account**, **From Date** and **To Date**, and click **Get Payment Entries**.
3. Type the date each entry reached the bank.
4. Click **Update Clearance Date**.

To see what has not cleared, type `Bank Reconciliation Statement` in the search bar.

## A cheque that bounced

The money never came, so the payment must not stay. Open the **Payment Entry** and click **Cancel**. The customer owes the amount again. Record any bank charge with a **Bank Entry** or a Journal Entry.
