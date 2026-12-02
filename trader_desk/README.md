# Trader Desk

A one-page desk for small traders on top of Kordalo: quick purchases and sales, supplier and customer
balances, supplier-wise stock and profit, expenses and owner drawings, and daily wages with advances.

Everything it records is a normal Kordalo document (Purchase Invoice, Sales Invoice, Payment Entry,
Journal Entry, Stock Reconciliation), so the standard reports and the general ledger stay correct.

It lives in this repository as a separate Frappe app so that the weekly upstream regeneration of
`kordalo/` never touches it.
