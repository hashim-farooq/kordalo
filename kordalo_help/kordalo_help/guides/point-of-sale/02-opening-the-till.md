---
title: Opening the Till (POS Opening Entry)
summary: How a cashier opens the till at the start of the day with the opening cash, and which roles are needed.
app: kordalo
roles_any: [Sales User, Sales Manager, Accounts User, Accounts Manager]
keywords: [open till, opening entry, pos opening, start of day, opening cash, galla, cash drawer, float, shift start, cashier]
---

# Opening the Till (POS Opening Entry)

**Where:** Kordalo → **Selling** (in the column of icons on the left) → **POS** → **POS** (the Point of Sale screen). Opening entries are listed in `POS Opening Entry List` (type it in the search bar).

## Opening the till at the start of the day

1. Open **Selling** → **POS** → **POS**.
2. If no till is open for you, a **Create POS Opening Entry** window appears.
3. Check the **Company**.
4. Choose the **POS Profile** (your till). If the list is empty, you are not listed on any till of this company. Ask the owner to add you (see *POS Profile (Till Setup)*).
5. **Opening Balance Details** fills in one row for each payment method of that till. In **Opening Amount**, type the cash already in the drawer (for example the change float, Rs 2,000). Leave 0 for other methods.
6. Click **Submit**.

The Point of Sale screen opens and you can start selling.

## Already open?

If you already opened a till and did not close it, the Point of Sale screen opens straight away with that same opening entry. You only open once per shift. Close it at the end of the shift (see *Closing the Till*).

If you see **Outdated POS Opening Entry** ("The current POS opening entry is outdated. Please close it and create a new one."), the till was opened on an earlier day and never closed. Close it now (see *Closing the Till*), then open the Point of Sale screen again to start a new opening entry.

## Roles needed

A cashier needs the **Sales User** role. On sites created with Point of Sale, Sales Users can open and close the till and make its sales invoices; the **Cashier** user preset is meant for this. Sales Managers and System Managers can also open and close the till. The **Accounts User** role alone cannot.

The cashier must also be listed in the POS Profile's **Applicable for Users** table (or the till must have no users listed).

If a cashier sees **"Insufficient Permission for POS Profile"** when choosing the till, the cashier's login cannot read the till setup. Ask Kordalo support to fix it. Until then, the owner can also give the cashier the **Accounts User** role (this also lets them see accounting entries).

## Common messages when opening the till

- **"… is open. Close the POS or cancel the existing POS Opening Entry to create a new POS Opening Entry."**: someone else already has this till open. Only one person can use a till at a time. Ask them to close it, or use a different POS Profile.
- **"Cashier is currently assigned to another POS."**: you already have another till open. Close that one first.
- **"Please set default Cash or Bank account in Mode of Payment …"**: a payment method of this till has no account for your company. An Accounts Manager must fix it (see *POS Profile (Till Setup)*).
- **"Please add Mode of payments and opening balance details."**: the **Opening Balance Details** table is empty. Choose the **POS Profile** again so the rows fill in.
