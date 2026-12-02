---
title: Adding a Company
summary: How a chartered accountant or owner adds another company to the same Kordalo site, and what to set up after.
app: kordalo
roles_any: [Accounts Manager, System Manager]
keywords: [new company, add company, second company, another business, client company, ca, chartered accountant, multi company, nayi company, abbreviation]
---

# Adding a Company

**Where:** Type `Company List` in the search bar → **Add Company**.

## Before you add a company

A new company on the same site shares the same users, items, customers and suppliers lists, but has its own accounts, warehouses, invoices and reports. Use this for a second business owned by the same people, or for a CA who keeps books for several businesses on one site.

Only users with the **Accounts Manager** or **System Manager** role can add a company.

## Adding the company

1. Type `Company List` in the search bar and open it.
2. Click **Add Company**.
3. Fill in:
   - **Company**: the full name, for example "Al-Noor Dry Fruits".
   - **Abbr**: a short code (2-5 letters), for example `AND`. It is added to every account and warehouse name, so keep it short. It cannot easily be changed later.
   - **Default Currency**: for example **PKR**.
   - **Country**: for example **Pakistan**.
4. Open the **Accounts** tab. Set **Create Chart Of Accounts Based On** to **Standard Template** and **Chart Of Accounts Template** to **Standard** (the same layout as your first company). Or choose **Existing Company** and pick a company to copy its chart.
5. Save.

Kordalo creates the company's chart of accounts, its warehouses (**All Warehouses**, **Stores**, **Work In Progress**, **Finished Goods**, **Goods In Transit**) and default accounts. Leave **Enable Perpetual Inventory** ticked so stock movements post to the accounts.

## After adding the company

1. **Fiscal year:** a fiscal year with no companies listed is shared by all companies, so the new company can use it. Check in `Fiscal Year List`.
2. **Default accounts:** open the company → **Accounts** tab and check **Default Cash Account**, **Default Receivable Account** and **Default Payable Account** are filled.
3. **Bank account:** add one under **Bank Accounts** in the chart of accounts if needed (see *Chart of Accounts*).
4. **Trader Desk:** switch the **Company** box in Trader Desk to the new company and fill its **Setup** tab. Each company has its own Trader Desk settings.
5. **Point of Sale:** a till for the new company needs its own **POS Profile** (see *POS Profile*).
6. **Users:** decide who may see this company (see *Adding Users and Roles*).

## Working in the new company

Change your default company in user menu → **Settings** → **Session Defaults** (see *Switching Company*), or change the **Company** field on each form and report.
