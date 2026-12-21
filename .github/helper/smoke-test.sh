#!/bin/bash
# Boots a built Kordalo image with the production compose file, creates a site,
# and checks it actually works and is fully rebranded.
# Usage: smoke-test.sh <image-name> <tag>      (run from the repo root)
set -euo pipefail
IMAGE="${1:?image}"; TAG="${2:?tag}"
SITE=smoke.localhost
# Not *.localhost: curl resolves those to 127.0.0.1 itself instead of asking Docker's DNS.
ADMIN=admin.smoke.test
CLIENT=shop.smoke.test
cd deploy

cat > .env <<EOF
KORDALO_IMAGE=$IMAGE
KORDALO_VERSION=$TAG
PRIMARY_DOMAIN=$SITE
SITE_DOMAINS="$SITE"
ACME_EMAIL=ci@example.com
DB_ROOT_PASSWORD=ci-root-password
ADMIN_PASSWORD=ci-admin-password
ADMIN_DOMAIN=$ADMIN
EOF

cleanup() {
  if [ "${1:-0}" != 0 ]; then docker compose logs --tail 80 backend frontend provisioner || true; fi
  docker compose down -v --remove-orphans >/dev/null 2>&1 || true
  rm -f .env
}
trap 'cleanup $?' EXIT

# Everything except Caddy (no real domain / certificates in CI).
docker compose up -d --quiet-pull $(docker compose config --services | grep -vx caddy)
docker compose exec -T backend wait-for-it -t 180 db:3306
docker compose exec -T backend bench new-site "$SITE" \
  --mariadb-user-host-login-scope='%' --admin-password ci-admin-password \
  --db-root-username root --db-root-password ci-root-password --install-app kordalo --install-app trader_desk --install-app kordalo_help

fetch() { docker run --rm --network kordalo_default curlimages/curl:8.10.1 -fsS -H "Host: $SITE" "$@"; }
fail() { echo "SMOKE TEST FAILED: $*" >&2; exit 1; }

echo "--> ping";      fetch http://frontend:8080/api/method/ping | grep -q pong || fail "ping"
echo "--> login page"; login=$(fetch http://frontend:8080/login)
grep -q "Kordalo" <<<"$login" || fail "login page does not mention Kordalo"
if grep -qi "erpnext" <<<"$login"; then fail "login page still mentions the old name"; fi
echo "--> logo";      fetch -o /dev/null http://frontend:8080/assets/kordalo/images/kordalo-logo.svg || fail "logo asset missing"
echo "--> apps";      docker compose exec -T backend bench --site "$SITE" list-apps | grep -q kordalo || fail "kordalo not installed"
docker compose exec -T backend bench --site "$SITE" list-apps | grep -q trader_desk || fail "trader_desk not installed"
docker compose exec -T backend bench --site "$SITE" list-apps | grep -q kordalo_help || fail "kordalo_help not installed"
echo "--> login API"
fetch -X POST -H "Content-Type: application/json" \
  -d '{"usr":"Administrator","pwd":"ci-admin-password"}' http://frontend:8080/api/method/login | grep -q "Logged In" || fail "login"
echo "--> live updates: Socket.IO accepts the site's own HTTPS origin (as Caddy forwards it), not others"
socketio() {
  docker run --rm --network kordalo_default curlimages/curl:8.10.1 -s -o /dev/null -w "%{http_code}" \
    -H "Host: $SITE" -H "X-Forwarded-Proto: https" -H "Origin: $1" "http://frontend:8080/socket.io/?EIO=4&transport=polling"
}
code=$(socketio "https://$SITE"); [ "$code" = 200 ] || fail "Socket.IO rejects the site's own HTTPS origin (HTTP $code)"
code=$(socketio "https://elsewhere.example"); [ "$code" = 403 ] || fail "Socket.IO accepts a foreign origin (HTTP $code)"
echo "--> setup wizard registered for kordalo (patch_frappe.py)"
docker compose exec -T backend bench --site "$SITE" execute frappe.db.get_value \
  --args '["Installed Application", {"app_name": "kordalo"}, "has_setup_wizard"]' | grep -qx 1 || fail "kordalo has no setup wizard"

echo "--> admin panel: create a client site through the provisioner"
exec_admin() { docker compose exec -T backend bench --site "$ADMIN" "$@"; }
docker compose exec -T backend bench new-site "$ADMIN" \
  --mariadb-user-host-login-scope='%' --admin-password ci-admin-password \
  --db-root-username root --db-root-password ci-root-password --install-app kordalo_control
exec_admin set-config client_base_domain smoke.test
exec_admin set-config client_url_scheme http
exec_admin execute kordalo_control.install.complete_admin_setup | grep -q ok || fail "admin setup"
exec_admin execute frappe.db.exists --args "[\"Client Site\", \"$SITE\"]" | grep -q "$SITE" || fail "existing site not listed"
exec_admin execute frappe.client.insert --kwargs "$(cat <<JSON
{"doc": {"doctype": "Client Site", "company_name": "Smoke Shop", "subdomain": "shop", "country": "Pakistan",
 "currency": "PKR", "fy_start_month": "July", "trader_desk": 1, "pos": 1, "owner_full_name": "Smoke Owner",
 "owner_email": "owner@example.com", "owner_password": "owner-password-1"}}
JSON
)" >/dev/null
status=""
for _ in $(seq 1 90); do
  status=$(exec_admin execute frappe.db.get_value --args "[\"Client Site\", \"$CLIENT\", \"status\"]" | tr -d '"')
  case "$status" in Active|Failed) break ;; esac
  sleep 10
