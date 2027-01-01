---
title: Sending Email from Kordalo
summary: How to connect an email address so Kordalo can send invoices, reminders, reports and password links, and what to check when emails don't arrive.
app: kordalo
on_request: true
roles_any: [System Manager]
keywords: [email, gmail, smtp, send invoice by email, email account, email not received, email not sent, reminder, app password, outgoing, email digest, scheduled report, daily report email]
---

# Sending Email from Kordalo

**Where:** Kordalo → **Setup** (in the column of icons on the left) → **Email** → **Email Account**. Only a **System Manager** can set it up.

## Connecting an address

1. Open **Email Account** and click **Add Email Account**.
2. Type the **Email Address** and an **Email Account Name**.
3. Choose the **Service**, for example **GMail**. The server settings are then filled in for you.
4. Type the **Password**. Gmail does not accept your normal password here: make an **app password** in your Google account's security settings (it needs 2-step verification) and use that.
5. Tick **Enable Outgoing**, and **Default Outgoing** on the **Outgoing** tab.
6. Leave **Enable Incoming** off unless you want received emails to come into Kordalo.
7. Click **Save**. If the details are wrong, Kordalo says so now.

## Sending a document

1. Open the document and choose **⋯** → **Email**.
2. Check the address and the message. The document is attached as a PDF when **Attach Document Print** is ticked.
3. Click **Send**.

The customer's address comes from their contact, so add it there once.

## A report by email every day or week

1. Open the report and set the filters.
2. Choose **⋯** → **Setup Auto Email**. This needs the **Report Manager** or **System Manager** role.
3. Type who gets it in **Email To**, and choose the **Frequency** and **Format**.
4. Click **Save**.

## When emails don't arrive

1. Ask the person to look in their spam folder, and check the address.
2. Type `Email Queue List` in the search bar. **Sent** means it left Kordalo. **Error** means it did not: open it to read why.
3. Most often the password has changed: type a new one in the **Email Account** and save.
