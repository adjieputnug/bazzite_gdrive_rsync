# bazzite_gdrive_rsync

An optimized **on-demand Google Drive mount** (`rclone mount`) paired with a native **KDE Plasma Wayland System Tray & bottom-right Mini Status Monitor** (`Google Drive Sync Monitor`) for **Bazzite** and **Fedora Kinoite** (KDE).

Access your entire Google Drive directly in **Dolphin** like OneDrive *Files On-Demand* — without pre-downloading your whole Drive — while keeping recently opened files and pending uploads safely cached on your local NVMe SSD, and monitoring live file transfers from the KDE System Tray.

---

## Features

- **On-Demand Streaming + Local SSD VFS Cache (`--vfs-cache-mode full`)**
  - Browse all folders in Dolphin immediately without consuming disk space for unused files.
  - Opened files are cached locally (up to `20G` / `168h`) for instant re-opening.
  - Files copied/cut into `~/GoogleDrive` are written locally first and uploaded asynchronously in the background — safe against temporary internet disconnects.
- **Crash-Safe Systemd User Service (`systemd/rclone-gdrive.service`)**
  - `TimeoutStartSec=infinity` & `StartLimitIntervalSec=0` so large pending VFS upload queues never get killed by Bazzite's default 45-second startup timeout after reboot.
  - Background directory tree pre-warming (`vfs/refresh recursive=true`) via `rclone` Remote Control (`127.0.0.1:5572`).
  - `15s` polling interval for near-realtime remote change detection.
- **Google Drive Sync Monitor (`bin/gdrive-sync-monitor`)**
  - Native **KDE System Tray** integration via `org.kde.StatusNotifierItem` + `Dbusmenu`.
  - **Left-click** the tray icon to toggle a dark-themed **Mini Status Popup** anchored at the bottom-right corner via native Wayland `gtk-layer-shell`.
  - Displays connection status, live upload/download progress bars (`%`, speed, ETA), upload queue, SSD cache usage, indexed file count, and recent completed transfers.
  - **Right-click** menu for quick actions (*Show/Hide Mini Status*, *Open Google Drive Folder*, *Quit*).
  - Standalone single-file installer (`gdrive-sync-monitor-installer.sh`) with embedded icon assets.

---

## Project Structure

```text
bazzite_gdrive_rsync/
├── assets/
│   └── rsync-gdrive.png                 # Tray & application icon (256x256 RGBA)
├── bin/
│   └── gdrive-sync-monitor              # Python 3 + GTK3 + GtkLayerShell tray monitor
├── scripts/
│   ├── build_installer.py               # Rebuilds gdrive-sync-monitor-installer.sh
│   └── verify_tray.py                   # Verifies KDE StatusNotifierWatcher registration
├── systemd/
│   └── rclone-gdrive.service            # Optimized rclone systemd --user unit
├── gdrive-sync-monitor-installer.sh     # Standalone self-contained tray app installer
├── install.sh                           # Full installer (rclone service + tray + Baloo exclusion)
├── LICENSE
└── README.md
```

---

## Requirements

- **OS:** Bazzite (KDE) / Fedora Kinoite / Linux with KDE Plasma (Wayland)
- **rclone:** Installed via Homebrew (`brew install rclone`) or system package
- **Python 3** with system GI bindings & Pillow (included out of the box on Bazzite):
  - `Gtk 3.0`, `GtkLayerShell 0.1`, `Dbusmenu 0.4`, `PIL` (`Pillow`)

---

## Quick Installation

### Option 1: Full Setup (rclone systemd service + Tray Monitor)

```bash
git clone https://github.com/adjieputnug/bazzite_gdrive_rsync.git
cd bazzite_gdrive_rsync
./install.sh
```

