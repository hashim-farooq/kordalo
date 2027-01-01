---
title: Sales Tax (GST) on Invoices
summary: How to set up a tax template, charge tax on sales and purchases, use prices that already include tax, and see how much tax you owe.
app: kordalo
on_request: true
roles_any: [Accounts Manager, Accounts User]
keywords: [tax, gst, sales tax, vat, ntn, strn, tax template, tax rate, inclusive tax, tax included, exempt, zero rated, withholding, wht, tax return, tax report]
---

# Sales Tax (GST) on Invoices

**Where:** Kordalo → **Accounts** (in the column of icons on the left) → **Taxes** → **Sales Tax Template** or **Purchase Tax Template**.

This guide shows where tax goes in Kordalo. Which rate applies to you, and what you must file, is a question for your accountant or tax adviser.

## Setting up a tax template

A template holds the tax lines, so staff don't type them each time. Needs the **Accounts Manager** role.

1. Open **Sales Tax Template** and click the **Add** button.
2. Type a **Title**, for example "GST", and check the **Company**.
3. Add a row: **Type** = **On Net Total**, choose the tax account in **Account Head**, and type the **Tax Rate**.
4. Tick **Default** if every new sale should use it.
5. Click **Save**.

Do the same under **Purchase Tax Template** for tax on purchases. Check the rate on a template that came with your site before you use it.

## Charging tax on a sale

On the **Sales Invoice**, choose the template in **Sales Taxes and Charges Template**. The rows appear in the taxes table and **Grand Total** includes them. For no tax, clear the template and delete the rows.

## Prices that already include tax

If your shelf price already includes the tax, open the tax row and tick **Is this Tax included in Basic Rate?**. Kordalo then takes the tax out of the price instead of adding it on top.

## Items with another rate

1. Open **Taxes** → **Item Tax Template**, add one with the other rate (or 0) for the tax account, and save.
2. Open the item → **Tax** tab and add that template in **Taxes**.

## How much tax do I owe?

1. Open **Accounts** → **Reports** → **General Ledger**.
2. Choose the tax account in **Account** and the period in **From Date** and **To Date**.
3. Credits are tax you charged customers; debits are tax you paid suppliers. The closing balance is the difference.

For a line per invoice with its tax, type `Sales Register` or `Purchase Register` in the search bar.
