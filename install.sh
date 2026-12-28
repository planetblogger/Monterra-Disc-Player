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
PWSTDIN=0; STEPS=0; ARGS=$#

for a in "$@"; do
  case "$a" in
    --remove|--uninstall) MODE=remove ;;
    --yes|-y) YES=1 ;;
    --autorun=*) AUTORUN="${a#*=}" ;;
    --bdj=*) BDJ_WANT="${a#*=}" ;;
    --lang=*) L="${a#*=}" ;;
    --text) ;;   # any option starts the terminal installer
    --password-stdin) PWSTDIN=1 ;;
    --steps) STEPS=1 ;;
    --help|-h) sed -n '2,7p' "$0"; exit 0 ;;
  esac
done
L="${L:0:2}"

case "$L" in
de)
  T_WAYLAND="Monterra Disc Player läuft nur in einer Wayland-Sitzung (Linux Mint 27, Cinnamon mit Wayland). Bitte abmelden und auf dem Anmeldebildschirm Cinnamon (Wayland) wählen."
  T_WAYLAND_RM="Entfernen geht in jeder Sitzung: bash install.sh --remove"
  T_GUI_PKGS="Für das Installationsfenster fehlen noch Pakete:"
  T_GUI_TEXT="Das Installationsfenster kann nicht starten – die Installation läuft im Terminal. Grund:"
  T_ROOT="Bitte nicht als root bzw. mit sudo starten – das Skript fragt selbst nach dem Passwort."
  T_CHECK="Prüfe benötigte Pakete …"
  T_MISSING="Es fehlen Pakete:"
  T_ASK_APT="Jetzt mit sudo apt installieren? [J/n] "
  T_APT_FAIL="Installation der Pakete fehlgeschlagen. Bitte von Hand nachholen:"
  T_LATER="Pakete später von Hand installieren:"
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
  S_AUTO_OFF="Automatisches Öffnen bleibt aus …"
  S_REMOVE="Monterra Disc Player wird entfernt …"
  F_PKG="Pakete konnten nicht installiert werden"
  F_VLC="libVLC lässt sich nicht starten"
  YESKEY="jJyY" ;;
es)
  T_WAYLAND="Monterra Disc Player solo funciona en una sesión Wayland (Linux Mint 27, Cinnamon con Wayland). Cierra la sesión y elige Cinnamon (Wayland) en la pantalla de inicio."
  T_WAYLAND_RM="Se puede desinstalar en cualquier sesión: bash install.sh --remove"
  T_GUI_PKGS="Para la ventana de instalación faltan paquetes:"
  T_GUI_TEXT="La ventana de instalación no puede abrirse; la instalación sigue en la terminal. Motivo:"
  T_ROOT="No lo ejecutes como root ni con sudo; el script pedirá la contraseña él mismo."
  T_CHECK="Comprobando paquetes necesarios …"
  T_MISSING="Faltan paquetes:"
  T_ASK_APT="¿Instalarlos ahora con sudo apt? [S/n] "
  T_APT_FAIL="La instalación de los paquetes falló. Instálalos a mano:"
  T_LATER="Instala los paquetes más tarde a mano:"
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
  S_AUTO_OFF="La apertura automática queda desactivada …"
  S_REMOVE="Eliminando Monterra Disc Player …"
  F_PKG="No se pudieron instalar los paquetes"
  F_VLC="No se puede iniciar libVLC"
  YESKEY="sSyY" ;;
*)
  T_WAYLAND="Monterra Disc Player only runs in a Wayland session (Linux Mint 27, Cinnamon on Wayland). Log out and choose Cinnamon (Wayland) on the login screen."
  T_WAYLAND_RM="Removing works in any session: bash install.sh --remove"
  T_GUI_PKGS="The installer window still needs these packages:"
  T_GUI_TEXT="The installer window cannot start – installing in the terminal instead. Reason:"
  T_ROOT="Please do not run as root or with sudo – the script asks for the password itself."
  T_CHECK="Checking required packages …"
  T_MISSING="Missing packages:"
  T_ASK_APT="Install them now with sudo apt? [Y/n] "
  T_APT_FAIL="Installing the packages failed. Please install them manually:"
  T_LATER="Install the packages later by hand:"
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
  S_AUTO_OFF="Automatic opening stays off …"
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

