#!/bin/bash
# Frontend (nginx) for Kordalo: starts nginx and reloads it whenever the admin panel changes the
# list of client custom domains (sites/domains.map), so a new domain works within seconds.
set -u
MAP=/home/frappe/frappe-bench/sites/domains.map
[ -f "$MAP" ] || : >"$MAP"

nginx-entrypoint.sh &
NGINX=$!
trap 'kill -QUIT "$NGINX" 2>/dev/null; wait "$NGINX"; exit 0' TERM INT

# A broken map file must never take the sites down: if nginx rejects it, set it aside.
sleep 3
if ! nginx -t -q 2>/dev/null; then
  mv "$MAP" "$MAP.rejected.$(date +%s)" && : >"$MAP" && nginx -s reload
fi

last=$(stat -c %Y "$MAP" 2>/dev/null || echo 0)
while kill -0 "$NGINX" 2>/dev/null; do
  sleep 5
  now=$(stat -c %Y "$MAP" 2>/dev/null || echo 0)
  if [ "$now" != "$last" ]; then
    last=$now
    if nginx -t -q 2>/dev/null; then nginx -s reload; else echo "domains.map rejected by nginx; keeping the previous list" >&2; fi
  fi
done
wait "$NGINX"
