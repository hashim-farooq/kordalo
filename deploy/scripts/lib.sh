# Shared helpers. Sourced by the other scripts; run from the deploy directory.
set -euo pipefail
# Never pipe into `grep -q` in these scripts: it exits at the first match and, with pipefail, the
# interrupted command makes the whole test false. Use `grep ... >/dev/null` instead.
cd "$(dirname "${BASH_SOURCE[0]}")/.."
DEPLOY_DIR="$(pwd)"

RESTIC_IMAGE=restic/restic:0.17.3

load_env() {
  [ -f .env ] || { echo "Missing .env - run: cp .env.example .env  and fill it in." >&2; exit 1; }
  sed -i 's/\r$//' .env   # tolerate Windows line endings
  chmod 600 .env
  set -a; source .env; set +a
}

# Writes KEY=VALUE into .env, replacing any existing line for KEY.
set_env() {
  if grep -q "^$1=" .env; then sed -i "s|^$1=.*|$1=$2|" .env; else echo "$1=$2" >> .env; fi
  export "$1=$2"
}

gen_secret() { tr -dc 'A-Za-z0-9' </dev/urandom | head -c "${1:-32}"; }

bench() { docker compose exec -T backend bench "$@"; }

list_sites() {
  docker compose exec -T backend bash -c \
    'for d in sites/*/; do [ -f "$d/site_config.json" ] && basename "$d"; done; true'
}

restic_run() {
  docker run --rm -i --hostname kordalo \
    -e RESTIC_REPOSITORY -e RESTIC_PASSWORD -e AWS_ACCESS_KEY_ID -e AWS_SECRET_ACCESS_KEY \
    "$@"
}

ping_healthcheck() {
  [ -n "${HEALTHCHECK_URL:-}" ] && curl -fsS -m 10 --retry 3 "${HEALTHCHECK_URL}$1" >/dev/null || true
}

# The admin panel site (kordalo_control): admin.<base domain of PRIMARY_DOMAIN> unless ADMIN_DOMAIN
# is set in .env, e.g. app.kordalo.com -> admin.kordalo.com.
ensure_admin_domain() {
  if [ -z "${ADMIN_DOMAIN:-}" ]; then set_env ADMIN_DOMAIN "admin.${PRIMARY_DOMAIN#*.}"; fi
}

# Creates the admin panel site if it does not exist yet. Its Administrator password is ADMIN_PASSWORD.
create_admin_site() {
  if list_sites | grep -x "$ADMIN_DOMAIN" >/dev/null; then return 0; fi
  echo "==> Creating the admin panel site $ADMIN_DOMAIN"
  bench new-site "$ADMIN_DOMAIN" \
    --mariadb-user-host-login-scope='%' \
    --admin-password "$ADMIN_PASSWORD" \
    --db-root-username root --db-root-password "$DB_ROOT_PASSWORD" \
    --install-app kordalo_control
  bench --site "$ADMIN_DOMAIN" set-config host_name "https://$ADMIN_DOMAIN"
  bench --site "$ADMIN_DOMAIN" set-config client_base_domain "${PRIMARY_DOMAIN#*.}"
  bench --site "$ADMIN_DOMAIN" execute kordalo_control.install.complete_admin_setup
  bench --site "$ADMIN_DOMAIN" enable-scheduler
}

# Tells the admin panel this server's public address, so it can check a client's custom domain DNS.
set_admin_server_ip() {
  local ip
  ip="$(getent ahostsv4 "$PRIMARY_DOMAIN" 2>/dev/null | awk 'NR==1{print $1}')" || ip=""
  if [ -n "$ip" ]; then bench --site "$ADMIN_DOMAIN" set-config server_ip "$ip" >/dev/null || true; fi
}

# Raises a warning (shown on the GitHub run when called from a workflow) above 80% disk use.
warn_if_disk_full() {
  local used
  used="$(df --output=pcent / 2>/dev/null | tail -1 | tr -dc 0-9)" || used=0
  if [ "${used:-0}" -ge 80 ]; then
    echo "::warning::The server disk is ${used}% full. Old backups (sites/*/private/backups, sites/.archived-sites) may need clearing, or the disk resizing."
  fi
}
