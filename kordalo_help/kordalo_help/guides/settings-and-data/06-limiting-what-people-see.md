---
title: Limiting What Each Person Can See or Do
summary: The difference between roles and user permissions, how to keep someone to one company, warehouse or customer group, and how to find out why someone can't do something.
app: kordalo
on_request: true
roles_any: [System Manager]
keywords: [permission, permissions, user permission, role permission, restrict, limit, hide, profit hide, one warehouse, one branch, one company, can't see, not permitted, access, staff should not see, ijazat, custom role, approval, authorization rule]
---

# Limiting What Each Person Can See or Do

**Where:** Kordalo → **Setup** (in the column of icons on the left) → **Access** → **User Permissions** or **Role Permissions**. Roles are ticked on the user itself. Only a **System Manager** can change any of this.

## Two different controls

- **Roles** decide which kinds of records a person can open, make, submit or cancel. Example: without an accounts role nobody sees balances or the Profit and Loss report.
- **User permissions** decide which of those records. Example: only Company A, or only the Lahore warehouse.

Start with roles: give the fewest that let the person do the job (see *Adding Users and Roles*).

## Keeping someone to one company, warehouse or group

1. Open **User Permissions** and click **Add User Permission**.
2. Choose the **User**.
3. In **Allow**, choose the kind of limit, for example **Company**, **Warehouse**, **Customer Group** or **Price List**.
4. In **For Value**, choose the one they may use. Tick **Is Default** to have it filled in for them.
5. Leave **Apply To All Document Types** ticked and click **Save**.

To allow two warehouses, add a second user permission. The person may have to reload the page to see the change.

## Staff should not see profit or cost

Don't give them **Accounts User**, **Accounts Manager** or **Auditor**. A person with only **Sales User** or **Stock User** can't open the accounts or the Profit and Loss report.

That does not hide what each item costs. They can still see:

- **Valuation Rate** (the cost) and **Gross Profit** when they open an item row of a **Quotation** or **Sales Order**.
- **Valuation Rate** and **Last Purchase Rate** on the **Item**, and **Incoming Rate** on an item row of a **Delivery Note**.
- With **Stock User**: what stock is worth, in reports such as **Stock Balance**.

Someone who only sells at the till doesn't need to open any of these, but can if they look for them.

## Hiding cost and profit on the forms

A **System Manager** can hide these fields. It hides them from everybody, the owner too:

1. Type `Customize Form` in the search bar.
2. In **Enter Form Type** choose `Quotation Item`.
3. In the **Fields** table open the row **Valuation Rate**, tick **Hidden**, and do the same for **Gross Profit**.
4. Click **Update**.
5. Repeat for `Sales Order Item` (the same two), `Item` (**Valuation Rate** and **Last Purchase Rate**) and `Delivery Note Item` (**Incoming Rate**).

This only takes them off the form. Stock reports still show the cost, and somebody who knows Kordalo well can still find it. If the cost must stay secret, don't give that person **Sales User** or **Stock User**.

## Changing what a role may do

1. Open **Role Permissions** and choose the **Document Type**, for example Sales Invoice.
2. Each row is a role, with ticks such as **Read**, **Write**, **Create**, **Submit**, **Cancel** and **Print**.
3. Tick or untick. It is saved at once and applies to everybody with that role.

Be careful: once you change a document type here, later updates to its standard permissions don't reach you. **Restore Original Permissions** puts the standard ones back.

## Approval above an amount

An **Authorization Rule** (in the same section) says that documents above an amount, or with more than a certain discount, can only be submitted by a certain role or user.

## Someone says "I can't"

1. Ask for the exact message, or a picture of it.
2. Open their user and look at the **Roles & Permissions** tab: is the role for that job ticked?
3. Look for their user permissions: does one limit them to another company or warehouse?
4. Is **Enabled** ticked?
5. After a change, ask them to log out and in again.

They can also ask the Help assistant "why can't I ...?": it checks their own roles.
