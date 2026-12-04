#!/usr/bin/env bash
# Monterra Disc Player – installer
#   bash install.sh             graphical installer (falls back to the terminal)
#   bash install.sh --text      installer in the terminal
#   bash install.sh --remove    remove
#   options: --yes (no questions), --autorun=yes|no, --bdj=yes|no, --lang=de|en|es
#   used by the graphical installer: --password-stdin, --steps
set -u

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP_DIR="$HOME/.local/share/monterra-disc-player"
BIN="$HOME/.local/bin/monterra-disc-player"
DESKTOP="$HOME/.local/share/applications/monterra-disc-player.desktop"
ICON_DIR="$HOME/.local/share/icons/hicolor/scalable/apps"
MODE=install; YES=0; AUTORUN=""; BDJ_WANT=""; L="${LANG:-en}"
TEXT=0; PWSTDIN=0; STEPS=0; ARGS=$#

for a in "$@"; do
  case "$a" in
    --remove|--uninstall) MODE=remove ;;
    --yes|-y) YES=1 ;;
    --autorun=*) AUTORUN="${a#*=}" ;;
    --bdj=*) BDJ_WANT="${a#*=}" ;;
    --lang=*) L="${a#*=}" ;;
    --text) TEXT=1 ;;
    --password-stdin) PWSTDIN=1 ;;
    --steps) STEPS=1 ;;
    --help|-h) sed -n '2,8p' "$0"; exit 0 ;;
  esac
done
L="${L:0:2}"

# Without options: start the graphical installer, if possible
if [ "$ARGS" -eq 0 ] && [ "$TEXT" = 0 ] && [ -n "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ] && \
   [ "$(id -u)" -ne 0 ] && \
   /usr/bin/python3 -c "import gi; gi.require_version('Gtk','3.0'); from gi.repository import Gtk; gi.require_foreign('cairo')" >/dev/null 2>&1; then
  exec /usr/bin/python3 "$SRC/installer.py"
fi

case "$L" in
de)
  T_ROOT="Bitte nicht als root bzw. mit sudo starten – das Skript fragt selbst nach dem Passwort."
  T_CHECK="Prüfe benötigte Pakete …"
  T_MISSING="Es fehlen Pakete:"
  T_ASK_APT="Jetzt mit sudo apt installieren? [J/n] "
  T_APT_FAIL="Installation der Pakete fehlgeschlagen. Bitte von Hand nachholen:"
  T_NO_VLC="Ohne libVLC (python3-vlc) kann Monterra Disc Player nicht abspielen."
  T_BDJ="Für Blu-ray-Menüs (BD-J) wird Java benötigt (libbluray-bdj). Ohne Java startet bei Blu-rays direkt der Hauptfilm."
  T_ASK_BDJ="Java für Blu-ray-Menüs mitinstallieren? [J/n] "
  T_ASK_AUTO="Monterra Disc Player beim Einlegen einer Video-DVD/Blu-ray automatisch öffnen? [J/n] "
  T_DONE="Fertig. Monterra Disc Player findest du im Menü unter Multimedia."
  T_REMOVED="Monterra Disc Player wurde entfernt."
  T_PROTECT="Hinweis: Monterra Disc Player enthält keine Entschlüsselung von Kopierschutz (CSS, AACS, BD+)."
  S_PKG="Pakete werden installiert …"
  S_TEST="libVLC wird geprüft …"
  S_COPY="Monterra Disc Player wird kopiert …"
  S_MENU="Menüeintrag und Symbol werden angelegt …"
  S_AUTO="Automatisches Öffnen wird eingerichtet …"
  S_REMOVE="Monterra Disc Player wird entfernt …"
  F_PKG="Pakete konnten nicht installiert werden"
  F_VLC="libVLC lässt sich nicht starten"
  YESKEY="jJyY" ;;
