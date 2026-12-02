---
title: Adding Users and Roles
summary: How to give staff their own login, which roles to tick for an owner, accountant, trader or cashier, and how to limit a user to one company.
app: kordalo
roles_any: [System Manager]
keywords: [user, new user, add user, staff login, roles, permissions, cashier, accountant, trader, owner, access, ijazat, disable user, limit company]
---

# Adding Users and Roles

**Where:** Kordalo → **Setup** → **Users** → **Add User**, or type `User List` in the search bar. Only a **System Manager** (for example the owner) can add users.

## Each person gets their own login

Give every person who uses Kordalo their own user. Do not share logins: Kordalo records who made each entry, and you can switch off one person's access without affecting others.

## Adding a user

1. Type `User List` in the search bar and open it.
2. Click **Add User**. A small window opens. Click **Edit Full Form** in it to see all the fields.
3. Fill **Email** and **First Name** (both mandatory), and **Last Name** if you like.
4. If you will give the person a password yourself, untick **Send Welcome Email**. If you leave it ticked, the person gets an email with a link to set their own password (only if your site can send email).
5. Click **Save**.
6. Open the **Roles & Permissions** tab and tick the roles for this person (see below). Without roles the person can log in but sees almost nothing.
7. Click **Save** again.
8. Set a password: click **Password** (top right) → **Change Password**, type it in **Set New Password**, and click **Change Password**. Give the password to the person privately. A weak password is refused with "Password requirements not met"; use at least 8 characters with a number or special character.

Kordalo support can also create users for you from the Kordalo admin panel, using the presets below.

## Which roles to tick (presets)

Kordalo support uses four presets. You can tick the same roles yourself:

| Preset | For | Roles |
|---|---|---|
| **Owner** | Everything, including users and settings | System Manager, Accounts Manager, Accounts User, Sales Manager, Sales User, Purchase Manager, Purchase User, Stock Manager, Stock User, Item Manager, Report Manager, Sales Master Manager, Purchase Master Manager, HR User |
| **Accountant** | Companies, accounts, buying, selling, stock and reports | Accounts Manager, Accounts User, Auditor, Sales Manager, Sales User, Purchase Manager, Purchase User, Stock Manager, Stock User, Item Manager, Report Manager, Sales Master Manager, Purchase Master Manager, HR User |
| **Trader** | Trader Desk: buying, selling, payments, stock | Accounts User, Sales User, Purchase User, Stock User, HR User |
| **Cashier** | Point of Sale: open the till, sell, close and count cash | Sales User, Stock User |

Notes:

- **Trader Desk** needs **Accounts User** (or Accounts Manager). Changing Trader Desk settings and importing the Excel workbook needs **Accounts Manager**.
- Only **System Manager** can add users and change roles. Give it only to the owner.
- **Cashiers:** on sites created with Point of Sale, the **Sales User** role can open and close the till and make its sales. Users Kordalo support creates with the Cashier preset are also added to the POS Profile; a cashier you add yourself must be added to the POS Profile's **Applicable for Users** table by hand (see *POS Profile*). If a cashier sees "Insufficient Permission for POS Profile", see *Opening the Till*.
- **Purchase Master Manager** (add suppliers) and **Sales Master Manager** (selling prices) are in the Owner and Accountant presets only; **HR User** (employees, daily wages) is in Owner, Accountant and Trader.
- **Stock Manager** is needed for Stock Reconciliation (stock counts and opening stock). The Trader and Cashier presets do not have it.
- **Item Manager** is needed to add items, warehouses and units. The Trader and Cashier presets do not have it.

## Limiting a user to one company

If you have more than one company and a user should only see one:

1. Open the user.
2. Click **Permissions** (top right) → **Set User Permissions**. This opens the list of that user's permissions.
3. Click **Add User Permission**.
4. **User**: the user. **Allow**: `Company`. **For Value**: the company they may use. Leave **Apply To All Document Types** ticked.
5. Save.

The user now only sees records of that company. Only a System Manager can do this. The user may need to log out and in again to see the change.

## Switching off a user

When someone leaves, open their user and untick **Enabled**, then save. They can no longer log in (they see "User disabled or missing"), but their past entries stay. Do not delete users who have made entries. To let them back in, tick **Enabled** again and save.
