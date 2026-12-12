#!/bin/bash
set -e
cd "$HOME/phoenix-options-v04"
mkdir -p ~/.config/systemd/user
cat > ~/.config/systemd/user/phoenix-options-web.service <<EOF
[Service]
WorkingDirectory=$PWD
ExecStart=/usr/bin/python3 $PWD/serve.py --port 8788
Restart=on-failure
[Install]
WantedBy=default.target
EOF
systemctl --user daemon-reload
systemctl --user enable --now phoenix-options-web.service
