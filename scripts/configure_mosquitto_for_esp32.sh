#!/usr/bin/env bash
set -euo pipefail

mkdir -p /etc/mosquitto/conf.d

cat >/etc/mosquitto/conf.d/esp32.conf <<'EOF'
listener 1883 0.0.0.0
allow_anonymous true
EOF

if ! grep -q '^include_dir /etc/mosquitto/conf.d$' /etc/mosquitto/mosquitto.conf; then
  printf '\ninclude_dir /etc/mosquitto/conf.d\n' >>/etc/mosquitto/mosquitto.conf
fi

echo "Mosquitto config files updated. Restart service when ready:"
echo "  sudo systemctl restart mosquitto"