es)
  T_ROOT="No lo ejecutes como root ni con sudo; el script pedirá la contraseña él mismo."
  T_CHECK="Comprobando paquetes necesarios …"
  T_MISSING="Faltan paquetes:"
  T_ASK_APT="¿Instalarlos ahora con sudo apt? [S/n] "
  T_APT_FAIL="La instalación de los paquetes falló. Instálalos a mano:"
  T_NO_VLC="Sin libVLC (python3-vlc) Monterra Disc Player no puede reproducir."
  T_BDJ="Los menús Blu-ray (BD-J) necesitan Java (libbluray-bdj). Sin Java empieza directamente la película."
  T_ASK_BDJ="¿Instalar también Java para los menús Blu-ray? [S/n] "
  T_ASK_AUTO="¿Abrir Monterra Disc Player automáticamente al insertar un DVD o Blu-ray de vídeo? [S/n] "
  T_DONE="Listo. Encontrarás Monterra Disc Player en el menú, en Multimedia."
  T_REMOVED="Monterra Disc Player se ha eliminado."
  T_PROTECT="Nota: Monterra Disc Player no incluye descifrado de protecciones anticopia (CSS, AACS, BD+)."
  S_PKG="Instalando paquetes …"
  S_TEST="Comprobando libVLC …"
  S_COPY="Copiando Monterra Disc Player …"
  S_MENU="Creando la entrada del menú y el icono …"
  S_AUTO="Configurando la apertura automática …"
  S_REMOVE="Eliminando Monterra Disc Player …"
  F_PKG="No se pudieron instalar los paquetes"
  F_VLC="No se puede iniciar libVLC"
  YESKEY="sSyY" ;;
*)
  T_ROOT="Please do not run as root or with sudo – the script asks for the password itself."
  T_CHECK="Checking required packages …"
  T_MISSING="Missing packages:"
  T_ASK_APT="Install them now with sudo apt? [Y/n] "
  T_APT_FAIL="Installing the packages failed. Please install them manually:"
  T_NO_VLC="Without libVLC (python3-vlc) Monterra Disc Player cannot play anything."
  T_BDJ="Blu-ray menus (BD-J) need Java (libbluray-bdj). Without Java, Blu-rays start directly with the main feature."
  T_ASK_BDJ="Install Java for Blu-ray menus as well? [Y/n] "
  T_ASK_AUTO="Open Monterra Disc Player automatically when a video DVD/Blu-ray is inserted? [Y/n] "
  T_DONE="Done. You will find Monterra Disc Player in the menu under Sound & Video."
  T_REMOVED="Monterra Disc Player has been removed."
  T_PROTECT="Note: Monterra Disc Player contains no decryption of copy protection (CSS, AACS, BD+)."
  S_PKG="Installing packages …"
  S_TEST="Checking libVLC …"
  S_COPY="Copying Monterra Disc Player …"
  S_MENU="Creating the menu entry and icon …"
  S_AUTO="Setting up automatic opening …"
  S_REMOVE="Removing Monterra Disc Player …"
  F_PKG="Packages could not be installed"
  F_VLC="libVLC cannot be started"
  YESKEY="yY" ;;
esac

PW=""
if [ "$PWSTDIN" = 1 ]; then IFS= read -r PW || PW=""; fi

step() { [ "$STEPS" = 1 ] && echo "@@STEP $1"; echo "$1"; }
fail() { [ "$STEPS" = 1 ] && echo "@@FAIL $1"; }
ask() {  # ask "question"  -> 0 = yes
  [ "$YES" = 1 ] && return 0
  local r; read -r -p "$1" r
  [ -z "$r" ] && return 0
  [[ "$YESKEY" == *"${r:0:1}"* ]]
}
run_sudo() {  # password from the graphical installer, otherwise sudo asks itself
  if [ -n "$PW" ]; then printf '%s\n' "$PW" | sudo -S -p '' "$@"; else sudo "$@"; fi
}

if [ "$(id -u)" -eq 0 ]; then echo "$T_ROOT"; exit 1; fi

