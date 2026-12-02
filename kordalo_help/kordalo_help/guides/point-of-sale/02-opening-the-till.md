---
title: Opening the Till (POS Opening Entry)
summary: How a cashier opens the till at the start of the day with the opening cash, and which roles are needed.
app: kordalo
roles_any: [Sales User, Sales Manager, Accounts User, Accounts Manager]
keywords: [open till, opening entry, pos opening, start of day, opening cash, galla, cash drawer, float, shift start, cashier]
---

# Opening the Till (POS Opening Entry)

**Where:** Kordalo → **Selling** → **POS** → **POS** (the Point of Sale screen). Opening entries are listed under **Selling** → **POS** → **POS Opening Entry**.

## Opening the till at the start of the day

1. Open **Selling** → **POS** → **POS**.
2. If no till is open for you, a **Create POS Opening Entry** window appears.
3. Check the **Company**.
4. Choose the **POS Profile** (your till).
5. **Opening Balance Details** fills in one row for each payment method of that till. In **Opening Amount**, type the cash already in the drawer (for example the change float, Rs 2,000). Leave 0 for other methods.
6. Click **Submit**.

The Point of Sale screen opens and you can start selling.

## Already open?

If you already opened a till and did not close it, the Point of Sale screen opens straight away with that same opening entry. You only open once per shift. Close it at the end of the shift (see *Closing the Till*).

If the screen says the opening entry is outdated or was cancelled, close the old one first, then open a new one.

## Roles needed

To open and close the till, the user needs the **Sales Manager** (or System Manager) role, because only those roles can create POS Opening Entries and POS Closing Entries. To make sales at the till, the user also needs permission to create Sales Invoices (**Accounts User** role). If a cashier gets a "Not permitted" message when opening or selling, ask the owner to check the cashier's roles.

The cashier must also be listed in the POS Profile's **Applicable for Users** table.
