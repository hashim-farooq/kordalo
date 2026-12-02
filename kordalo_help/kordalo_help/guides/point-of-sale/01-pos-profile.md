---
title: POS Profile (Till Setup)
summary: What a POS Profile is, what Kordalo sets up for you, and how to add cashiers, payment methods, a default customer and the warehouse.
app: kordalo
roles_any: [Accounts Manager, Sales Manager]
keywords: [pos profile, point of sale, till, counter, cashier setup, payment methods, cash, card, jazzcash, easypaisa, default customer, walk-in, warehouse]
---

# POS Profile (Till Setup)

**Where:** Kordalo → **Selling** (in the column of icons on the left) → **POS** → **POS Profile**, or type `POS Profile List` in the search bar.

## What a POS Profile is

A POS Profile is the setup for a till (sales counter). It says which company, which warehouse the goods come from, which payment methods the cashier can take, and which users can use it. Every sale made at the till uses these settings.

If you asked for Point of Sale when your site was created, Kordalo already made one, named `<your company> POS`. It takes **Cash**, takes goods from **Stores**, and uses the **Standard Selling** price list. It has no default customer, so the cashier picks one on every sale until you set one (see **Customer** below).

Only users with the **Accounts Manager** role (the Owner and Accountant logins have it) can create or change a POS Profile.

## Main fields

- **Company**: the company the till sells for (required).
- **Customer**: the customer filled in on every new sale, for example your "Walk-in Customer". Leave empty if the cashier should choose each time.
- **Warehouse**: where the goods are taken from (for example **Stores**). Required.
- **Accounting** tab:
  - **Payment Methods**: the ways customers can pay (for example **Cash**, or a bank/card method). At least one row is required. Tick **Default** on the one used most.
  - **Set Grand Total to Default Payment Method**: fills the full bill amount into the default method at checkout, so the cashier only clicks **Complete Order** for exact payments.
  - **Price List**: the prices used at the till (usually **Standard Selling**).
  - **Write Off Limit**: small leftover amounts (up to this limit) can be written off, so the cashier does not have to collect a few paisa. **Write Off Account**, **Write Off Cost Center** and **Write Off Limit** are required.
- **POS Configurations** tab:
  - **Allow User to Edit Rate** and **Allow User to Edit Discount**: tick these only if cashiers may change prices or give item discounts.
  - **Hide Unavailable Items**: hide items with no stock.
  - **Print Receipt on Order Complete**: open the print window after each sale.
  - **Applicable for Users**: the users (cashiers) allowed to use this profile.

## Letting customers pay part now

Tick **Allow Partial Payment** if cashiers may take part payment and leave the rest on the customer's account. Without it, every till sale must be paid in full.

## Adding a cashier to the till

1. Open the POS Profile.
2. In **POS Configurations** → **Applicable for Users**, add a row and choose the **User**.
3. Tick **Default** if this is the cashier's usual till.
4. Save.

Users that Kordalo support creates with the Sales User role (for example the Cashier preset) are added to the active POS Profiles automatically. Users you create yourself must be added by hand.

When a till has users listed, a cashier sees only the tills they are listed on. A till with no users listed is offered only to cashiers who are not listed on any till.

The cashier also needs the right roles to run the till. See *Opening the Till*.

## Adding a payment method (for example bank transfer)

1. A **Mode of Payment** must exist for it (type `Mode of Payment List` in the search bar). Open it and, in its **Accounts** table, add a row with your **Company** and the **Default Account** (the bank or cash account the money goes into). Save. Only an Accounts Manager can do this.
2. In the POS Profile → **Accounting** tab → **Payment Methods**, add a row with that **Mode of Payment**.
3. Save.

If the Mode of Payment has no account for your company, opening the till fails with **"Please set default Cash or Bank account in Mode of Payment …"**. Fix it as in step 1.
