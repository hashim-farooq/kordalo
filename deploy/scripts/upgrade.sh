#!/usr/bin/env bash
# Upgrades Kordalo to a released version. Sites are briefly unavailable during migration,
# so announce a maintenance window. Also run automatically by the Release workflow.
# Usage: bash scripts/upgrade.sh v1.2.0
source "$(dirname "$0")/lib.sh"
load_env
NEW="${1:?usage: upgrade.sh <release tag, e.g. v1.2.0>}"
OLD="$KORDALO_VERSION"
ensure_admin_domain

# Make sure the shared settings file is valid before anything runs bench (the backup does): the
# configurator rebuilds it from .env if it is empty or broken.
echo "==> Checking shared settings"
docker compose run --rm --no-deps configurator

echo "==> Safety backup before upgrading $OLD -> $NEW"
if [ -n "${RESTIC_REPOSITORY:-}" ]; then bash scripts/backup.sh
else for s in $(list_sites); do bench --site "$s" backup; done; fi

set_env KORDALO_VERSION "$NEW"
if ! docker compose pull; then
  set_env KORDALO_VERSION "$OLD"; echo "Image $NEW not found; nothing changed." >&2; exit 1
fi
docker compose up -d
df -h / | tail -1 | awk '{print "==> Disk: " $3 " used of " $2 " (" $5 ")"}'

for s in $(list_sites); do
  echo "==> Migrating $s"
  bench --site "$s" migrate
  [ "$s" = "$ADMIN_DOMAIN" ] && continue
  if ! bench --site "$s" list-apps | grep "^trader_desk" >/dev/null; then
    echo "==> Installing Trader Desk on $s"
    bench --site "$s" install-app trader_desk
  fi
  if ! bench --site "$s" list-apps | grep "^kordalo_help" >/dev/null; then
    echo "==> Installing Help on $s"
    bench --site "$s" install-app kordalo_help
  fi
done
create_admin_site
set_admin_server_ip
docker compose restart
# Each release image is several GB; old ones are never used again and filled the disk once.
docker image prune -af >/dev/null 2>&1 || true
df -h / | tail -1 | awk '{print "==> Disk after cleanup: " $3 " used of " $2 " (" $5 ")"}'
warn_if_disk_full
echo "Upgraded to $NEW. Rollback (if needed): restore the pre-upgrade backup with $OLD."
