#!/bin/bash
set -euo pipefail
cd "$HOME/phoenix-options-v04"
backup="backup/update-$(date +%Y%m%d-%H%M%S)"; mkdir -p "$backup"; cp -a *.py index.html "$backup/"
python3 -m zipfile -e "$HOME/phoenix-options-big-update.zip" .
python3 -m unittest discover -p 'test_*.py'
mkdir -p ~/.config/systemd/user
cat > ~/.config/systemd/user/phoenix-options-cache.service <<EOF
[Service]
Type=oneshot
WorkingDirectory=$PWD
ExecStart=/usr/bin/python3 $PWD/cache.py
EOF
cat > ~/.config/systemd/user/phoenix-options-cache.timer <<EOF
[Timer]
OnBootSec=30s
OnUnitActiveSec=15min
[Install]
WantedBy=timers.target
EOF
systemctl --user daemon-reload
systemctl --user enable --now phoenix-options-cache.timer
systemctl --user start --no-block phoenix-options-cache.service
 echo 'Cache warming in background. Stop old foreground server with Ctrl-C, then run start-server.sh.'
