---
title: Customers
summary: How to add a customer, set up a walk-in (counter) customer, and find a customer's balance and ledger.
app: kordalo
roles_any: [Sales User, Sales Manager, Accounts User, Accounts Manager]
keywords: [customer, gahak, khareedar, party, new customer, add customer, walk-in, cash customer, debtor, customer list, phone number]
---

# Customers

**Where:** Kordalo → **Selling** (in the column of icons on the left) → **Customer**, or type `Customer List` in the search bar.

## Adding a customer

1. Open the **Customer** list.
2. Click **Add Customer**. A small quick-entry window opens.
3. Type the **Customer Name** (the shop or person's name).
4. Set **Customer Type**: **Company** (a business), **Individual** (a person) or **Partnership**.
5. Optionally fill **Primary Contact Details** (**First Name**, **Email Id**, **Mobile Number**) and **Primary Address Details** (**Address Line 1**, **City**, **Country**). If you fill any one of **Address Line 1**, **City** or **Country**, the other two become required too; leave all three empty to skip the address.
6. Click **Save**. To fill in more details (tax number, credit limit), click **Edit Full Form** instead.

**Customer Name** and **Customer Type** are the only required fields.

To add customers you need the **Sales User** role. If you do not see **Add Customer**, ask the owner to check your roles.

Tip: if two customers have the same name, add the area or city to tell them apart, for example "Ali Traders (Jodia Bazar)".

## Useful fields on the customer form

- **Customer Group** and **Territory**: optional grouping for reports.
- **Defaults** section: **Billing Currency** and **Price List**. Leave empty to use the company's normal ones.
- **Address & Contact** tab: add the address, phone number and email (available after the first save).
- **Tax** tab: **Tax ID** (for example NTN).
- **Settings** tab: **Disabled** hides the customer from new invoices.
- **Accounting** tab: **Credit & Overdue Limits** to stop selling on credit above a limit.

## Walk-in (counter) customer

For cash sales to people you do not record by name, create one customer such as "Walk-in Customer" or "Cash Customer" with **Customer Type** **Individual**.

- In **Trader Desk**, set it as **Walk-in customer** on the **Setup** tab, so Quick Sale uses it by default.
- In **Point of Sale**, it can be set as the **Customer** on the POS Profile.

## Seeing what a customer owes

Open the customer, then click **View** at the top:

- **Accounts Receivable**: the customer's unpaid invoices and how old they are.
- **Accounting Ledger**: the full khata (General Ledger) for the customer, with every invoice and payment.

In Trader Desk, the **Suppliers & Customers** tab → **Customers (Debtors)** shows every customer's balance on one screen.

## Creating documents from the customer

On a saved customer, the **Create** menu at the top has **Quotation**, **Sales Order** and **Payment Entry** (and a few others), with this customer already filled in.

To start a Sales Invoice for the customer, open the **Connections** tab on the customer and click **+** next to **Sales Invoice**. The **Connections** tab also lists all the customer's invoices and payments.
