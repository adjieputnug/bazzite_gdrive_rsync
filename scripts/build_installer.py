#!/usr/bin/env python3
"""Build a self-contained single-file installer for Google Drive Sync Monitor."""
import base64
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BIN_SRC = ROOT / "bin" / "gdrive-sync-monitor"
PNG_SRC = ROOT / "assets" / "rsync-gdrive.png"
OUT_PATH = ROOT / "gdrive-sync-monitor-installer.sh"

py_code = BIN_SRC.read_text(encoding="utf-8")
png_b64 = base64.b64encode(PNG_SRC.read_bytes()).decode("ascii")
png_b64_wrapped = "\n".join(png_b64[i : i + 76] for i in range(0, len(png_b64), 76))

assert "EOF_GDRIVE_MONITOR_PY" not in py_code

script = f"""#!/usr/bin/env bash
set -euo pipefail

BIN_PATH="$HOME/.local/bin/gdrive-sync-monitor"
APP_DESKTOP="$HOME/.local/share/applications/gdrive-sync-monitor.desktop"
AUTOSTART_DESKTOP="$HOME/.config/autostart/gdrive-sync-monitor.desktop"
ICON_DIR="$HOME/.local/share/icons"

stop_existing() {{
    systemctl --user stop gdrive-sync-monitor.service >/dev/null 2>&1 || true
    pkill -f "$BIN_PATH" >/dev/null 2>&1 || true
}}

if [[ "${{1:-}}" == "--uninstall" ]]; then
    echo "Menghapus Google Drive Sync Monitor..."
    stop_existing
    rm -f "$BIN_PATH" "$APP_DESKTOP" "$AUTOSTART_DESKTOP"
    rm -f "$ICON_DIR/rsync-gdrive.png" "$ICON_DIR/hicolor/"*/apps/rsync-gdrive.png
    if command -v update-desktop-database >/dev/null 2>&1; then
        update-desktop-database "$HOME/.local/share/applications" >/dev/null 2>&1 || true
    fi
    echo "Uninstall selesai."
    exit 0
fi

echo "Memeriksa dependensi Python & GTK..."
python3 - <<'EOF_CHECK'
import gi
gi.require_version("Gtk", "3.0")
gi.require_version("GtkLayerShell", "0.1")
gi.require_version("Dbusmenu", "0.4")
from gi.repository import Gtk, GtkLayerShell, Dbusmenu  # noqa: F401
from PIL import Image  # noqa: F401
EOF_CHECK

stop_existing

mkdir -p "$HOME/.local/bin" "$HOME/.local/share/applications" "$HOME/.config/autostart" "$ICON_DIR"

echo "Memasang icon Google Drive Sync Monitor..."
python3 - <<'EOF_ICON'
import base64
import io
import os
from PIL import Image

b64_data = \"\"\"
{png_b64_wrapped}
\"\"\"
raw = base64.b64decode(b64_data.strip())
im = Image.open(io.BytesIO(raw)).convert("RGBA")
icon_dir = os.path.join(os.path.expanduser("~"), ".local/share/icons")
targets = [
    (256, os.path.join(icon_dir, "rsync-gdrive.png")),
    (256, os.path.join(icon_dir, "hicolor/256x256/apps/rsync-gdrive.png")),
    (128, os.path.join(icon_dir, "hicolor/128x128/apps/rsync-gdrive.png")),
    (64, os.path.join(icon_dir, "hicolor/64x64/apps/rsync-gdrive.png")),
    (48, os.path.join(icon_dir, "hicolor/48x48/apps/rsync-gdrive.png")),
    (32, os.path.join(icon_dir, "hicolor/32x32/apps/rsync-gdrive.png")),
    (24, os.path.join(icon_dir, "hicolor/24x24/apps/rsync-gdrive.png")),
]
for sz, dst in targets:
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im.resize((sz, sz), Image.Resampling.LANCZOS).save(dst, format="PNG")
EOF_ICON

echo "Memasang aplikasi ke $BIN_PATH..."
cat > "$BIN_PATH" <<'EOF_GDRIVE_MONITOR_PY'
{py_code.rstrip()}
EOF_GDRIVE_MONITOR_PY
chmod +x "$BIN_PATH"

cat > "$APP_DESKTOP" <<EOF
[Desktop Entry]
Name=Google Drive Sync Monitor
Comment=Pantau progress sinkronisasi dan transfer file Google Drive (rclone)
Exec=$BIN_PATH
Icon=$ICON_DIR/hicolor/256x256/apps/rsync-gdrive.png
Terminal=false
Type=Application
Categories=Utility;FileTools;
EOF

cat > "$AUTOSTART_DESKTOP" <<EOF
[Desktop Entry]
Name=Google Drive Sync Monitor
Comment=Pantau progress sinkronisasi dan transfer file Google Drive (rclone)
Exec=$BIN_PATH --background
Icon=$ICON_DIR/hicolor/256x256/apps/rsync-gdrive.png
Terminal=false
Type=Application
Categories=Utility;FileTools;
X-KDE-autostart-after=panel
EOF

if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "$HOME/.local/share/applications" >/dev/null 2>&1 || true
fi
if command -v gtk-update-icon-cache >/dev/null 2>&1; then
    gtk-update-icon-cache -f -t "$ICON_DIR/hicolor" >/dev/null 2>&1 || true
fi

echo "Menjalankan Google Drive Sync Monitor..."
if command -v systemd-run >/dev/null 2>&1; then
    systemd-run --user --collect --unit=gdrive-sync-monitor "$BIN_PATH" >/dev/null 2>&1 || "$BIN_PATH" >/dev/null 2>&1 &
else
    nohup "$BIN_PATH" >/dev/null 2>&1 &
fi

echo ""
echo "Instalasi Google Drive Sync Monitor selesai!"
echo " - Aplikasi  : $BIN_PATH"
echo " - Launcher  : $APP_DESKTOP"
echo " - Autostart : $AUTOSTART_DESKTOP"
echo " - Uninstall : $0 --uninstall"
"""

OUT_PATH.write_text(script, encoding="utf-8")
os.chmod(OUT_PATH, 0o755)
print(f"Installer built: {OUT_PATH} ({OUT_PATH.stat().st_size} bytes)")
