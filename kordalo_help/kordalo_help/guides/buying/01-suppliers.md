---
title: Suppliers
summary: How to add a supplier and see what you owe them.
app: kordalo
roles_any: [Purchase User, Purchase Manager, Accounts User, Accounts Manager]
keywords: [supplier, vendor, beopari, aarhti, party, new supplier, add supplier, creditor, supplier list, payable]
---

# Suppliers

**Where:** Kordalo → **Buying** (in the column of icons on the left) → **Supplier**, or type `Supplier List` in the search bar.

## Adding a supplier

1. Open the **Supplier** list.
2. Click **Add Supplier**. A quick-entry window opens.
3. Type the **Supplier Name**.
4. Set **Supplier Type**: **Company**, **Individual** or **Partnership**.
5. Optionally fill **Primary Contact Details** (**First Name**, **Email Id**, **Mobile Number**) and **Primary Address Details** (**Address Line 1**, **City**, **Country**). If you fill any one of **Address Line 1**, **City** or **Country**, the other two become required too; leave all three empty to skip the address.
6. Click **Save**. Or click **Edit Full Form** to fill in more.

**Supplier Name** and **Supplier Type** are the only required fields.

## Who can add suppliers

Adding a supplier on this screen needs the **Purchase Master Manager** role. The standard Kordalo logins (Owner, Accountant, Trader) do not include it, so you may not see **Add Supplier** or may get "Not permitted". Ask Kordalo support (or a user who manages roles) to add **Purchase Master Manager** to your user. See *Adding Users and Roles*.

In Trader Desk, the **Import Excel Workbook** button can also create suppliers in bulk from your workbook.

## Useful fields on the supplier form

- **Supplier Group** and **Country**.
- **Defaults** section: **Billing Currency**, **Price List**, **Payment Terms Template**.
- **Address & Contact** tab: address, phone and email (after the first save).
- **Accounting** tab → **Per-Company Accounts**: only needed if this supplier should post to a special payable account.

## Seeing what you owe a supplier

Open the supplier, then click **View** at the top:

- **Accounts Payable**: the supplier's unpaid bills and how old they are.
- **Accounting Ledger**: the full khata (General Ledger) for the supplier.

In Trader Desk, the **Suppliers & Customers** tab → **Suppliers** shows every supplier's balance on one screen.

## Supplier-wise stock in Trader Desk

If **Track stock separately for each supplier** is on in Trader Desk, Kordalo creates a warehouse for each supplier the first time you buy from them. The warehouse is named after the supplier and sits under **Supplier Stock**. Do not delete or rename these warehouses.
