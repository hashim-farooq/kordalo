---
title: Adding Users and Roles
summary: How to give staff their own login, which roles to tick for an owner, accountant, trader or cashier, and how to limit a user to one company.
app: kordalo
roles_any: [System Manager]
keywords: [user, new user, add user, staff login, roles, permissions, cashier, accountant, trader, owner, access, ijazat, disable user, limit company]
---

# Adding Users and Roles

**Where:** Type `User List` in the search bar → **Add User**. Only a **System Manager** (for example the owner) can add users.

## Each person gets their own login

Give every person who uses Kordalo their own user. Do not share logins: Kordalo records who made each entry, and you can switch off one person's access without affecting others.

## Adding a user

1. Type `User List` in the search bar and open it.
2. Click **Add User**.
3. Fill **Email** and **First Name** (and **Last Name** if you like). Then click **Edit Full Form** if the quick window opens.
4. Save.
5. Open the **Roles & Permissions** tab and tick the roles for this person (see below).
6. Save again.
7. Set a password: click **Password** → **Change Password**, type it in **Set New Password**, and click **Change Password**. Give the password to the person privately.

If **Send Welcome Email** was ticked and your site can send email, the person also gets an email with a link to set their own password.

Kordalo support can also create users for you from the Kordalo admin panel, using the presets below.

## Which roles to tick (presets)

Kordalo support uses four presets. You can tick the same roles yourself:

| Preset | For | Roles |
|---|---|---|
| **Owner** | Everything, including users and settings | System Manager, Accounts Manager, Accounts User, Sales Manager, Sales User, Purchase Manager, Purchase User, Stock Manager, Stock User, Item Manager, Report Manager |
| **Accountant** | Companies, accounts, buying, selling, stock and reports | Accounts Manager, Accounts User, Auditor, Sales Manager, Sales User, Purchase Manager, Purchase User, Stock Manager, Stock User, Item Manager, Report Manager |
| **Trader** | Trader Desk: buying, selling, payments, stock | Accounts User, Sales User, Purchase User, Stock User |
| **Cashier** | Point of Sale: open the till, sell, close and count cash | Sales User, Stock User |

Notes:

- **Trader Desk** needs **Accounts User** (or Accounts Manager). Changing Trader Desk settings and importing the Excel workbook needs **Accounts Manager**.
- Only **System Manager** can add users and change roles. Give it only to the owner.
- Opening and closing the till (POS Opening and Closing Entries) needs **Sales Manager**, and making the sale itself needs permission to create Sales Invoices (**Accounts User**). The Cashier preset has only Sales User; if a cashier sees "Not permitted" at the till, add the missing role or let a manager open and close the till.

## Limiting a user to one company

If you have more than one company and a user should only see one:

1. Open the user.
2. Click **Permissions** → **Set User Permissions**.
3. Click **Add User Permission**.
4. **User**: the user. **Allow**: `Company`. **For Value**: the company they may use.
5. Save.

The user now only sees records of that company.

## Switching off a user

When someone leaves, open their user and untick **Enabled**, then save. They can no longer log in, but their past entries stay. Do not delete users who have made entries.
