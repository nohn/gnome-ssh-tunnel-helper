#!/usr/bin/python3
"""
GNOME SSH Tunnel Helper

A lightweight system tray indicator for GNOME and desktop Linux to monitor
and manage SSH tunnels and port forwardings.

Licensed under the GNU General Public License v3.0 (GPL-3.0).
See LICENSE for details.
"""

import os
import random
import socket
import subprocess
import sys

# Ensure script directory is in sys.path so config can be imported from any working directory
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

try:
    import config
except ImportError:
    print(
        "Error: Configuration file 'config.py' not found.\n"
        "Please copy 'config.py.dist' to 'config.py' and adjust settings to your environment.",
        file=sys.stderr,
    )
    sys.exit(1)

import gi

gi.require_version("Gtk", "3.0")
try:
    gi.require_version("AyatanaAppIndicator3", "0.1")
    from gi.repository import AyatanaAppIndicator3 as AppIndicator
except (ValueError, ImportError):
    try:
        gi.require_version("AppIndicator3", "0.1")
        from gi.repository import AppIndicator3 as AppIndicator
    except (ValueError, ImportError):
        print(
            "Error: Neither AyatanaAppIndicator3 nor AppIndicator3 library found.\n"
            "Please install gir1.2-ayatanaappindicator3-0.1 or gir1.2-appindicator3-0.1.",
            file=sys.stderr,
        )
        sys.exit(1)

from gi.repository import Gtk, GLib

HOSTS = getattr(config, "HOSTS", [])
INTERVAL = getattr(config, "INTERVAL", 5)
TUNNELS = getattr(config, "TUNNELS", {})
APP_NAME = getattr(config, "APP_NAME", "Portal")
APP_INDICATOR_ID = getattr(config, "APP_INDICATOR_ID", "ssh-tunnel-helper")

connect_process = None
connecting_host = None


def ssh_connected(host):
    try:
        result = subprocess.run(
            ["ssh", "-O", "check", host],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=2,
        )
        return result.returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def connected_hosts():
    return [host for host in HOSTS if ssh_connected(host)]


def port_open(port):
    try:
        with socket.create_connection(
            ("127.0.0.1", port), timeout=0.5
        ):
            return True
    except OSError:
        return False


def connect(_):
    global connect_process, connecting_host

    if connect_process is not None:
        if connect_process.poll() is None:
            return

    hosts = connected_hosts()

    if hosts:
        print(f"Already connected to: {', '.join(hosts)}", flush=True)
        return

    if not HOSTS:
        print("Error: No hosts configured in HOSTS.", flush=True)
        return

    connecting_host = random.choice(HOSTS)

    print(f"Connecting to {connecting_host}", flush=True)

    try:
        connect_process = subprocess.Popen([
            "gnome-terminal",
            "--wait",
            "--",
            "bash", "-c",
            """
            echo "Connecting to $1..."
            ssh -fN "$1"
            rc=$?

            if [ "$rc" -ne 0 ]; then
                echo
                echo "SSH connection to $1 failed with exit code $rc"
                read -rp "Press Enter to close..."
            fi

            exit "$rc"
            """,
            "bash", connecting_host
        ])
    except OSError as exc:
        print(f"Failed to launch terminal: {exc}", flush=True)
        connect_process = None
        connecting_host = None

    update()


def disconnect(_):
    for host in connected_hosts():
        subprocess.Popen([
            "ssh", "-O", "exit", host
        ])


def update():
    global connect_process, connecting_host

    if connect_process is not None:
        rc = connect_process.poll()

        if rc is not None:
            print(f"Terminal exited with code {rc}", flush=True)
            connect_process = None
            connecting_host = None

    connecting = connect_process is not None

    hosts = connected_hosts()
    connected = bool(hosts)

    states = {
        name: port_open(port)
        for name, port in TUNNELS.items()
    }

    if connected and all(states.values()):
        icon = "network-transmit-receive"
        status = "Connected"
    elif connected:
        icon = "dialog-warning"
        status = "Partially connected"
    elif connecting:
        icon = "network-vpn-acquiring"
        status = "Connecting"
    else:
        icon = "network-offline"
        status = "Disconnected"

    indicator.set_icon_full(icon, status)
    status_item.set_label(f"{APP_NAME}: {status}")

    if hosts:
        host_item.set_label(f"Host: {', '.join(hosts)}")
    elif connecting:
        host_item.set_label(f"Host: {connecting_host}")
    else:
        host_item.set_label("Host: None")

    for name, active in states.items():
        state = "Open" if active else "Closed"
        tunnel_items[name].set_label(f"{name}: {state}")

    connect_item.set_sensitive(not connected and not connecting)
    disconnect_item.set_sensitive(connected)

    return True


indicator = AppIndicator.Indicator.new(
    APP_INDICATOR_ID,
    "network-offline",
    AppIndicator.IndicatorCategory.COMMUNICATIONS,
)

indicator.set_status(
    AppIndicator.IndicatorStatus.ACTIVE
)

menu = Gtk.Menu()

status_item = Gtk.MenuItem(label=f"{APP_NAME}: Unknown")
status_item.set_sensitive(False)
menu.append(status_item)

host_item = Gtk.MenuItem(label="Host: None")
host_item.set_sensitive(False)
menu.append(host_item)

menu.append(Gtk.SeparatorMenuItem())

tunnel_items = {}

for name in TUNNELS:
    item = Gtk.MenuItem(label=name)
    item.set_sensitive(False)
    tunnel_items[name] = item
    menu.append(item)

menu.append(Gtk.SeparatorMenuItem())

connect_item = Gtk.MenuItem(label="Connect")
connect_item.connect("activate", connect)
menu.append(connect_item)

disconnect_item = Gtk.MenuItem(label="Disconnect")
disconnect_item.connect("activate", disconnect)
menu.append(disconnect_item)

menu.append(Gtk.SeparatorMenuItem())

quit_item = Gtk.MenuItem(label="Quit")
quit_item.connect("activate", Gtk.main_quit)
menu.append(quit_item)

menu.show_all()
indicator.set_menu(menu)


def main():
    update()
    GLib.timeout_add_seconds(INTERVAL, update)
    Gtk.main()


if __name__ == "__main__":
    main()
