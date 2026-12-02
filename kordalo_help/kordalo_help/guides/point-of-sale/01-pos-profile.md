---
title: POS Profile (Till Setup)
summary: What a POS Profile is, what Kordalo sets up for you, and how to add cashiers, payment methods, a default customer and the warehouse.
app: kordalo
roles_any: [Accounts Manager, Sales Manager]
keywords: [pos profile, point of sale, till, counter, cashier setup, payment methods, cash, card, jazzcash, easypaisa, default customer, walk-in, warehouse]
---

# POS Profile (Till Setup)

**Where:** Kordalo → **Selling** → **POS** → **POS Profile**.

## What a POS Profile is

A POS Profile is the setup for a till (sales counter). It says which company, which warehouse the goods come from, which payment methods the cashier can take, and which users can use it. Every sale made at the till uses these settings.

If you asked for Point of Sale when your site was created, Kordalo already made one, named `<your company> POS`. It takes **Cash**, takes goods from **Stores**, and uses the **Standard Selling** price list.

Only an **Accounts Manager** (or System Manager) can create or change a POS Profile.

## Main fields

- **Company**: the company the till sells for.
- **Customer**: the customer filled in on every new sale, for example your "Walk-in Customer". Leave empty if the cashier should choose each time.
- **Warehouse**: where the goods are taken from (for example **Stores**).
- **Accounting** tab:
  - **Payment Methods**: the ways customers can pay (for example **Cash**, or a bank/card method). Tick **Default** on the one used most.
  - **Price List**: the prices used at the till (usually **Standard Selling**).
  - **Write Off Limit**: small leftover amounts (up to this limit) can be written off, so the cashier does not have to collect a few paisa.
- **POS Configurations** tab:
  - **Allow User to Edit Rate** and **Allow User to Edit Discount**: tick these only if cashiers may change prices or give item discounts.
  - **Hide Unavailable Items**: hide items with no stock.
  - **Print Receipt on Order Complete**: open the print window after each sale.
  - **Applicable for Users**: the users (cashiers) allowed to use this profile.

## Adding a cashier to the till

1. Open the POS Profile.
2. In **POS Configurations** → **Applicable for Users**, add a row and choose the **User**.
3. Tick **Default** if this is the cashier's usual till.
4. Save.

Users that Kordalo support creates with the Sales User role (for example the Cashier preset) are added to the active POS Profiles automatically.

## Adding a payment method (for example bank transfer)

1. A **Mode of Payment** must exist for it, linked to the company's bank account. Ask your accountant if it is not there (type `Mode of Payment List` in the search bar).
2. In the POS Profile → **Accounting** tab → **Payment Methods**, add a row with that **Mode of Payment**.
3. Save.