# The player is made for Wayland only. Removing works in any session;
# MONTERRA_SKIP_CHECK=1 skips the check (tests, installing from a terminal session).
if [ "$MODE" = install ] && [ "${MONTERRA_SKIP_CHECK:-0}" != 1 ] && \
   [ "${XDG_SESSION_TYPE:-}" != wayland ] && [ -z "${WAYLAND_DISPLAY:-}" ]; then
  echo "⚠ $T_WAYLAND"; echo "   $T_WAYLAND_RM"
  fail "$T_WAYLAND"
  exit 1
fi

# Without options: start the graphical installer, if possible. GTK finds the Wayland display
# by itself (wayland-0) even where the terminal has no WAYLAND_DISPLAY - Mint's terminal is
# started by the session's service manager, which does not always pass it on.
PY="${MONTERRA_PYTHON:-/usr/bin/python3}"     # test switch, like MONTERRA_SKIP_CHECK
gui_check() {  # prints: ok | missing <packages> | <reason>
  GDK_BACKEND=wayland "$PY" - <<'PYCHECK' 2>/dev/null || echo "missing python3-gi"
import gi
# all GTK 3 libraries first: where GTK 4 is installed too (Mint 27), Gdk would load as 4.0
for name, version in (("Gtk", "3.0"), ("Gdk", "3.0"), ("GdkPixbuf", "2.0")):
    try:
        gi.require_version(name, version)
    except ValueError:          # the library is not installed at all
        print("missing gir1.2-gtk-3.0"); raise SystemExit
try:
    from gi.repository import Gdk, GdkPixbuf, GObject, Gtk  # noqa: F401
except Exception as e:          # say what went wrong instead of guessing a package
    print(str(e).splitlines()[0] if str(e) else type(e).__name__); raise SystemExit
missing = []
try:
    gi.require_foreign("cairo")
except ImportError:
    missing.append("python3-gi-cairo")
if not any(f.get_name() == "svg" for f in GdkPixbuf.Pixbuf.get_formats()):
    missing.append("librsvg2-common")
display = Gdk.Display.get_default()
if missing:
    print("missing " + " ".join(missing))
elif display is None or GObject.type_name(display.__gtype__) != "GdkWaylandDisplay":
    print("no Wayland display")
else:
    print("ok")
PYCHECK
}
if [ "$ARGS" -eq 0 ] && [ "$MODE" = install ]; then
  GUI=$(gui_check)
  if [ "${GUI%% *}" = missing ] && [ -t 0 ]; then
    echo "$T_GUI_PKGS ${GUI#missing }"
    # shellcheck disable=SC2086  # the list is meant to split into packages
    if ask "$T_ASK_APT" && sudo apt-get install -y ${GUI#missing }; then GUI=$(gui_check); fi
  fi
  if [ "$GUI" = ok ]; then
    exec "$PY" "$SRC/installer.py"
  fi
  echo "ℹ $T_GUI_TEXT $GUI"; echo
fi

unset_mime() {   # take the player out of the DVD/Blu-ray lines, keep other programs listed there
  local f="$HOME/.config/mimeapps.list"
  [ -f "$f" ] && sed -i -E '/^x-content\/video-(dvd|bluray)=/{s/monterra-disc-player\.desktop;?//g;/=$/d}' "$f"
  return 0
}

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
for p in python3-vlc libvlc5 vlc-plugin-base python3-gi-cairo librsvg2-common; do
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
    # "continue without installing packages" in the graphical installer: a choice, not an error
    echo "$T_LATER sudo apt install ${NEED[*]}"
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
  echo "   sudo apt install python3-vlc libvlc5 vlc-plugin-base"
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
if [ "$AUTORUN" = yes ]; then
  step "$S_AUTO"
  gio mime x-content/video-dvd monterra-disc-player.desktop >/dev/null 2>&1
  gio mime x-content/video-bluray monterra-disc-player.desktop >/dev/null 2>&1
else
  step "$S_AUTO_OFF"
  unset_mime                 # removes a link from an earlier installation
fi

echo "$T_PROTECT"
echo "✓ $T_DONE"
[ "$STEPS" = 1 ] && echo "@@DONE"
exit 0
