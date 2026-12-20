#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET_SCRIPT="${SCRIPT_DIR}/gnome-ssh-tunnel-helper.py"
TEMPLATE_FILE="${SCRIPT_DIR}/gnome-ssh-tunnel-helper.desktop.example"

AUTOSTART_DIR="${XDG_CONFIG_HOME:-$HOME/.config}/autostart"
APPLICATIONS_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/applications"

echo "Installing GNOME SSH Tunnel Helper..."
echo "Target script location: ${TARGET_SCRIPT}"

# Ensure the main python script is executable
if [[ -f "${TARGET_SCRIPT}" ]]; then
    chmod +x "${TARGET_SCRIPT}"
else
    echo "Error: ${TARGET_SCRIPT} not found!" >&2
    exit 1
fi

# Ensure target directories exist
mkdir -p "${AUTOSTART_DIR}"
mkdir -p "${APPLICATIONS_DIR}"

# Generate desktop file content
DESKTOP_CONTENT=$(sed "s|^Exec=.*|Exec=${TARGET_SCRIPT}|" "${TEMPLATE_FILE}")

# Install to autostart and applications menu
echo "${DESKTOP_CONTENT}" > "${AUTOSTART_DIR}/gnome-ssh-tunnel-helper.desktop"
echo "${DESKTOP_CONTENT}" > "${APPLICATIONS_DIR}/gnome-ssh-tunnel-helper.desktop"

chmod +x "${AUTOSTART_DIR}/gnome-ssh-tunnel-helper.desktop"
chmod +x "${APPLICATIONS_DIR}/gnome-ssh-tunnel-helper.desktop"

echo "Successfully installed desktop entries:"
echo "  - ${AUTOSTART_DIR}/gnome-ssh-tunnel-helper.desktop"
echo "  - ${APPLICATIONS_DIR}/gnome-ssh-tunnel-helper.desktop"

if [[ ! -f "${SCRIPT_DIR}/config.py" ]]; then
    echo ""
    echo "Note: config.py not found. Please create it from config.py.dist:"
    echo "  cp \"${SCRIPT_DIR}/config.py.dist\" \"${SCRIPT_DIR}/config.py\""
fi

echo "Installation complete."
