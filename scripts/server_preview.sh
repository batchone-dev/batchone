#!/bin/bash
set -euo pipefail

mkdir -p /root/blog/public
rm -rf /root/blog/public/*
tar --warning=no-timestamp -xzf /root/blog-public.tar.gz -C /root/blog/public

cat > /etc/systemd/system/blog-preview.service <<'EOF'
[Unit]
Description=VRAM Log preview (localhost only)
After=network.target

[Service]
Type=simple
ExecStart=/usr/bin/python3 -m http.server 8080 --bind 127.0.0.1 --directory /root/blog/public
Restart=always
RestartSec=2
User=root

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable blog-preview.service >/dev/null 2>&1 || true
systemctl restart blog-preview.service
sleep 1

echo "--- service ---"
systemctl is-active blog-preview.service
echo "--- local http ---"
curl -s -o /dev/null -w "HTTP %{http_code}\n" http://127.0.0.1:8080/
echo "--- files ---"
find /root/blog/public -maxdepth 2 -type f | head -10