unset_mime() {   # also the old name "Monterra Player" (until 1.2.3)
  local f="$HOME/.config/mimeapps.list"
  [ -f "$f" ] && sed -i -E '/^x-content\/video-(dvd|bluray)=monterra-(disc-)?player\.desktop;*$/d' "$f"
}

# up to version 1.2.3 the program was called "Monterra Player" (monterra-player):
# remove that installation completely, keep its settings for the new name
remove_old_name() {
  local had_auto=0 f="$HOME/.config/mimeapps.list"
  [ -f "$f" ] && grep -qE '^x-content/video-(dvd|bluray)=monterra-player\.desktop' "$f" && had_auto=1
  [ -f "$f" ] && sed -i -E '/^x-content\/video-(dvd|bluray)=monterra-player\.desktop;*$/d' "$f"
  rm -rf "$HOME/.local/share/monterra-player" "$HOME/.cache/monterra-player"
  rm -f "$HOME/.local/bin/monterra-player" "$HOME/.local/share/applications/monterra-player.desktop" \
        "$ICON_DIR/monterra-player.svg"
  if [ -d "$HOME/.config/monterra-player" ]; then
    if [ "$MODE" = install ] && [ ! -e "$HOME/.config/monterra-disc-player" ]; then
      mv "$HOME/.config/monterra-player" "$HOME/.config/monterra-disc-player"
      # drop the data of the removed Media Reminder link and of resuming
      /usr/bin/python3 - "$HOME/.config/monterra-disc-player/settings.json" <<'PY' 2>/dev/null
import json, sys
p = sys.argv[1]
d = json.load(open(p, encoding="utf-8"))
for k in ("reminder", "links", "resume"):
    d.pop(k, None)
json.dump(d, open(p, "w", encoding="utf-8"), indent=1)
PY
    else
      rm -rf "$HOME/.config/monterra-player"
    fi
  fi
  return $had_auto
}

OLD_AUTORUN=0
remove_old_name || OLD_AUTORUN=1
# the autorun choice of the old installation carries over
[ "$OLD_AUTORUN" = 1 ] && [ -z "$AUTORUN" ] && AUTORUN=yes

if [ "$MODE" = remove ]; then
  step "$S_REMOVE"
  unset_mime
  rm -rf "$APP_DIR" "$HOME/.config/monterra-disc-player"
  rm -f "$BIN" "$DESKTOP" "$ICON_DIR/monterra-disc-player.svg"
  update-desktop-database "$HOME/.local/share/applications" >/dev/null 2>&1
  gtk-update-icon-cache -q -t "$HOME/.local/share/icons/hicolor" >/dev/null 2>&1
  echo "✓ $T_REMOVED"
  [ "$STEPS" = 1 ] && echo "@@DONE"
  exit 0
fi

# ---------------------------------------------------------------- packages
echo "$T_CHECK"
have_pkg() { dpkg-query -W -f='${Status}' "$1" 2>/dev/null | grep -q "install ok installed"; }
NEED=()
for p in python3-vlc libvlc5 vlc-plugin-base vlc-plugin-video-output python3-gi-cairo librsvg2-common; do
  have_pkg "$p" || NEED+=("$p")
done
BDJ=()
have_pkg libbluray-bdj || BDJ+=(libbluray-bdj)
if [ ${#BDJ[@]} -gt 0 ]; then
  case "$BDJ_WANT" in
    yes) NEED+=("${BDJ[@]}") ;;
    no) ;;
    *) echo "$T_BDJ"; ask "$T_ASK_BDJ" && NEED+=("${BDJ[@]}") ;;
  esac
fi

