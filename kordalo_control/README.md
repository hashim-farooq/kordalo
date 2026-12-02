# Kordalo Control

The admin panel for running Kordalo for many clients, installed only on the admin site
(e.g. `admin.kordalo.com`). Each client business gets its own site (own database, own users) at
`<name>.kordalo.com`.

From **Clients** (`/app/client-site`) you can:

- create a client site: the site is created, the setup wizard is completed for the client's company
  (country, currency, fiscal year), Trader Desk and a Point of Sale profile are set up, and the
  client's first user (the owner) is created with the password you choose;
- add users to a client site with a role preset (Owner, Accountant, Trader, Cashier), reset their
  passwords and disable them;
- see each client's companies, users and last activity, suspend and resume a site.

Sites are created by the `provisioner` service (see `deploy/compose.yaml`), the only container
that holds the database root password. User changes run
`python -m kordalo_control.run_remote <client> <function>` against the client site. Caddy issues
HTTPS certificates on demand for any domain that `kordalo_control.api.tls_allowed` confirms is a
site on this server.
