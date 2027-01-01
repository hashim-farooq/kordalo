---
title: Common Messages and What to Do
summary: What Kordalo's usual error and warning messages mean and how to fix them, for stock, dates, credit limits, permissions and saving.
app: kordalo
keywords: [error, message, warning, galti, masla, kaam nahi kar raha, not saving, save nahi ho raha, submit nahi ho raha, insufficient stock, negative stock, not permitted, permission, credit limit, frozen, closed, fiscal year, missing fields, modified, refresh, session expired, duplicate, cannot cancel, cannot delete, linked, valuation rate]
---

# Common Messages and What to Do

**Where:** On any screen. With the message open, click **Help** on the right edge and then **Explain this error**.

## Something is not filled in

- **"Missing Fields"** or **"Value missing for ..."**: a mandatory field is empty. Fill the fields it lists; they have a red star. A field can be on another tab or inside a table row.
- **"Could not find ..."**: the name you typed is not in Kordalo, for example a customer or warehouse that does not exist. Choose it from the list, or create it first.
- **"Duplicate Name"**: a record with that name is already there. Search for it and use that one.

## Stock messages

- **"Insufficient Stock"** ("... units of ... needed in ... to complete this transaction"): that warehouse did not have enough of the item on that date and time.
  1. Check the warehouse and the unit on the row.
  2. Check the date: goods received today can't be sold yesterday.
  3. If goods arrived but were never entered, enter the purchase first. If the count is wrong, correct it with a Stock Reconciliation.
- **"Valuation Rate Missing"**: Kordalo does not know what the item cost. Enter its purchase first, or type a **Valuation Rate** on the item.

## Date and closed period messages

- **"You are not authorized to add or update entries before ..."**: older entries are locked up to that date. Use a later date, or ask the person who may change locked entries.
- **"Period Closed"** ("Books have been closed till the period ending on ..."): that financial year is closed. Use a date in the open year, or talk to your accountant.
- **"... is not in any active Fiscal Year"**: the date is wrong (often the year), or that year has not been created. Check the date first; then see *Fiscal Year*.
- **"Due Date cannot be before ..."**: the payment due date is earlier than the bill's date. Change one of them.

## Money messages

- **"Credit Limit Crossed"**: with this bill the customer owes more than their limit. Take a payment first, make the bill smaller, or ask someone who may raise the limit.
- **"Allocated Amount cannot be greater than outstanding amount"**: you are putting more against an invoice than is still unpaid. Lower the amount; the rest can stay as an advance.
- **"Account ... is frozen"**: that account is locked. An Accounts Manager can open it again.
- **"Cannot overbill for the following Items"**: the bill is for more than was ordered or received. Correct the quantity or rate.
- **"Party Account ... currency ... and document currency ... should be same"**: the bill is in another currency than the customer's or supplier's account. See *Buying and Selling in Foreign Currency*.
- **"Exchange Rate Not Found"**: type the exchange rate on the document, or add it under **Currency Exchange**.

## Permission messages

- **"Not Permitted"**, **"No permission for ..."** or **"Insufficient Permission for ..."**: your user has no role that allows this. Ask the person with the System Manager role to add it (see *Adding Users and Roles*). If you are that person, tick the role on your own user, save, and reload the page.
- If you can open some records of a kind but not others, your user is probably limited to one company, warehouse or customer.

## Saving, cancelling and deleting

- **"... has been modified after you have opened it. Please refresh to get the latest document."**: someone else, or you in another tab, saved it in the meantime. Reload the page and make your change again.
- **"Not allowed to change ... after submission"**: a submitted document can't be edited. Cancel it, click **Amend** and correct the copy.
- **"Cannot delete or cancel because ... is linked with ..."**: another document was made from this one, for example a return of the invoice. Cancel that one first. A payment doesn't have to be cancelled: when you cancel the invoice it stays as an advance (see *Fixing Mistakes (Edit, Cancel, Amend, Delete)*).
- **"Session Expired"**: you were logged out after a long time. Log in again; what you had not saved is gone.

## The page does not load or looks odd

1. Reload the page.
2. Check your internet connection: open another website.
3. Log out and in again.
4. Try another browser. If it is still wrong, tell your Kordalo provider what you did, the exact message and the time.
