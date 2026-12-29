# Trader Desk

A one-page desk for small traders on top of Kordalo: quick purchases and sales, supplier and customer
balances, supplier-wise stock and profit, expenses and owner drawings, and daily wages with advances.

Everything it records is a normal Kordalo document (Purchase Invoice, Sales Invoice, Payment Entry,
Journal Entry, Stock Reconciliation), so the standard reports and the general ledger stay correct.

The exception is the **Stock Register** page (`stock_register.py`, `production.py`): a quantity-only daily
stock count with roasting and packing sheets, which replaces a trader's Excel workbook and can import it
(`stock_count_import.py`). It keeps its own records and never posts to the stock ledger or the accounts.

It lives in this repository as a separate Frappe app so that the weekly upstream regeneration of
`kordalo/` never touches it.