done
if [ "$status" != Active ]; then
  exec_admin execute frappe.db.get_value --args "[\"Client Site\", \"$CLIENT\", \"provision_log\"]" || true
  fail "client site status is '$status'"
fi
cfetch() { docker run --rm --network kordalo_default curlimages/curl:8.10.1 -fsS -H "Host: $CLIENT" "$@"; }
cfetch http://frontend:8080/api/method/ping | grep -q pong || fail "client site ping"
cfetch -X POST -H "Content-Type: application/json" -d '{"usr":"owner@example.com","pwd":"owner-password-1"}' \
  http://frontend:8080/api/method/login | grep -q "Logged In" || fail "owner cannot log in to the client site"
docker compose exec -T backend bench --site "$CLIENT" list-apps | grep -q trader_desk || fail "trader_desk not on client site"
docker compose exec -T backend bench --site "$CLIENT" list-apps | grep -q kordalo_help || fail "kordalo_help not on client site"
echo "--> guides: click through every menu path in a real browser, as the client's owner"
FRONTEND_IP=$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' "$(docker compose ps -q frontend)")
docker run --rm --network kordalo_default --add-host "$CLIENT:$FRONTEND_IP" -v "$(cd .. && pwd):/repo:ro" \
  -e SITE="$CLIENT" -e SITE_URL="http://$CLIENT:8080" -e LOGIN_USER=owner@example.com -e LOGIN_PASSWORD=owner-password-1 \
  mcr.microsoft.com/playwright/python:v1.49.1-noble \
  bash -c "pip install -q playwright==1.49.1 && python /repo/.github/helper/walk-guides.py /repo/kordalo_help/kordalo_help/guides" \
  || fail "a guide sends people somewhere that does not exist (see the walk above)"
echo "--> on-demand TLS check (through the admin alias, as Caddy calls it)"
ask() { docker run --rm --network kordalo_default curlimages/curl:8.10.1 -s -o /dev/null -w '%{http_code}' \
  "http://$ADMIN:8080/api/method/kordalo_control.api.tls_allowed?domain=$1"; }
[ "$(ask "$CLIENT")" = 200 ] || fail "TLS ask refused $CLIENT"
[ "$(ask nope.smoke.test)" != 200 ] || fail "TLS ask allowed an unknown domain"

echo "--> admin panel: a client's own domain works within seconds"
CUSTOM=shop-own-domain.test
exec_admin execute kordalo_control.api.add_domain --kwargs "{\"site\": \"$CLIENT\", \"domain\": \"$CUSTOM\"}" >/dev/null \
  || fail "could not add a custom domain"
on_custom() { docker run --rm --network kordalo_default curlimages/curl:8.10.1 -fsS -H "Host: $CUSTOM" "$@"; }
for _ in $(seq 1 12); do on_custom http://frontend:8080/api/method/ping 2>/dev/null | grep -q pong && break; sleep 5; done
on_custom http://frontend:8080/api/method/ping | grep -q pong || fail "custom domain does not reach the client site"
on_custom -X POST -H "Content-Type: application/json" -d '{"usr":"owner@example.com","pwd":"owner-password-1"}' \
  http://frontend:8080/api/method/login | grep -q "Logged In" || fail "owner cannot log in through the custom domain"
[ "$(ask "$CUSTOM")" = 200 ] || fail "TLS ask refused the custom domain"

echo "--> admin panel: delete a client site (suspend, confirm, backup + archive)"
exec_admin execute kordalo_control.api.set_suspended --kwargs "{\"site\": \"$CLIENT\", \"suspended\": 1}" >/dev/null || fail "suspend"
exec_admin execute kordalo_control.api.delete_site --kwargs "{\"site\": \"$CLIENT\", \"confirm\": \"$CLIENT\"}" >/dev/null || fail "delete"
status=""
for _ in $(seq 1 60); do
  status=$(exec_admin execute frappe.db.get_value --args "[\"Client Site\", \"$CLIENT\", \"status\"]" | tr -d '"')
  case "$status" in Deleted|Suspended) break ;; esac
  sleep 5
done
[ "$status" = Deleted ] || { exec_admin execute frappe.db.get_value --args "[\"Client Site\", \"$CLIENT\", \"provision_log\"]" || true; fail "delete ended as '$status'"; }
docker compose exec -T backend test -d "sites/.archived-sites/$CLIENT" || fail "deleted site was not archived"
docker compose exec -T backend test ! -e "sites/$CLIENT/site_config.json" || fail "deleted site still present"
[ "$(ask "$CLIENT")" != 200 ] || fail "TLS ask still allows a deleted site"
[ "$(ask "$CUSTOM")" != 200 ] || fail "TLS ask still allows a deleted site's custom domain"

echo "Smoke test passed."
