#!/bin/bash
# Installs the Adachi Rei colours for a MacTahoe Plasma 6 desktop.
#   ./install.sh             install and switch to them
#   ./install.sh --no-apply  only install, pick them yourself in System Settings
#   ./install.sh --glass     also turn your app icons into tinted glass
#   ./install.sh --remove    go back to MacTahoe and delete them
set -euo pipefail
here=$(dirname "$(realpath "$0")")
data=${XDG_DATA_HOME:-$HOME/.local/share}; conf=${XDG_CONFIG_HOME:-$HOME/.config}
css=$conf/gtk-4.0/gtk.css
[ "$(id -u)" != 0 ] || { echo "Run this as your normal user, not with sudo." >&2; exit 1; }

try() { "$@" >/dev/null 2>&1 || echo "  skipped: $*" >&2; }
icons() { local c; for c in /usr/lib/plasma-changeicons /usr/libexec/plasma-changeicons /usr/lib/*/libexec/plasma-changeicons; do if [ -x "$c" ]; then try "$c" "$1"; return; fi; done; echo "  pick the $1 icons in System Settings" >&2; }
switch() { # colours, Kvantum, icons, GTK
  try plasma-apply-colorscheme "$1"
  try kwriteconfig6 --file "$conf/Kvantum/kvantum.kvconfig" --group General --key theme "$2"
  icons "$3"
  try qdbus6 org.kde.GtkConfig /GtkConfig org.kde.GtkConfig.setGtkTheme "$4"
  if [ -f "$css" ]; then sed -i -E "s#/(MacTahoe|AdachiRei)-Dark/gtk-4.0#/$4/gtk-4.0#" "$css"; fi
}

if [ "${1:-}" = --remove ]; then
  switch MacTahoeDark MacTahoeDark MacTahoe-dark MacTahoe-Dark
  rm -rf "$data/color-schemes/AdachiRei.colors" "$conf/Kvantum/AdachiReiDark" "$conf/ghostty/themes/Adachi Rei" "$data/icons/AdachiRei" "$data/icons/AdachiRei-Glass" "$HOME/.themes/AdachiRei-Dark"
  echo "Removed. If you use Ghostty, change its theme line as well."; exit
fi

install -Dm644 -t "$data/color-schemes" "$here/color-schemes/AdachiRei.colors"
install -Dm644 -t "$conf/Kvantum/AdachiReiDark" "$here"/Kvantum/AdachiReiDark/*
install -Dm644 -t "$conf/ghostty/themes" "$here/ghostty/Adachi Rei"
python3 "$here/build.py"
glass=0
for a in "$@"; do if [ "$a" = --glass ]; then glass=1; fi; done
if [ $glass = 1 ]; then
  command -v rsvg-convert >/dev/null && python3 -c 'import PIL' 2>/dev/null || { echo "--glass needs rsvg-convert (librsvg) and Pillow (python-pillow)" >&2; exit 1; }
  python3 -W ignore "$here/glass-icons/build.py"
fi
if [[ " $* " != *" --no-apply "* ]]; then
  b=${XDG_STATE_HOME:-$HOME/.local/state}/adachi-rei/backup-$(date +%Y%m%d-%H%M%S); mkdir -p "$b"
  for f in "$conf/kdeglobals" "$conf/Kvantum/kvantum.kvconfig" "$css"; do if [ -f "$f" ]; then cp "$f" "$b/"; fi; done
  gtk=AdachiRei-Dark icon=AdachiRei
  [ -d "$HOME/.themes/AdachiRei-Dark" ] || gtk=MacTahoe-Dark
  [ -d "$data/icons/AdachiRei" ] || icon=MacTahoe-dark
  if [ $glass = 1 ]; then icon=AdachiRei-Glass; fi
  switch AdachiRei AdachiReiDark "$icon" "$gtk"
  echo "Done, restart open apps. Backup: $b"
fi
echo "Ghostty: add 'theme = Adachi Rei' to its config."