if [ ${#NEED[@]} -gt 0 ]; then
  echo "$T_MISSING ${NEED[*]}"
  if [ "$PWSTDIN" = 1 ] && [ -z "$PW" ]; then
    echo "⚠ $T_APT_FAIL sudo apt install ${NEED[*]}"; fail "$F_PKG"
  elif [ "$PWSTDIN" = 1 ] || ask "$T_ASK_APT"; then
    step "$S_PKG"
    if ! { run_sudo apt-get update -qq && \
           run_sudo env DEBIAN_FRONTEND=noninteractive apt-get install -y "${NEED[@]}"; }; then
      echo "⚠ $T_APT_FAIL sudo apt install ${NEED[*]}"; fail "$F_PKG"
    fi
  else
    echo "⚠ $T_APT_FAIL sudo apt install ${NEED[*]}"
  fi
fi
PW=""

# real test: can libVLC be loaded and started?
step "$S_TEST"
if ! /usr/bin/python3 -c "import vlc,sys; sys.exit(0 if vlc.Instance('--quiet') else 1)" >/dev/null 2>&1; then
  echo "⚠ $T_NO_VLC"
  echo "   sudo apt install python3-vlc libvlc5 vlc-plugin-base vlc-plugin-video-output"
  /usr/bin/python3 -c "import vlc; print(vlc.libvlc_get_version())" 2>&1 | tail -1 | sed 's/^/   /'
  fail "$F_VLC"
fi

# ------------------------------------------------------------------- files
step "$S_COPY"
mkdir -p "$APP_DIR/icons" "$APP_DIR/assets" "$(dirname "$BIN")" "$(dirname "$DESKTOP")" "$ICON_DIR"
# new files + mv, never overwrite a running program in place
for f in monterra-disc-player.py installer.py; do
  cp "$SRC/$f" "$APP_DIR/.$f.new" && mv -f "$APP_DIR/.$f.new" "$APP_DIR/$f"
done
cp "$SRC"/icons/*.svg "$APP_DIR/icons/"
cp "$SRC"/assets/* "$APP_DIR/assets/"
cp "$SRC/install.sh" "$SRC/LICENSE" "$APP_DIR/" 2>/dev/null

step "$S_MENU"
cp "$SRC/icons/monterra-disc-player.svg" "$ICON_DIR/monterra-disc-player.svg"
cat > "$BIN" <<EOF
#!/bin/sh
exec /usr/bin/python3 "$APP_DIR/monterra-disc-player.py" "\$@"
EOF
chmod +x "$BIN"

cat > "$DESKTOP" <<EOF
[Desktop Entry]
Type=Application
Version=1.0
Name=Monterra Disc Player
GenericName=DVD and Blu-ray Player
GenericName[de]=DVD- und Blu-ray-Player
GenericName[es]=Reproductor de DVD y Blu-ray
Comment=Play DVDs and Blu-rays with their menus
Comment[de]=DVDs und Blu-rays mit ihren Menüs abspielen
Comment[es]=Reproduce DVD y Blu-ray con sus menús
Exec="$BIN" %U
TryExec=$BIN
Icon=monterra-disc-player
Terminal=false
StartupNotify=true
StartupWMClass=monterra-disc-player
Categories=AudioVideo;Video;Player;GTK;
Keywords=dvd;bluray;blu-ray;disc;movie;series;film;serie;
MimeType=x-content/video-dvd;x-content/video-bluray;
EOF
update-desktop-database "$HOME/.local/share/applications" >/dev/null 2>&1
gtk-update-icon-cache -q -t "$HOME/.local/share/icons/hicolor" >/dev/null 2>&1

# ----------------------------------------------------------------- autorun
if [ -z "$AUTORUN" ]; then
  if ask "$T_ASK_AUTO"; then AUTORUN=yes; else AUTORUN=no; fi
fi
step "$S_AUTO"
if [ "$AUTORUN" = yes ]; then
  gio mime x-content/video-dvd monterra-disc-player.desktop >/dev/null 2>&1
  gio mime x-content/video-bluray monterra-disc-player.desktop >/dev/null 2>&1
else
  unset_mime
fi

echo "$T_PROTECT"
echo "✓ $T_DONE"
[ "$STEPS" = 1 ] && echo "@@DONE"
exit 0
