#!/usr/bin/env bash
# 7pro8.rs on the shared Hetzner server — one-time setup.
#
# The server already runs other projects. This script never replaces a config
# file, never restarts a service and never touches another site:
#   * `bash server-setup.sh`          — CHECK ONLY: reads, changes nothing, prints the plan
#   * `bash server-setup.sh install`  — adds 7pro8.rs next to the other sites
#
# install does, in this order, and stops at the first problem:
#   1. user deploy-7pro8 (own user, writes only to /srv/7pro8) + its SSH key
#   2. web server: the 7pro8.rs block added beside the others
#        Caddy  -> /etc/caddy/sites/7pro8.rs.caddy (+ one "import" line), caddy validate, reload
#        nginx  -> sites-available/enabled (or conf.d), nginx -t, reload, certbot for 7pro8.rs only
#      if the test fails, everything it added is taken back and the old config keeps running
#      anything else on ports 80/443 (Docker, Traefik, Apache...) -> it stops and changes nothing
#   3. prints the four values for GitHub → Settings → Secrets and variables → Actions
#
# Run as root. Source: github.com/kstein78/7pro8-site, deploy/server-setup.sh
set -euo pipefail

MODE="${1:-check}"
DOMAIN="7pro8.rs"
SITE_USER="deploy-7pro8"
SITE_ROOT="/srv/7pro8"
REPO_RAW="https://raw.githubusercontent.com/kstein78/7pro8-site/main/deploy"
STAMP="$(date +%Y%m%d-%H%M%S)"

say()  { printf '\n\033[1m== %s\033[0m\n' "$*"; }
ok()   { printf '   ok  %s\n' "$*"; }
warn() { printf '   !!  %s\n' "$*"; }
die()  { printf '\n   STOP: %s\n   Nothing was changed by this step.\n' "$*"; exit 1; }

[ "$(id -u)" = 0 ] || die "run as root (sudo -i)"

# ------------------------------------------------------------------ look
say "What serves ports 80/443"
LISTEN="$(ss -ltnpH '( sport = :80 or sport = :443 )' 2>/dev/null || true)"
echo "${LISTEN:-   (nothing listens on 80/443)}"
WEB="none"
if   echo "$LISTEN" | grep -q '"caddy"';  then WEB="caddy"
elif echo "$LISTEN" | grep -q '"nginx"';  then WEB="nginx"
elif [ -n "$LISTEN" ];                    then WEB="other"
fi
if [ "$WEB" = caddy ] && ! systemctl is-active --quiet caddy 2>/dev/null; then WEB="other"; fi   # caddy in docker etc.
if [ "$WEB" = nginx ] && ! systemctl is-active --quiet nginx 2>/dev/null; then WEB="other"; fi
ok "web server: $WEB"

say "Sites already configured (for the check afterwards)"
case "$WEB" in
  caddy) caddy adapt --config /etc/caddy/Caddyfile 2>/dev/null | grep -o '"host":\["[^]]*' | sed 's/"host":\[/   /' | sort -u || true ;;
  nginx) nginx -T 2>/dev/null | grep -E '^\s*server_name' | sed 's/^\s*/   /' | sort -u || true ;;
esac
if [ "$WEB" = caddy ] && grep -rqs "$DOMAIN" /etc/caddy; then die "$DOMAIN is already in /etc/caddy — look at it by hand first"; fi
if [ "$WEB" = nginx ] && nginx -T 2>/dev/null | grep -q "server_name.*$DOMAIN"; then die "$DOMAIN is already in the nginx config — look at it by hand first"; fi

say "SSH"
SSH_PORT="$(sshd -T 2>/dev/null | awk '/^port /{print $2; exit}')"; SSH_PORT="${SSH_PORT:-22}"
ok "sshd port: $SSH_PORT"
if sshd -T 2>/dev/null | grep -Eq '^(allowusers|allowgroups) '; then
  warn "sshd has AllowUsers/AllowGroups: $SITE_USER must be added there by hand, or GitHub cannot log in"
fi
ok "the GitHub deploy connects from GitHub's servers: a Hetzner Cloud Firewall that lets SSH in only from your IP would block it"

say "Disk and memory"
df -h / | tail -1 | awk '{print "   disk: "$4" free of "$2}'
free -m | awk '/Mem:/{print "   memory: "$7" MB available of "$2" MB"}'

if [ "$MODE" != install ]; then
  say "Plan for: bash server-setup.sh install"
  case "$WEB" in
    caddy) echo "   add user $SITE_USER + key, $SITE_ROOT; /etc/caddy/sites/$DOMAIN.caddy; caddy validate; systemctl reload caddy" ;;
    nginx) echo "   add user $SITE_USER + key, $SITE_ROOT; /etc/nginx/.../$DOMAIN; nginx -t; systemctl reload nginx; certbot for $DOMAIN" ;;
    other) echo "   NOT automatic: ports 80/443 belong to something else (see above). Send this output to Claude." ;;
    none)  echo "   NOT automatic: no web server on 80/443. Send this output to Claude." ;;
  esac
  echo; echo "   CHECK ONLY — nothing was changed."
  exit 0
fi

case "$WEB" in caddy|nginx) ;; *) die "web server is '$WEB' — not automatic, send the check output to Claude";; esac

