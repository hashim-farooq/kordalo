---
title: Fiscal Year
summary: What the fiscal year is in Kordalo, how the next year is created, and how to add one by hand.
app: kordalo
roles_any: [Accounts Manager]
keywords: [fiscal year, financial year, accounting year, saal, july to june, new year, year end, closing, maali saal, not permitted, system manager]
---

# Fiscal Year

**Where:** Kordalo → **Accounts** (in the column of icons on the left) → **Setup** → **Fiscal Year**, or type `Fiscal Year List` in the search bar.

## What the fiscal year is

The fiscal year is your accounting year, for example 1 July 2026 to 30 June 2027 (common in Pakistan) or 1 January to 31 December. Reports such as Profit and Loss and Balance Sheet use it, and every entry's date must fall inside a fiscal year.

Your first fiscal year was created when your site was set up, starting in the month you chose.

## Next year is created automatically

About three days before the current fiscal year ends, Kordalo creates the next one by itself, with the same length and the same companies. You do not need to do anything. If you need to enter next year's dates earlier than that (for example a post-dated cheque), add the next year by hand as below.

## Adding a fiscal year by hand

Only a **System Manager** can add a fiscal year. The Owner preset has it; the Accountant preset does not, so an accountant must ask the owner. Others see "Not permitted".

You may need this to enter older records from before your first fiscal year, or next year's dates before Kordalo creates the year.

1. Open the **Fiscal Year** list and click **Add Fiscal Year**.
2. **Year Name**: for example `2025-2026`.
3. **Year Start Date** and **Year End Date**: for example 01-07-2025 and 30-06-2026.
4. Leave **Companies** empty to use it for all companies, or add rows to limit it to some companies.
5. Click **Save**.

The year must be exactly one year long: the end date is one day before the same date next year (otherwise "Fiscal Year End Date should be one year after Fiscal Year Start Date"). For a shorter or longer first year, tick **Is Short/Long Year**.

Fiscal years must not overlap. If Kordalo says "Year start date or end date is overlapping with ...", check the existing years and choose dates right before or after them.

## Common problem

If you see a message such as "Posting Date 15-06-2025 is not in any active Fiscal Year", either the date is wrong (check the year) or the fiscal year for that date does not exist, is **Disabled**, or lists other companies in its **Companies** table but not yours. Add it, enable it, or add your company as a row, as above.
