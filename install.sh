#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SERVICE_SRC="$SCRIPT_DIR/systemd/rclone-gdrive.service"
SERVICE_DST="$HOME/.config/systemd/user/rclone-gdrive.service"
MOUNT_DIR="$HOME/GoogleDrive"

if [[ "${1:-}" == "--uninstall" ]]; then
    echo "Stopping and disabling rclone-gdrive.service..."
    systemctl --user disable --now rclone-gdrive.service >/dev/null 2>&1 || true
    rm -f "$SERVICE_DST"
    systemctl --user daemon-reload >/dev/null 2>&1 || true
    "$SCRIPT_DIR/gdrive-sync-monitor-installer.sh" --uninstall
    echo "Note: $HOME/GoogleDrive and ~/.config/rclone/rclone.conf were left untouched."
    exit 0
fi

# 1. Install Google Drive Sync Monitor tray app
"$SCRIPT_DIR/gdrive-sync-monitor-installer.sh"

# 2. Detect rclone binary
RCLONE_BIN="$(command -v rclone || true)"
if [[ -z "$RCLONE_BIN" && -x /home/linuxbrew/.linuxbrew/bin/rclone ]]; then
    RCLONE_BIN="/home/linuxbrew/.linuxbrew/bin/rclone"
fi
if [[ -z "$RCLONE_BIN" ]]; then
    echo ""
    echo "ERROR: 'rclone' is not installed."
    echo "On Bazzite / Fedora Kinoite, install it with: brew install rclone"
    exit 1
fi

# 3. Install systemd user service & prepare mountpoint
mkdir -p "$HOME/.config/systemd/user" "$MOUNT_DIR"
sed "s|/home/linuxbrew/.linuxbrew/bin/rclone|$RCLONE_BIN|g" "$SERVICE_SRC" > "$SERVICE_DST"
systemctl --user daemon-reload

# 4. Exclude ~/GoogleDrive from KDE Baloo file indexer
if command -v balooctl6 >/dev/null 2>&1; then
    balooctl6 config add excludeFolders "$MOUNT_DIR" >/dev/null 2>&1 || true
fi

# 5. Enable & start service if 'gdrive:' remote already exists
if "$RCLONE_BIN" listremotes 2>/dev/null | grep -qx 'gdrive:'; then
    echo "Remote 'gdrive:' found. Enabling and starting rclone-gdrive.service..."
    systemctl --user enable --now rclone-gdrive.service
    echo "Done! Your Google Drive is mounted at: $MOUNT_DIR"
else
    echo ""
    echo "Service installed to: $SERVICE_DST"
    echo "Next step: configure your 'gdrive:' remote in rclone (recommended with your own Google Cloud OAuth Client ID):"
    echo "  $RCLONE_BIN config"
    echo "Then enable and start the mount service:"
    echo "  systemctl --user enable --now rclone-gdrive.service"
fi
