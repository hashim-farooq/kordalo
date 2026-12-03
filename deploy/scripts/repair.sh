#!/usr/bin/env bash
# Emergency repair: brings the running version back without building or deploying anything new.
# Frees disk (unused images and build cache only), rebuilds the shared settings file, restarts
# every service and checks each site. Run by Actions -> Server repair, or by hand on the server.
# Usage: bash scripts/repair.sh
source "$(dirname "$0")/lib.sh"
load_env
disk() { df -h / | tail -1 | awk '{print $3 " used of " $2 " (" $5 ")"}'; }

echo "==> Disk: $(disk)"
docker image prune -af >/dev/null 2>&1 || true
docker builder prune -af >/dev/null 2>&1 || true
echo "==> Disk after removing unused images: $(disk)"
warn_if_disk_full

echo "==> Rebuilding the shared settings file if it is broken"
docker compose run --rm --no-deps configurator

echo "==> Starting and restarting every service ($KORDALO_VERSION)"
docker compose up -d
docker compose restart
docker compose exec -T backend wait-for-it -t 120 db:3306 >/dev/null

failed=0
for s in $(list_sites); do
  if bench --site "$s" execute frappe.ping 2>/dev/null | grep pong >/dev/null; then echo "ok   $s"
  else echo "FAIL $s"; failed=1; fi
done
exit "$failed"
