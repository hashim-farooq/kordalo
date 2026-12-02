---
title: Resetting a User's Password
summary: How an owner sets a new password for a staff member who forgot theirs, or sends them a reset link.
app: kordalo
roles_any: [System Manager]
keywords: [reset password, forgot password, staff password, change user password, password bhool gaya, locked out, new password]
---

# Resetting a User's Password

**Where:** Kordalo → **Setup** → **Users** (or type `User List` in the search bar) → open the user → **Password** menu at the top right.

## Setting a new password for someone

Use this when a staff member forgot their password and you want to give them a new one yourself.

1. Type `User List` in the search bar and open the person's user.
2. Click **Password** → **Change Password**.
3. Type the new password in **Set New Password**.
4. Keep **Logout From All Devices After Changing Password** ticked, so any old session is closed.
5. Click **Change Password**. A green "Password changed" message appears.
6. Give the new password to the person privately. Ask them to change it to their own (see *Changing Your Password and Profile*).

**Change Password** only appears for enabled users. If the user is disabled, tick **Enabled** and save first.

If you see **"Password requirements not met"**, the password is too weak. Use at least 8 characters with a number or special character, and not the person's name.

## Sending a reset link by email

1. Open the user.
2. Click **Password** → **Reset Password**.

A message says reset instructions have been sent. Kordalo emails the person a link to choose a new password; the link works for about 20 minutes. This only works if your site can send email and the user's email address is correct, and it does nothing for a disabled user. The person can also do this themselves from the **Forgot password?** link on the sign-in page.

If the email does not arrive, use **Change Password** above instead.

## If the owner forgot their own password

Use **Forgot password?** on the sign-in page. If the email does not arrive, another user with the System Manager role can set a new password for you as above. Otherwise contact Kordalo support; they can set a new password for the owner from the Kordalo admin panel.