# ------------------------------------------------------------------ 1. user, key, directory
say "1. User $SITE_USER and $SITE_ROOT"
command -v rsync >/dev/null || { apt-get install -y rsync >/dev/null && ok "rsync installed"; }
id "$SITE_USER" >/dev/null 2>&1 || adduser --disabled-password --gecos "" "$SITE_USER" >/dev/null
mkdir -p "$SITE_ROOT/releases" "/home/$SITE_USER/.ssh"
KEY="/root/7pro8-github-deploy"
[ -f "$KEY" ] || ssh-keygen -q -t ed25519 -N "" -C "github-actions-7pro8" -f "$KEY"
grep -qF "$(cat "$KEY.pub")" "/home/$SITE_USER/.ssh/authorized_keys" 2>/dev/null || cat "$KEY.pub" >> "/home/$SITE_USER/.ssh/authorized_keys"
chown -R "$SITE_USER:$SITE_USER" "$SITE_ROOT" "/home/$SITE_USER/.ssh"
chmod 700 "/home/$SITE_USER/.ssh"; chmod 600 "/home/$SITE_USER/.ssh/authorized_keys"
chmod 755 "$SITE_ROOT" "$SITE_ROOT/releases"
ok "user, key and $SITE_ROOT ready"

# ------------------------------------------------------------------ 2. web server
say "2. $DOMAIN in $WEB"
if [ "$WEB" = caddy ]; then
  MAIN=/etc/caddy/Caddyfile
  cp -a "$MAIN" "$MAIN.bak-$STAMP"; ok "backup: $MAIN.bak-$STAMP"
  mkdir -p /etc/caddy/sites
  curl -fsSL "$REPO_RAW/7pro8.rs.caddy" -o "/etc/caddy/sites/$DOMAIN.caddy"
  ADDED_IMPORT=0
  if ! grep -Eq '^\s*import\s+(/etc/caddy/)?sites/\*' "$MAIN"; then
    printf '\n# added %s for %s (deploy/server-setup.sh)\nimport /etc/caddy/sites/*.caddy\n' "$STAMP" "$DOMAIN" >> "$MAIN"; ADDED_IMPORT=1
  fi
  if caddy validate --config "$MAIN" --adapter caddyfile >/tmp/7pro8-validate.log 2>&1; then
    systemctl reload caddy && ok "caddy reloaded — the other sites kept running"
  else
    cat /tmp/7pro8-validate.log | tail -5
    rm -f "/etc/caddy/sites/$DOMAIN.caddy"; cp -a "$MAIN.bak-$STAMP" "$MAIN"
    die "caddy validate failed — $DOMAIN taken back out, Caddyfile restored, caddy not reloaded"
  fi
else
  if [ -d /etc/nginx/sites-enabled ] && nginx -T 2>/dev/null | grep -q 'sites-enabled'; then
    CONF=/etc/nginx/sites-available/$DOMAIN; LINK=/etc/nginx/sites-enabled/$DOMAIN
  else
    CONF=/etc/nginx/conf.d/$DOMAIN.conf; LINK=""
  fi
  curl -fsSL "$REPO_RAW/nginx-7pro8.rs.conf" -o "$CONF"
  [ -n "$LINK" ] && ln -sfn "$CONF" "$LINK"
  if nginx -t >/tmp/7pro8-nginx.log 2>&1; then
    systemctl reload nginx && ok "nginx reloaded — the other sites kept running"
  else
    tail -5 /tmp/7pro8-nginx.log; rm -f "$CONF" ${LINK:+"$LINK"}
    die "nginx -t failed — $DOMAIN taken back out, nginx not reloaded"
  fi
  if command -v certbot >/dev/null; then
    certbot --nginx -n --agree-tos --register-unsafely-without-email --redirect \
      -d "$DOMAIN" -d "www.$DOMAIN" --cert-name "$DOMAIN" \
      && ok "TLS certificate for $DOMAIN" || warn "certbot failed — the site works on http; run certbot again later"
  else
    warn "certbot is not installed: the site works on http for now (apt install certbot python3-certbot-nginx, then rerun)"
  fi
fi

# ------------------------------------------------------------------ 3. secrets
say "3. GitHub → kstein78/7pro8-site → Settings → Secrets and variables → Actions → New repository secret"
IP="$(curl -fsS4 --max-time 5 https://api.ipify.org 2>/dev/null || hostname -I | awk '{print $1}')"
HOSTPART="$IP"; [ "$SSH_PORT" != 22 ] && HOSTPART="[$IP]:$SSH_PORT"
echo; echo "SSH_HOST         $IP"
echo "SSH_USER         $SITE_USER"
[ "$SSH_PORT" != 22 ] && echo "SSH_PORT         $SSH_PORT"
echo; echo "SSH_KNOWN_HOSTS  (all lines between the markers)"
echo "-----8<-----"; for f in /etc/ssh/ssh_host_*_key.pub; do echo "$HOSTPART $(cut -d' ' -f1,2 "$f")"; done; echo "-----8<-----"
echo; echo "SSH_PRIVATE_KEY  (all lines between the markers, BEGIN and END included)"
echo "-----8<-----"; cat "$KEY"; echo "-----8<-----"
echo; echo "Do not send the private key to anyone, Claude included: paste it only into GitHub."
echo "Then: GitHub → Actions → Deploy to Hetzner (production) → Run workflow."