What `./install.sh` does:
1. Installs `Google Drive Sync Monitor` (`~/.local/bin/gdrive-sync-monitor`), icons, desktop launcher, and XDG autostart (`--background`).
2. Installs `rclone-gdrive.service` to `~/.config/systemd/user/rclone-gdrive.service` (auto-detecting your `rclone` binary path).
3. Creates `~/GoogleDrive` and excludes it from KDE Baloo (`balooctl6`) so KDE never crawls tens of thousands of cloud files.
4. Starts `rclone-gdrive.service` automatically if a `gdrive:` remote already exists in `rclone`.

### Option 2: Standalone Tray Monitor Only

If you already have `rclone mount` running with `--rc --rc-addr 127.0.0.1:5572 --rc-no-auth`, you can run just the standalone installer:

```bash
./gdrive-sync-monitor-installer.sh
```

### Uninstall

```bash
./install.sh --uninstall
# or for the standalone tray monitor only:
./gdrive-sync-monitor-installer.sh --uninstall
```

*(Your `~/GoogleDrive` folder and `~/.config/rclone/rclone.conf` are never deleted during uninstall.)*

---

## Configuring `rclone` with Your Own Google Cloud Client ID (Strongly Recommended)

Rclone's built-in shared Google Drive `client_id` shares API quota globally (often causing `Error 403: Quota exceeded` slowdowns/freezes in Dolphin) and is being retired during 2026. Creating your own free personal OAuth Client ID takes ~5 minutes and makes browsing & file opening significantly faster:

1. Go to [Google Cloud Console](https://console.cloud.google.com/) and create a project.
2. Open **APIs & Services → Library**, search for **Google Drive API**, and click **Enable**.
3. Open **Google Auth Platform → Branding**, fill in App name, Support email, and Developer email (to unlock **Publish app**, fill placeholder URLs such as `https://example.com` and add `example.com` under *Authorized domains*, then click **Save**).
4. Open **Audience**, click **Publish app → Confirm** *(or add your Gmail under **Test users** if you prefer keeping it in Testing mode)*.
5. Open **Clients → Create client → Desktop app**, and copy your **Client ID** and **Client Secret**.
6. Configure `rclone` with a remote named `gdrive`:
   ```bash
   rclone config
   ```
   Choose `n` (New remote), name it `gdrive`, select `drive` (Google Drive), paste your `client_id` and `client_secret`, choose `drive` (full access), and authorize once in your browser.
7. Enable and start the service:
   ```bash
   systemctl --user enable --now rclone-gdrive.service
   ```

---

## Dolphin Performance Tip

To prevent KDE Dolphin from downloading files inside every subfolder just to render folder preview thumbnails, consider disabling **Directory** thumbnails in Dolphin (*Configure → Configure Dolphin → Interface → Previews*, uncheck *Folders*).

---

## Credits, Upstream Sources & Licenses

This repository builds on and integrates the following open-source projects and specifications:

- **[rclone](https://rclone.org/)** ([GitHub](https://github.com/rclone/rclone)) — Cloud storage sync & FUSE mount engine (MIT License)
- **[Bazzite](https://bazzite.gg/)** ([Universal Blue](https://github.com/ublue-os/bazzite)) — Immutable Fedora Atomic / Kinoite gaming & desktop OS target (Apache-2.0 License)
- **[GTK 3](https://www.gtk.org/)** & **PyGObject** — GUI toolkit & Python GObject Introspection bindings (LGPL-2.1+)
- **[gtk-layer-shell](https://github.com/wmww/gtk-layer-shell)** — Wayland `wlr-layer-shell` library for bottom-right popup anchoring (LGPL-3.0 / MIT)
- **[libdbusmenu](https://launchpad.net/libdbusmenu)** (`Dbusmenu 0.4`) — D-Bus system tray context menu protocol (LGPL-2.1 / LGPL-3.0)
- **[Pillow](https://python-pillow.org/)** — Python Imaging Library for `.ico`/`.png` icon scaling & ARGB32 pixmap conversion (HPND / MIT-CMU)
- **[KDE StatusNotifierItem](https://www.freedesktop.org/wiki/Specifications/StatusNotifierItem/)** — Freedesktop / KDE Plasma system tray D-Bus protocol

Repository license: [MIT License](LICENSE).
