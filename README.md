# GNOME SSH Tunnel Helper

A lightweight system tray indicator for GNOME and Linux desktops to monitor and manage SSH tunnels and local port forwardings.

## Features

- **System Tray AppIndicator**: Visual status icon showing connected, partially connected, connecting, or disconnected state.
- **Port Forwarding Monitoring**: Checks whether local tunnel ports are actively listening.
- **SSH Connection Management**:
  - Connect to a remote SSH portal host (launches terminal for interactive authentication/MFA if needed).
  - Automatically selects from a pool of redundant SSH gateway hosts.
  - Gracefully closes SSH ControlMaster connections on Disconnect.
- **Customizable**: Configurable hostnames, check intervals, tunnel port definitions, and indicator names.

---

## Prerequisites & Dependencies

The indicator requires Python 3 and GObject introspection bindings for GTK 3 and AppIndicator.

### Debian / Ubuntu

```bash
sudo apt update
sudo apt install python3-gi gir1.2-gtk-3.0 gir1.2-ayatanaappindicator3-0.1 gnome-terminal openssh-client
```

*(Note: `gir1.2-appindicator3-0.1` is also supported as a fallback)*

### Fedora / RHEL

```bash
sudo dnf install python3-gobject gtk3 libayatana-appindicator-gtk3 gnome-terminal openssh-clients
```

### Arch Linux

```bash
sudo pacman -S python-gobject gtk3 libayatana-appindicator gnome-terminal openssh
```

---

## Installation & Configuration

### 1. Clone the repository

```bash
git clone https://github.com/nohn/gnome-ssh-tunnel-helper.git
cd gnome-ssh-tunnel-helper
```

### 2. Configure `config.py`

Copy the template configuration file:

```bash
cp config.py.dist config.py
```

Edit `config.py` with your hosts, check interval, and tunnels:

```python
# List of SSH hosts to check and connect to
HOSTS = [
    "portal1.example.com",
    "portal2.example.com",
]

# Status check interval in seconds
INTERVAL = 5

# Dictionary of local tunnels to monitor: {"Display Name": local_port}
TUNNELS = {
    "HTTP Proxy": 53128,
    "IMAPS": 53993,
    "SMTPS": 53465,
}

# Display name for the portal / service shown in the menu
APP_NAME = "Portal"

# Unique identifier for the AppIndicator
APP_INDICATOR_ID = "ssh-tunnel-helper"
```

> **Note:** `config.py` is ignored by Git (`.gitignore`) to keep your local settings private.

---

### 3. Configure SSH (`~/.ssh/config`)

To enable seamless tunnel connection and multiplexing with ControlMaster, configure your hosts in `~/.ssh/config`. For example:

```ssh-config
Host portal*.example.com
    # User your_remote_username
    IdentityAgent none
    IdentitiesOnly yes
    IdentityFile ~/.ssh/id_ed25519
    ServerAliveInterval 15
    ServerAliveCountMax 3
    ExitOnForwardFailure yes
    TCPKeepAlive yes
    ControlMaster auto
    ControlPath ${XDG_RUNTIME_DIR}/ssh-%C
    ControlPersist yes
    LocalForward 53128 proxy.example.com:3128
    LocalForward 53993 imap.example.com:993
    LocalForward 53465 mail.example.com:465
```

---

### 4. Optional: Local DNS (`/etc/hosts`) for SSL/TLS

If you forward ports for secure protocols (like IMAPS or SMTPS) and want TLS certificates to match the hostname, point the remote hostnames to `127.0.0.1` in `/etc/hosts`:

```
127.0.0.1 imap.example.com mail.example.com
```

---

### 5. Install Desktop Launcher & Autostart

Run the provided installation script to install the desktop entry for autostart on login and your desktop applications menu with the correct absolute path:

```bash
./install.sh
```

Alternatively, you can manually copy and configure the template:

```bash
mkdir -p ~/.config/autostart
cp gnome-ssh-tunnel-helper.desktop.example ~/.config/autostart/gnome-ssh-tunnel-helper.desktop
```

Edit `~/.config/autostart/gnome-ssh-tunnel-helper.desktop` and set `Exec` to the absolute path of `gnome-ssh-tunnel-helper.py`, for example:

```ini
[Desktop Entry]
Type=Application
Name=SSH Tunnel Helper
Comment=Monitor and manage SSH tunnels
Exec=/home/username/Projects/gnome-ssh-tunnel-helper/gnome-ssh-tunnel-helper.py
Terminal=false
Icon=network-transmit-receive
Categories=Network;Utility;
X-GNOME-Autostart-enabled=true
```

---

## Usage

Ensure the script is executable:

```bash
chmod +x gnome-ssh-tunnel-helper.py
```

Run the indicator:

```bash
./gnome-ssh-tunnel-helper.py
```

Click on the tray icon to:
- View current connection and tunnel port status.
- **Connect**: Connect to one of the configured hosts.
- **Disconnect**: Close all active ControlMaster connections.
- **Quit**: Exit the indicator application.

---

## License

This project is licensed under the [GNU General Public License v3.0](LICENSE) (GPL-3.0).

---

## AI Usage Transparency

This project and its accompanying documentation, configuration templates, and helper scripts were created and refined with the assistance of AI (LLMs / AI coding agents). All code, scripts, and documentation have been reviewed, tested, and verified.
