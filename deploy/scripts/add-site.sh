#!/usr/bin/env bash
# Adds a new customer: a separate Kordalo site (own database) on its own domain.
# Usage: bash scripts/add-site.sh acme.kordalo.com [--shared-admin-password]
#   --shared-admin-password  use ADMIN_PASSWORD from .env for the new site's Administrator and do
#                            not print it (used by the "New client site" GitHub workflow, whose logs
#                            are public). Without it a fresh password is generated and printed.
# Point the domain's DNS A record at this server BEFORE running.
source "$(dirname "$0")/lib.sh"
load_env
DOMAIN="${1:?usage: add-site.sh <domain> [--shared-admin-password]}"
SHARED="${2:-}"

if ! [[ "$DOMAIN" =~ ^[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)+$ ]]; then
  echo "Not a valid domain: $DOMAIN" >&2; exit 1
fi
if list_sites | grep -x "$DOMAIN" >/dev/null; then echo "$DOMAIN already exists" >&2; exit 1; fi

if [ "$SHARED" = "--shared-admin-password" ]; then PASS="$ADMIN_PASSWORD"; else PASS="$(gen_secret 20)"; fi
bench new-site "$DOMAIN" \
  --mariadb-user-host-login-scope='%' \
  --admin-password "$PASS" \
  --db-root-username root --db-root-password "$DB_ROOT_PASSWORD" \
  --install-app kordalo \
  --install-app trader_desk \
  --install-app kordalo_help
bench --site "$DOMAIN" set-config host_name "https://$DOMAIN"
bench --site "$DOMAIN" enable-scheduler

set_env SITE_DOMAINS "\"$SITE_DOMAINS $DOMAIN\""
load_env
docker compose up -d caddy   # picks up the new domain and fetches its certificate

if [ "$SHARED" = "--shared-admin-password" ]; then
  echo "Created https://$DOMAIN  (Administrator password: the ADMIN_PASSWORD secret)"
else
  echo "Created https://$DOMAIN  Administrator password: $PASS  (save it now)"
fi
