#!/usr/bin/env python3
# Monterra Disc Player – DVD and Blu-ray player for the Monterra desktop
# Copyright (C) 2026 Monterra contributors
# License: GPL-3.0-or-later
#
# Playback, disc menus (DVD via libdvdnav, Blu-ray via libbluray incl. BD-J)
# and decoding are done by libVLC. The player itself contains no decryption:
# it uses the libraries that are installed on the system.

import ctypes
import glob
import json
import mmap
import os
import re
import shutil
import subprocess
import sys
import threading
import time
import urllib.parse

# Every new film starts new decoder threads in libVLC, and glibc gives each thread its own memory
# arena that it does not hand back: without a limit the player grows by ~50 MB per film.
# Four arenas keep it steady and cost no decoding speed.
try:
    LIBC = ctypes.CDLL("libc.so.6")
    LIBC.mallopt(-8, 4)                           # M_ARENA_MAX
except (OSError, AttributeError):
    LIBC = None


def give_back_memory():
    """After a film: return the freed decoder memory to the system (glibc keeps it otherwise)."""
    try:
        LIBC.malloc_trim(0)
    except AttributeError:
        pass
    return False

# A native Wayland program. libVLC 3 can only put video into X11 windows by itself, so it hands
# over every picture and the player draws it with OpenGL (see VideoView). GDK_BACKEND must be
# set before Gtk is imported - the import opens the display. Child processes get the old value.
_GDK_BACKEND = os.environ.get("GDK_BACKEND")
os.environ["GDK_BACKEND"] = "wayland"

import gi
gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("GdkPixbuf", "2.0")
gi.require_version("Pango", "1.0")
from gi.repository import Gdk, GdkPixbuf, Gio, GLib, GObject, Gtk, Pango  # noqa: E402

if _GDK_BACKEND is None:
    os.environ.pop("GDK_BACKEND", None)
else:
    os.environ["GDK_BACKEND"] = _GDK_BACKEND

VLC_IMPORT_ERROR = ""
try:
    import vlc
    vlc.libvlc_get_version()
except Exception as exc:                          # pragma: no cover
    vlc = None
    VLC_IMPORT_ERROR = "%s: %s" % (type(exc).__name__, exc)

FIX_COMMAND = "sudo apt install python3-vlc libvlc5 vlc-plugin-base"

APP_ID = "io.github.planetblogger.MonterraDiscPlayer"
VERSION = "1.4.3"
ICON = "monterra-disc-player"
DEBUG = bool(os.environ.get("MONTERRA_DISC_PLAYER_DEBUG"))


APP_DIR = os.path.dirname(os.path.realpath(__file__))
CONFIG_DIR = os.path.join(GLib.get_user_config_dir(), "monterra-disc-player")
CONFIG_FILE = os.path.join(CONFIG_DIR, "settings.json")


def dbg(msg):
    if DEBUG:
        print(msg, flush=True)


# --------------------------------------------------------------------------
# Texts (English source, German and Spanish translations)
# --------------------------------------------------------------------------
TEXTS = {
    "de": {
        "Monterra Disc Player": "Monterra Disc Player",
        "Now playing": "Wiedergabe",
        "Discs": "Discs",
        "More sources": "Weitere Quellen",
        "A disc folder with VIDEO_TS or BDMV": "Ein Disc-Ordner mit VIDEO_TS oder BDMV",
        "An ISO image of a DVD or Blu-ray": "Ein ISO-Abbild einer DVD oder Blu-ray",
        "MKV, MP4 and other video files": "MKV, MP4 und andere Videodateien",
        "Choose a disc or open a folder or image.": "Wähle eine Disc oder öffne einen Ordner oder ein Abbild.",
        "Language of the disc menus, if the disc offers it.": "Sprache der Disc-Menüs, sofern die Disc sie anbietet.",
        "Preferred audio track; otherwise the disc decides.": "Bevorzugte Tonspur; sonst entscheidet die Disc.",
        "Applies at the start of every title. During playback, switch with S or in the control bar.": "Gilt beim Start jedes Titels. Während der Wiedergabe mit S oder über die Steuerleiste umschalten.",
        "As set on the disc": "Wie auf der Disc vorgegeben",
        "Full power for Blu-rays": "Volle Leistung bei Blu-rays",
        "The video output (OpenGL) could not be started.": "Die Videoausgabe (OpenGL) konnte nicht gestartet werden.",
        "Please check the graphics driver.": "Bitte den Grafiktreiber prüfen.",
        "A film is playing": "Ein Film läuft",
        "Monterra Disc Player needs a Wayland session.": "Monterra Disc Player braucht eine Wayland-Sitzung.",
        "Log out and choose Cinnamon (Wayland) on the login screen.": "Bitte abmelden und auf dem Anmeldebildschirm Cinnamon (Wayland) wählen.",
        "Switches the computer to the energy profile “Performance” while a Blu-ray plays, and back afterwards.": "Schaltet den Rechner während einer Blu-ray auf das Energieprofil „Leistung“ und danach zurück.",
        "Only while Monterra Disc Player is open.": "Nur, solange Monterra Disc Player geöffnet ist.",
        "Insert a DVD or Blu-ray": "Leg eine DVD oder Blu-ray ein",
        "The disc starts by itself as soon as the drive has read it.": "Die Disc startet von selbst, sobald das Laufwerk sie gelesen hat.",
        "No optical drive found": "Kein Laufwerk gefunden",
        "You can still play disc folders and disc images.": "Ordner und Abbilder von Discs kannst du trotzdem abspielen.",
        "Ready to play": "Bereit",
        "Play": "Abspielen",
        "Eject": "Auswerfen",
        "Drive is empty": "Laufwerk ist leer",
        "Open Folder …": "Ordner öffnen …",
        "Open Disc Image …": "Abbild öffnen …",
        "Open Video File …": "Videodatei öffnen …",
        "Play Disc": "Disc abspielen",
        "Open": "Öffnen",
        "Main Menu": "Hauptmenü",
        "Pop-up Menu": "Pop-up-Menü",
        "Previous Chapter": "Vorheriges Kapitel",
        "Next Chapter": "Nächstes Kapitel",
        "Play / Pause": "Wiedergabe / Pause",
        "Stop": "Stopp",
        "Audio": "Tonspur",
        "Subtitles": "Untertitel",
        "Chapters and Titles": "Kapitel und Titel",
        "Fullscreen": "Vollbild",
        "Off": "Aus",
        "Track %d": "Spur %d",
        "Chapter %d": "Kapitel %d",
        "Title %d": "Titel %d",
        "Chapters": "Kapitel",
        "Titles": "Titel",
        "Menu": "Menü",
        "Preferences": "Einstellungen",
        "Keyboard Shortcuts": "Tastenkürzel",
        "About Monterra Disc Player": "Über Monterra Disc Player",
        "Menu language": "Sprache der Menüs",
        "Audio language": "Sprache der Tonspur",
        "System language": "Systemsprache",
        "Blu-ray menus (BD-J)": "Blu-ray-Menüs (BD-J)",
        "Start a disc automatically when it is inserted": "Disc beim Einlegen automatisch abspielen",
        "Java for Blu-ray menus: found": "Java für Blu-ray-Menüs: vorhanden",
        "Java for Blu-ray menus: missing (packages libbluray-bdj and default-jre)": "Java für Blu-ray-Menüs: fehlt (Pakete libbluray-bdj und default-jre)",
        "Changes apply from the next playback.": "Änderungen gelten ab der nächsten Wiedergabe.",
        "Cancel": "Abbrechen",
        "The disc could not be played.": "Die Disc lässt sich nicht abspielen.",
        "Most bought DVDs and Blu-rays are copy-protected. Monterra Disc Player contains no decryption of its own; it uses the libraries of your system, just like VLC. If the disc does not play in VLC either, your system lacks that support.": "Kauf-DVDs und -Blu-rays sind meist kopiergeschützt. Monterra Disc Player enthält keine eigene Entschlüsselung, sondern nutzt die Bibliotheken deines Systems – genau wie VLC. Spielt die Disc auch in VLC nicht, fehlt deinem System diese Unterstützung.",
        "The file could not be played.": "Die Datei lässt sich nicht abspielen.",
        "This folder contains neither VIDEO_TS nor BDMV.": "Dieser Ordner enthält weder VIDEO_TS noch BDMV.",
        "Blu-ray menus need Java. Without it, the main feature starts directly.": "Blu-ray-Menüs brauchen Java. Ohne Java startet direkt der Hauptfilm.",
        "libVLC is missing.": "libVLC fehlt.",
        "libVLC could not be started.": "libVLC lässt sich nicht starten.",
        "Please install the missing parts in a terminal:": "Bitte die fehlenden Teile im Terminal nachinstallieren:",
        "Disc images": "Disc-Abbilder",
        "Video files": "Videodateien",
        "Volume %d %%": "Lautstärke %d %%",
        "Audio: %s": "Ton: %s",
        "Subtitles: %s": "Untertitel: %s",
        "Paused": "Pause",
        "Audio CD": "Audio-CD",
        "Data disc": "Daten-Disc",
        "Play / pause": "Wiedergabe / Pause",
        "Select in disc menu": "Im Disc-Menü auswählen",
        "Navigate in disc menu": "Im Disc-Menü bewegen",
        "Seek 10 s (outside menus)": "10 s springen (außerhalb von Menüs)",
        "Volume (outside menus)": "Lautstärke (außerhalb von Menüs)",
        "Previous / next chapter": "Vorheriges / nächstes Kapitel",
        "Main menu of the disc": "Hauptmenü der Disc",
        "Blu-ray pop-up menu": "Pop-up-Menü der Blu-ray",
        "Next audio track": "Nächste Tonspur",
        "Next subtitles": "Nächste Untertitel",
        "Fullscreen on / off": "Vollbild ein / aus",
        "Leave fullscreen": "Vollbild verlassen",
        "Play disc": "Disc abspielen",
        "Open file": "Datei öffnen",
        "Quit": "Beenden",
        "DVD and Blu-ray player for the Monterra desktop.\nPlayback by libVLC.": "DVD- und Blu-ray-Player für den Monterra-Desktop.\nWiedergabe mit libVLC.",
    },
    "es": {
        "Monterra Disc Player": "Monterra Disc Player",
        "Now playing": "Reproducción",
        "Discs": "Discos",
        "More sources": "Otras fuentes",
        "A disc folder with VIDEO_TS or BDMV": "Una carpeta de disco con VIDEO_TS o BDMV",
        "An ISO image of a DVD or Blu-ray": "Una imagen ISO de un DVD o Blu-ray",
        "MKV, MP4 and other video files": "MKV, MP4 y otros archivos de vídeo",
        "Choose a disc or open a folder or image.": "Elige un disco o abre una carpeta o una imagen.",
        "Language of the disc menus, if the disc offers it.": "Idioma de los menús del disco, si el disco lo ofrece.",
        "Preferred audio track; otherwise the disc decides.": "Pista de audio preferida; si no, decide el disco.",
        "Applies at the start of every title. During playback, switch with S or in the control bar.": "Se aplica al inicio de cada título. Durante la reproducción, cambia con S o en la barra de control.",
        "As set on the disc": "Como indica el disco",
        "Full power for Blu-rays": "Máxima potencia con Blu-ray",
        "The video output (OpenGL) could not be started.": "No se pudo iniciar la salida de vídeo (OpenGL).",
        "Please check the graphics driver.": "Comprueba el controlador gráfico.",
        "A film is playing": "Se está reproduciendo una película",
        "Monterra Disc Player needs a Wayland session.": "Monterra Disc Player necesita una sesión Wayland.",
        "Log out and choose Cinnamon (Wayland) on the login screen.": "Cierra la sesión y elige Cinnamon (Wayland) en la pantalla de inicio de sesión.",
        "Switches the computer to the energy profile “Performance” while a Blu-ray plays, and back afterwards.": "Cambia el ordenador al perfil de energía «Rendimiento» mientras se reproduce un Blu-ray, y lo restablece después.",
        "Only while Monterra Disc Player is open.": "Solo mientras Monterra Disc Player está abierto.",
        "Insert a DVD or Blu-ray": "Inserta un DVD o Blu-ray",
        "The disc starts by itself as soon as the drive has read it.": "El disco se reproduce solo en cuanto la unidad lo haya leído.",
        "No optical drive found": "No se encontró ninguna unidad",
        "You can still play disc folders and disc images.": "Aun así puedes reproducir carpetas e imágenes de discos.",
        "Ready to play": "Listo",
        "Play": "Reproducir",
        "Eject": "Expulsar",
        "Drive is empty": "La unidad está vacía",
        "Open Folder …": "Abrir carpeta …",
        "Open Disc Image …": "Abrir imagen …",
        "Open Video File …": "Abrir vídeo …",
        "Play Disc": "Reproducir disco",
        "Open": "Abrir",
        "Main Menu": "Menú principal",
        "Pop-up Menu": "Menú emergente",
        "Previous Chapter": "Capítulo anterior",
        "Next Chapter": "Capítulo siguiente",
        "Play / Pause": "Reproducir / Pausa",
        "Stop": "Detener",
        "Audio": "Audio",
        "Subtitles": "Subtítulos",
        "Chapters and Titles": "Capítulos y títulos",
        "Fullscreen": "Pantalla completa",
        "Off": "Desactivados",
        "Track %d": "Pista %d",
        "Chapter %d": "Capítulo %d",
        "Title %d": "Título %d",
        "Chapters": "Capítulos",
        "Titles": "Títulos",
        "Menu": "Menú",
        "Preferences": "Preferencias",
        "Keyboard Shortcuts": "Atajos de teclado",
        "About Monterra Disc Player": "Acerca de Monterra Disc Player",
        "Menu language": "Idioma de los menús",
        "Audio language": "Idioma del audio",
        "System language": "Idioma del sistema",
        "Blu-ray menus (BD-J)": "Menús Blu-ray (BD-J)",
        "Start a disc automatically when it is inserted": "Reproducir el disco automáticamente al insertarlo",
        "Java for Blu-ray menus: found": "Java para menús Blu-ray: instalado",
        "Java for Blu-ray menus: missing (packages libbluray-bdj and default-jre)": "Java para menús Blu-ray: falta (paquetes libbluray-bdj y default-jre)",
        "Changes apply from the next playback.": "Los cambios se aplican a partir de la próxima reproducción.",
        "Cancel": "Cancelar",
        "The disc could not be played.": "No se puede reproducir el disco.",
        "Most bought DVDs and Blu-rays are copy-protected. Monterra Disc Player contains no decryption of its own; it uses the libraries of your system, just like VLC. If the disc does not play in VLC either, your system lacks that support.": "La mayoría de los DVD y Blu-ray comprados tienen protección anticopia. Monterra Disc Player no incluye descifrado propio; usa las bibliotecas de tu sistema, igual que VLC. Si el disco tampoco se reproduce en VLC, a tu sistema le falta ese soporte.",
        "The file could not be played.": "No se puede reproducir el archivo.",
        "This folder contains neither VIDEO_TS nor BDMV.": "Esta carpeta no contiene VIDEO_TS ni BDMV.",
        "Blu-ray menus need Java. Without it, the main feature starts directly.": "Los menús Blu-ray necesitan Java. Sin Java empieza directamente la película.",
        "libVLC is missing.": "Falta libVLC.",
        "libVLC could not be started.": "No se puede iniciar libVLC.",
        "Please install the missing parts in a terminal:": "Instala las partes que faltan en una terminal:",
        "Disc images": "Imágenes de disco",
        "Video files": "Archivos de vídeo",
        "Volume %d %%": "Volumen %d %%",
        "Audio: %s": "Audio: %s",
        "Subtitles: %s": "Subtítulos: %s",
        "Paused": "Pausa",
        "Audio CD": "CD de audio",
        "Data disc": "Disco de datos",
        "Play / pause": "Reproducir / pausa",
        "Select in disc menu": "Seleccionar en el menú del disco",
        "Navigate in disc menu": "Moverse en el menú del disco",
        "Seek 10 s (outside menus)": "Saltar 10 s (fuera de menús)",
        "Volume (outside menus)": "Volumen (fuera de menús)",
        "Previous / next chapter": "Capítulo anterior / siguiente",
        "Main menu of the disc": "Menú principal del disco",
        "Blu-ray pop-up menu": "Menú emergente del Blu-ray",
        "Next audio track": "Siguiente pista de audio",
        "Next subtitles": "Siguientes subtítulos",
        "Fullscreen on / off": "Pantalla completa sí / no",
        "Leave fullscreen": "Salir de pantalla completa",
        "Play disc": "Reproducir disco",
        "Open file": "Abrir archivo",
        "Quit": "Salir",
        "DVD and Blu-ray player for the Monterra desktop.\nPlayback by libVLC.": "Reproductor de DVD y Blu-ray para el escritorio Monterra.\nReproducción con libVLC.",
    },
}


def system_language():
    for var in ("LANGUAGE", "LC_ALL", "LC_MESSAGES", "LANG"):
        val = os.environ.get(var, "")
        if val and val not in ("C", "POSIX"):
            return val.split(":")[0][:2].lower()
    return "en"


LANG = system_language()


def _(text):
    return TEXTS.get(LANG, {}).get(text, text)


LANGUAGES = [("de", "Deutsch"), ("en", "English"), ("fr", "Français"),
             ("es", "Español"), ("it", "Italiano"), ("nl", "Nederlands"),
             ("pl", "Polski"), ("tr", "Türkçe"), ("ja", "日本語")]

DEFAULTS = {
    "menu_lang": "auto", "audio_lang": "auto", "sub_lang": "off",
    "bdj": True, "bd_power": True, "autoplay": True, "volume": 90,
    "width": 1120, "height": 700, "last_dir": "",
}

# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------


def load_settings():
    data = dict(DEFAULTS)
    try:
        with open(CONFIG_FILE, encoding="utf-8") as f:
            # keys of older versions (e.g. "hw", hardware decoding up to 1.3.7) are dropped
            data.update((k, v) for k, v in json.load(f).items() if k in DEFAULTS)
    except Exception:
        pass
    return data


def save_settings(data):
    try:
        os.makedirs(CONFIG_DIR, exist_ok=True)
        tmp = CONFIG_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=1)
        os.replace(tmp, CONFIG_FILE)
    except Exception:
        pass


def fmt_time(ms):
    if ms is None or ms < 0:
        ms = 0
    s = int(ms // 1000)
    h, s = divmod(s, 3600)
    m, s = divmod(s, 60)
    return "%d:%02d:%02d" % (h, m, s) if h else "%d:%02d" % (m, s)


def pretty_label(label):
    """MONTERRA_TEST_DISC1 -> Monterra Test Disc1"""
    if not label:
        return ""
    if label.isupper() or label.islower() or "_" in label:
        words = label.replace("_", " ").replace("-", " ").replace(".", " ").split()
        return " ".join(w.capitalize() if len(w) > 2 else w for w in words)
    return label


def bdj_available():
    jar = glob.glob("/usr/share/java/libbluray*.jar") or \
        glob.glob("/usr/lib/*/libbluray*.jar")
    java = shutil.which("java") or glob.glob("/usr/lib/jvm/*/bin/java")
    return bool(jar and java)


def read_mounts():
    mounts = {}
    try:
        with open("/proc/mounts", encoding="utf-8") as f:
            for line in f:
                parts = line.split()
                if len(parts) >= 2:
                    mnt = re.sub(r"\\([0-7]{3})", lambda m: chr(int(m.group(1), 8)), parts[1])
                    mounts.setdefault(parts[0], mnt)
    except Exception:
        pass
    return mounts


def udev_props(dev):
    try:
        out = subprocess.run(["udevadm", "info", "--query=property",
                              "--name=" + dev], capture_output=True,
                             text=True, timeout=3).stdout
    except Exception:
        return {}
    props = {}
    for line in out.splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            props[k] = v
    return props


def folder_kind(path):
    """Return ('dvd'|'bluray', root) for a disc folder, else (None, None)."""
    path = os.path.abspath(path)
    base = os.path.basename(path.rstrip("/")).upper()
    if base == "BDMV":
        return "bluray", os.path.dirname(path)
    if base == "VIDEO_TS":
        return "dvd", os.path.dirname(path)
    try:
        names = {n.upper() for n in os.listdir(path)}
    except Exception:
        return None, None
    if "BDMV" in names:
        return "bluray", path
    if "VIDEO_TS" in names:
        return "dvd", path
    return None, None


def sniff_image(path):
    """Guess whether a disc image is a Blu-ray or a DVD."""
    found_dvd = False
    try:
        with open(path, "rb") as f:
            for _i in range(96):                    # first 96 MB
                chunk = f.read(1 << 20)
                if not chunk:
                    break
                if b"BDMV" in chunk:
                    return "bluray"
                if b"VIDEO_TS" in chunk:
                    found_dvd = True
        if found_dvd:
            return "dvd"
        return "bluray" if os.path.getsize(path) > 9_000_000_000 else "dvd"
    except Exception:
        return "dvd"


def mrl_for(scheme, path):
    return scheme + "://" + urllib.parse.quote(path, safe="/:")


class Disc:
    def __init__(self, device, kind, label, empty=False, shown=None):
        self.device, self.kind, self.label, self.empty = device, kind, label, empty
        self.shown = shown or device          # device name shown on the card

    def key(self):
        return (self.device, self.kind, self.label, self.empty)

    def kind_text(self):
        return {"dvd": "DVD-Video", "bluray": "Blu-ray", "cd": _("Audio CD"),
                "data": _("Data disc")}.get(self.kind, "")

    def mrl(self):
        scheme = {"dvd": "dvd", "bluray": "bluray", "cd": "cdda"}[self.kind]
        return scheme + "://" + self.device


def scan_drives():
    fake = os.environ.get("MONTERRA_DISC_PLAYER_FAKE_DISCS")   # test aid: "bluray:LABEL,empty"
    if fake:
        out = []
        for i, item in enumerate(fake.split(",")):
            kind, _s, label = item.partition(":")
            label, _s, dev = label.partition("@")          # "dvd:LABEL@/path/image.iso"
            out.append(Disc(dev or "/dev/sr%d" % i, None if kind == "empty" else kind, label,
                            empty=(kind == "empty"), shown="/dev/sr%d" % i))
        return out
    mounts = read_mounts()
    discs = []
    for dev in sorted(glob.glob("/dev/sr[0-9]*")):
        props = udev_props(dev)
        mnt = mounts.get(dev)
        if props.get("ID_CDROM_MEDIA") != "1" and not mnt:
            discs.append(Disc(dev, None, "", empty=True))
            continue
        kind = None
        if mnt:
            kind, _root = folder_kind(mnt)
        if not kind:
            if any(k.startswith("ID_CDROM_MEDIA_BD") for k in props):
                kind = "bluray"
            elif int(props.get("ID_CDROM_MEDIA_TRACK_COUNT_AUDIO", "0") or 0):
                kind = "cd"
            elif any(k.startswith("ID_CDROM_MEDIA_DVD") for k in props):
                kind = "data" if mnt else "dvd"
            else:
                kind = "data"
        label = props.get("ID_FS_LABEL_ENC", props.get("ID_FS_LABEL", ""))
        label = re.sub(r"\\x([0-9a-fA-F]{2})", lambda m: chr(int(m.group(1), 16)), label)
        if not label and mnt:
            label = os.path.basename(mnt)
        discs.append(Disc(dev, kind, label))
    return discs


# --------------------------------------------------------------------------
# Style
# --------------------------------------------------------------------------
CSS = b"""
.mp-video, .mp-videopage { background-color: #000; }
.mp-bar {
  background-color: rgba(28, 28, 31, 0.90);
  border-radius: 18px;
  padding: 8px 14px 10px 14px;
  margin: 0 16px 14px 16px;
  color: #fff;
  font-family: Inter, Ubuntu, sans-serif;
}
.mp-bar button {
  color: #fff; background: transparent; background-image: none;
  border: none; box-shadow: none; border-radius: 10px;
  min-height: 32px; min-width: 32px; padding: 2px 6px;
}
.mp-bar button:hover { background-color: rgba(255,255,255,0.12); }
.mp-bar button:disabled { opacity: 0.35; }
.mp-bar button.mp-play {
  background-color: @theme_selected_bg_color; border-radius: 999px;
  min-width: 42px; min-height: 42px;
}
.mp-bar button.mp-textbtn { font-weight: 600; font-size: 12px; padding: 2px 10px; }
.mp-time { color: rgba(255,255,255,0.78); font-size: 12px;
  font-feature-settings: "tnum"; min-width: 52px; }
.mp-bar scale trough { background-color: rgba(255,255,255,0.20);
  min-height: 5px; border-radius: 3px; border: none; }
.mp-bar scale highlight { background-color: @theme_selected_bg_color;
  border-radius: 3px; border: none; }
.mp-bar scale slider { background-color: #fff; background-image: none;
  border: none; box-shadow: 0 1px 3px rgba(0,0,0,0.4);
  min-width: 13px; min-height: 13px; border-radius: 999px; margin: -5px; }
/* GTK 3 draws the window background below the title bar: round only the
   bottom corners there (the title bar rounds the top ones), otherwise a second
   rounded corner appears under the title bar */
window.csd, window.csd:backdrop {
  border-top-left-radius: 0; border-top-right-radius: 0; }
/* start view: same look as the Monterra setup assistant */
.mw-sidebar { padding: 22px 14px; }
.mw-sidebar.light { background-color: #ECECEF; }
.mw-sidebar.dark { background-color: #232326; }
.mw-brand { font-size: 17px; font-weight: 700; }
.mw-nav, .mw-nav row { background-color: transparent; }
.mw-nav row { border-radius: 9px; padding: 0; margin-bottom: 2px; outline: none; }
.mw-nav row:hover { background-color: alpha(@theme_fg_color, 0.05); }
.mw-nav row:selected, .mw-nav row:selected:hover {
  background-color: alpha(@theme_selected_bg_color, 0.16); color: @theme_fg_color; }
.mw-nav row:selected label { font-weight: 700; color: @theme_fg_color; }
.mw-step { padding: 7px 10px; }
.mw-step label { font-size: 13px; }
.mw-foot { font-size: 11px; opacity: 0.45; margin-left: 8px; }
.mw-title { font-size: 24px; font-weight: 800; }
.mw-desc { font-size: 13.5px; opacity: 0.78; }
.mw-card { border-radius: 14px; padding: 12px 14px; border: 2px solid transparent;
  background-image: none; background-color: alpha(@theme_fg_color, 0.045); box-shadow: none; }
button.mw-card:hover { background-color: alpha(@theme_fg_color, 0.08); }
button.mw-card:active { border-color: @theme_selected_bg_color;
  background-color: alpha(@theme_selected_bg_color, 0.12); }
.mw-card-title { font-weight: 700; font-size: 14px; }
.mw-card-desc { font-size: 12px; opacity: 0.72; }
.mw-list { border-radius: 14px; background-color: alpha(@theme_fg_color, 0.035); }
.mw-list row { padding: 10px 14px; border-bottom: 1px solid alpha(@theme_fg_color, 0.06); }
.mw-list row:last-child { border-bottom: none; }
.mw-key { font-weight: 700; font-size: 12px; padding: 3px 10px; border-radius: 8px;
  background-color: alpha(@theme_selected_bg_color, 0.14); }
.mp-start { font-family: Inter, Ubuntu, sans-serif; }
button.mp-playbtn { border-radius: 9px; font-weight: 600; padding: 5px 18px; }
.mp-error { border-radius: 14px; padding: 12px 14px;
  background-color: alpha(#E5484D, 0.12); }
.mp-error-title { font-weight: 700; color: #E5484D; }
"""


class _GL:
    """The few OpenGL functions the player needs, taken from libepoxy - the library GTK itself
    draws with. No extra package is needed. Resolved on first use, with a GL context current."""

    _sigs = {
        "glClearColor": (None, "ffff"), "glClear": (None, "u"),
        "glGenTextures": (None, "iP"), "glDeleteTextures": (None, "iP"),
        "glBindTexture": (None, "uu"), "glTexParameteri": (None, "uui"),
        "glTexImage2D": (None, "uiiiiiuuv"), "glTexSubImage2D": (None, "uiiiiiuuv"),
        "glCreateShader": ("u", "u"), "glShaderSource": (None, "uisv"),
        "glCompileShader": (None, "u"), "glCreateProgram": ("u", ""),
        "glAttachShader": (None, "uu"), "glLinkProgram": (None, "u"),
        "glGetProgramiv": (None, "uuI"), "glUseProgram": (None, "u"),
        "glDeleteProgram": (None, "u"), "glDeleteShader": (None, "u"),
        "glGetUniformLocation": ("i", "uc"), "glUniform4f": (None, "iffff"),
        "glGenVertexArrays": (None, "iP"), "glBindVertexArray": (None, "u"),
        "glDeleteVertexArrays": (None, "iP"), "glDrawArrays": (None, "uii"),
        "glActiveTexture": (None, "u"), "glPixelStorei": (None, "ui"), "glUniform1i": (None, "ii"),
        "glUniformMatrix3fv": (None, "iiuv"),
    }
    _types = {"u": ctypes.c_uint, "i": ctypes.c_int, "f": ctypes.c_float, "v": ctypes.c_void_p,
              "c": ctypes.c_char_p, "s": ctypes.POINTER(ctypes.c_char_p),
              "P": ctypes.POINTER(ctypes.c_uint), "I": ctypes.POINTER(ctypes.c_int)}

    def __init__(self):
        self._lib = ctypes.CDLL("libepoxy.so.0")

    def __getattr__(self, name):
        res, args = self._sigs[name]
        proto = ctypes.CFUNCTYPE(self._types.get(res), *[self._types[a] for a in args])
        # epoxy keeps a pointer per function; the first call through it resolves the real one
        func = proto(ctypes.c_void_p.in_dll(self._lib, "epoxy_" + name).value)
        setattr(self, name, func)       # build each function once, not on every call
        return func


GL_TEXTURE_2D, GL_RED, GL_R8, GL_UNSIGNED_BYTE = 0x0DE1, 0x1903, 0x8229, 0x1401
GL_TEXTURE0, GL_UNPACK_ALIGNMENT = 0x84C0, 0x0CF5
GL_LINEAR, GL_CLAMP_TO_EDGE, GL_COLOR_BUFFER_BIT, GL_TRIANGLE_STRIP = 0x2601, 0x812F, 0x4000, 5
GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER = 0x2801, 0x2800
GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T = 0x2802, 0x2803
GL_VERTEX_SHADER, GL_FRAGMENT_SHADER, GL_LINK_STATUS = 0x8B31, 0x8B30, 0x8B82

_VERTEX = b"""#version 150
uniform vec4 box;   // picture rectangle in clip space: x0 y0 x1 y1
uniform vec4 tex;   // visible part of the texture: right, bottom
out vec2 uv;
void main() {
    vec2 c = vec2(gl_VertexID & 1, gl_VertexID >> 1);
    uv = vec2(c.x * tex.x, (1.0 - c.y) * tex.y);
    gl_Position = vec4(mix(box.xy, box.zw, c), 0.0, 1.0);
}"""
_FRAGMENT = b"""#version 150
uniform sampler2D plane_y, plane_u, plane_v;
uniform mat3 yuv;   // limited-range YUV -> RGB (BT.601 or BT.709)
in vec2 uv;
out vec4 color;
void main() {
    vec3 c = vec3(texture(plane_y, uv).r - 0.0625, texture(plane_u, uv).r - 0.5,
                  texture(plane_v, uv).r - 0.5);
    color = vec4(clamp(yuv * c, 0.0, 1.0), 1.0);
}"""

# columns of the matrices (GL reads them column by column)
_BT601 = (1.164, 1.164, 1.164, 0.0, -0.392, 2.017, 1.596, -0.813, 0.0)
_BT709 = (1.164, 1.164, 1.164, 0.0, -0.213, 2.112, 1.793, -0.533, 0.0)
_BT601_GL = ctypes.cast((ctypes.c_float * 9)(*_BT601), ctypes.c_void_p)
_BT709_GL = ctypes.cast((ctypes.c_float * 9)(*_BT709), ctypes.c_void_p)

# python-vlc declares the chroma argument of the format callback as c_char_p, an unchangeable
# copy - the player could not choose its pixel format. These types pass the real pointer.
_FORMAT_CB = ctypes.CFUNCTYPE(ctypes.c_uint, ctypes.POINTER(ctypes.c_void_p), ctypes.c_void_p,
                              ctypes.POINTER(ctypes.c_uint), ctypes.POINTER(ctypes.c_uint),
                              ctypes.POINTER(ctypes.c_uint), ctypes.POINTER(ctypes.c_uint))
_CLEANUP_CB = ctypes.CFUNCTYPE(None, ctypes.c_void_p)


class VideoView(Gtk.GLArea):
    """Shows the pictures that libVLC decodes. VLC writes every picture as it comes out of the
    decoder (YUV 4:2:0, three planes) into a buffer - no colour conversion on the processor.
    Three buffers take turns (VLC writes one, one waits, one is uploaded), so VLC never waits
    for the graphics card. The graphics card turns the planes into colours and scales them with
    the right aspect ratio. Black around the picture."""

    def __init__(self):
        super().__init__()
        self.set_required_version(3, 2)
        self.lock = threading.Lock()
        self.bufs, self.maps, self.width, self.height = [], [], 0, 0
        self.width_alloc = self.height_alloc = 0
        self.write, self.ready, self.read = 0, None, None    # buffer indices
        self.fresh, self.queued = False, False
        self.visible_size = None        # (w, h) of the picture inside the buffer
        self.aspect = None              # display aspect ratio
        self.player = None
        self.failed = False
        self._gl = None
        self._cbs = (_FORMAT_CB(self._on_format), _CLEANUP_CB(lambda o: None),
                     vlc.CallbackDecorators.VideoLockCb(self._on_lock),
                     None,      # no unlock callback: one Python call less per picture
                     vlc.CallbackDecorators.VideoDisplayCb(self._on_display)) if vlc else ()
        self.connect("realize", self._realize)
        self.connect("unrealize", self._unrealize)
        self.connect("render", self._render)

    # --- libVLC side (called in VLC's threads) ---------------------------------------------
    def attach(self, player):
        self.player = player
        fmt, cleanup, lock, _, display = self._cbs
        setcb = vlc.dll.libvlc_video_set_callbacks
        setcb.argtypes = [ctypes.c_void_p, vlc.CallbackDecorators.VideoLockCb, ctypes.c_void_p,
                          vlc.CallbackDecorators.VideoDisplayCb, ctypes.c_void_p]
        setcb.restype = None
        setcb(player._as_parameter_, lock, None, display, None)
        setfmt = vlc.dll.libvlc_video_set_format_callbacks
        setfmt.argtypes = [ctypes.c_void_p, _FORMAT_CB, _CLEANUP_CB]
        setfmt.restype = None
        setfmt(player._as_parameter_, fmt, cleanup)

    def _on_format(self, opaque, chroma, width, height, pitches, lines):
        ctypes.memmove(chroma, b"I420", 4)
        w, h = width[0], height[0]
        cw, ch = (w + 1) // 2, (h + 1) // 2
        size = w * h + 2 * cw * ch
        with self.lock:
            self.width, self.height = w, h
            if (w, h) != (self.width_alloc, self.height_alloc):
                # own memory maps: they go straight back to the system when the size changes
                self.maps = [mmap.mmap(-1, size) for _ in range(3)]
                self.bufs = []
                for m in self.maps:
                    base = ctypes.addressof(ctypes.c_char.from_buffer(m))
                    self.bufs.append((ctypes.c_void_p * 3)(base, base + w * h,
                                                           base + w * h + cw * ch))
                self.width_alloc, self.height_alloc = w, h
            self.write, self.ready, self.read, self.fresh = 0, None, None, False
        pitches[0], lines[0] = w, h
        pitches[1], lines[1] = cw, ch
        pitches[2], lines[2] = cw, ch
        GLib.idle_add(self.update_info)
        return 3

    def _on_lock(self, opaque, planes):
        with self.lock:
            ctypes.memmove(planes, self.bufs[self.write], 3 * ctypes.sizeof(ctypes.c_void_p))

    def _on_display(self, opaque, picture):
        with self.lock:
            # the finished picture waits; VLC goes on with the buffer that is neither waiting
            # nor being uploaded
            done = self.write
            self.write = ({0, 1, 2} - {done, self.read}).pop()
            self.ready = done           # an older waiting picture is simply replaced
            self.fresh = True
            if self.queued:
                return
            self.queued = True
        GLib.idle_add(self._redraw)

    # --- GTK side --------------------------------------------------------------------------
    def _redraw(self):
        with self.lock:
            self.queued = False
        self.queue_render()
        return False

    def clear(self):
        with self.lock:
            self.ready, self.read, self.fresh = None, None, False
        self.visible_size = self.aspect = None
        self.queue_render()

    def update_info(self):
        """Size of the picture and its pixel aspect ratio (DVDs store 16:9 in 720 × 576)."""
        p = self.player
        if p is None:
            return False
        w, h = p.video_get_size(0)
        if not w or not h:
            return False
        sar = 1.0
        media = p.get_media()
        for track in (media.tracks_get() or []) if media else []:
            if track.type != vlc.TrackType.video:
                continue
            # python-vlc reads the C union of audio/video/subtitle as three fields; the video
            # pointer is the first one
            v = ctypes.cast(track.audio, ctypes.POINTER(vlc.VideoTrack)).contents
            if (v.width, v.height) == (w, h) and v.sar_num and v.sar_den:
                sar = v.sar_num / v.sar_den
        changed = (self.visible_size, self.aspect) != ((w, h), w * sar / h)
        self.visible_size, self.aspect = (w, h), w * sar / h
        if changed:
            self.queue_render()
        return False

    def _realize(self, area):
        self.make_current()
        if self.get_error() is not None:
            self.failed = True
            return
        gl = self._gl = _GL()
        prog = gl.glCreateProgram()
        for kind, src in ((GL_VERTEX_SHADER, _VERTEX), (GL_FRAGMENT_SHADER, _FRAGMENT)):
            sh = gl.glCreateShader(kind)
            gl.glShaderSource(sh, 1, (ctypes.c_char_p * 1)(src), None)
            gl.glCompileShader(sh)
            gl.glAttachShader(prog, sh)
            gl.glDeleteShader(sh)
        gl.glLinkProgram(prog)
        ok = ctypes.c_int()
        gl.glGetProgramiv(prog, GL_LINK_STATUS, ctypes.byref(ok))
        if not ok.value:
            self.failed = True
            return
        vao, tex = ctypes.c_uint(), (ctypes.c_uint * 3)()
        gl.glGenVertexArrays(1, ctypes.byref(vao))
        gl.glGenTextures(3, tex)
        gl.glUseProgram(prog)
        for i, name in enumerate((b"plane_y", b"plane_u", b"plane_v")):
            gl.glActiveTexture(GL_TEXTURE0 + i)
            gl.glBindTexture(GL_TEXTURE_2D, tex[i])
            for key, val in ((GL_TEXTURE_MIN_FILTER, GL_LINEAR), (GL_TEXTURE_MAG_FILTER, GL_LINEAR),
                             (GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE),
                             (GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE)):
                gl.glTexParameteri(GL_TEXTURE_2D, key, val)
            gl.glUniform1i(gl.glGetUniformLocation(prog, name), i)
        gl.glActiveTexture(GL_TEXTURE0)
        self._prog, self._vao, self._tex, self._tex_size = prog, vao.value, tex, None
        self._u_box = gl.glGetUniformLocation(prog, b"box")
        self._u_tex = gl.glGetUniformLocation(prog, b"tex")
        self._u_yuv = gl.glGetUniformLocation(prog, b"yuv")
        with self.lock:
            if self.read is not None and self.ready is None:
                self.ready, self.read = self.read, None
            self.fresh = self.ready is not None      # upload again into the new context

    def _unrealize(self, area):
        if self._gl is None:
            return
        self.make_current()
        if self.get_error() is None:
            gl = self._gl
            gl.glDeleteTextures(3, self._tex)
            gl.glDeleteVertexArrays(1, ctypes.byref(ctypes.c_uint(self._vao)))
            gl.glDeleteProgram(self._prog)
        self._gl = None

    def _render(self, area, context):
        gl = self._gl
        if gl is None:
            return False
        gl.glClearColor(0, 0, 0, 1)
        gl.glClear(GL_COLOR_BUFFER_BIT)
        with self.lock:
            fresh = self.fresh
            if fresh:
                # take the newest picture; the one shown before becomes free for VLC
                self.read, self.ready, self.fresh = self.ready, None, False
            if self.read is None:
                return True
            w, h = self.width, self.height
            planes = self.bufs[self.read]
            maps = self.maps            # keeps the memory alive if VLC changes the size now
        # the upload runs without the lock: VLC meanwhile writes into another buffer
        if fresh:
            cw, ch = (w + 1) // 2, (h + 1) // 2
            new = self._tex_size != (w, h)
            gl.glPixelStorei(GL_UNPACK_ALIGNMENT, 1)
            for i, (pw, ph) in enumerate(((w, h), (cw, ch), (cw, ch))):
                gl.glActiveTexture(GL_TEXTURE0 + i)
                gl.glBindTexture(GL_TEXTURE_2D, self._tex[i])
                if new:
                    gl.glTexImage2D(GL_TEXTURE_2D, 0, GL_R8, pw, ph, 0, GL_RED,
                                    GL_UNSIGNED_BYTE, planes[i])
                else:
                    gl.glTexSubImage2D(GL_TEXTURE_2D, 0, 0, 0, pw, ph, GL_RED,
                                       GL_UNSIGNED_BYTE, planes[i])
            gl.glActiveTexture(GL_TEXTURE0)
            self._tex_size = (w, h)
        del maps
        vw, vh = self.visible_size or (w, h)
        vw, vh = min(vw, w), min(vh, h)
        dar = self.aspect or vw / vh
        aw, ah = max(1, self.get_allocated_width()), max(1, self.get_allocated_height())
        sx, sy = (dar * ah / aw, 1.0) if aw / ah > dar else (1.0, aw / dar / ah)
        gl.glUseProgram(self._prog)
        gl.glUniform4f(self._u_box, -sx, -sy, sx, sy)
        gl.glUniform4f(self._u_tex, vw / w, vh / h, 0, 0)
        # HD pictures use BT.709 colours, DVDs and smaller ones BT.601
        gl.glUniformMatrix3fv(self._u_yuv, 1, 0, _BT709_GL if vh > 576 else _BT601_GL)
        gl.glBindVertexArray(self._vao)
        gl.glDrawArrays(GL_TRIANGLE_STRIP, 0, 4)
        return True


BD_CACHING = 2000      # ms read buffer for Blu-rays


class PowerHold:
    """Holds the power profile "performance" while a Blu-ray plays, through the energy
    profile service (power-profiles-daemon). The service ends the hold by itself when the
    player quits or crashes, so the computer cannot stay in "performance" by mistake.
    Without the service, or if the computer offers no "performance", nothing happens."""

    SERVICES = (("org.freedesktop.UPower.PowerProfiles", "/org/freedesktop/UPower/PowerProfiles"),
                ("net.hadess.PowerProfiles", "/net/hadess/PowerProfiles"))

    def __init__(self):
        self.proxy = None
        self.cookie = None
        self.wanted = False
        self.pending = False

    def _get_proxy(self):
        if self.proxy is not None:
            return self.proxy
        try:
            bus = Gio.bus_get_sync(Gio.BusType.SYSTEM, None)
        except GLib.Error:
            return None
        for name, path in self.SERVICES:
            try:
                prx = Gio.DBusProxy.new_sync(bus, Gio.DBusProxyFlags.DO_NOT_CONNECT_SIGNALS,
                                             None, name, path, name, None)
            except GLib.Error:
                continue
            if prx.get_name_owner():
                profiles = prx.get_cached_property("Profiles")
                names = [d.get("Profile") for d in profiles.unpack()] if profiles else []
                if "performance" not in names:
                    dbg("power profile: no performance profile offered")
                    return None
                self.proxy = prx
                return prx
        dbg("power profile: service not available")
        return None

    def hold(self):
        self.wanted = True
        if self.cookie is not None or self.pending:
            return
        prx = self._get_proxy()
        if prx is None:
            return
        self.pending = True
        prx.call("HoldProfile", GLib.Variant("(sss)", ("performance", "Blu-ray playback",
                                                        APP_ID)),
                 Gio.DBusCallFlags.NONE, 3000, None, self._held)

    def _held(self, prx, res):
        self.pending = False
        try:
            self.cookie = prx.call_finish(res).unpack()[0]
            dbg("power profile: performance held (cookie %s)" % self.cookie)
        except GLib.Error as e:
            dbg("power profile: hold refused: %s" % e.message)
            return
        if not self.wanted:          # playback already stopped meanwhile
            self.release()

    def release(self):
        self.wanted = False
        if self.cookie is None or self.proxy is None:
            return
        cookie, self.cookie = self.cookie, None
        try:
            self.proxy.call_sync("ReleaseProfile", GLib.Variant("(u)", (cookie,)),
                                 Gio.DBusCallFlags.NONE, 2000, None)
            dbg("power profile: released")
        except GLib.Error as e:
            dbg("power profile: release failed: %s" % e.message)


def asset(name):
    return os.path.join(APP_DIR, "assets", name)


def mlabel(text, cls=None, wrap=True, xalign=0.0, width=None):
    lab = Gtk.Label(label=text.replace("Blu-ray", "Blu\u2011ray"), xalign=xalign)
    if wrap:
        lab.set_line_wrap(True)
        lab.set_line_wrap_mode(Pango.WrapMode.WORD)
        lab.set_max_width_chars(width or 72)
    if cls:
        for c in cls.split():
            lab.get_style_context().add_class(c)
    return lab


def svg_pixbuf(path, w, h=-1):
    try:
        return GdkPixbuf.Pixbuf.new_from_file_at_scale(path, w, h, True)
    except GLib.Error:
        return None


class SvgImage(Gtk.DrawingArea):
    """SVG in target size, sharp on HiDPI (as in the Monterra assistant)."""

    def __init__(self, path, size):
        super().__init__()
        self.path, self.size, self.pix = path, size, None
        self.set_size_request(size, size)
        self.set_valign(Gtk.Align.CENTER)
        self.connect("draw", self._draw)
        self.connect("notify::scale-factor", lambda *a: self._load())
        self._load()

    def _load(self):
        scale = max(1, self.get_scale_factor())
        self.pix = svg_pixbuf(self.path, self.size * scale, self.size * scale)
        self.queue_draw()

    def _draw(self, w, cr):
        if self.pix:
            scale = max(1, self.get_scale_factor())
            cr.scale(1 / scale, 1 / scale)
            Gdk.cairo_set_source_pixbuf(cr, self.pix, 0, 0)
            cr.paint()
        return False


class RoundedImage(Gtk.DrawingArea):
    """Picture with rounded corners (hero image)."""

    def __init__(self, path, width, radius=10, height=None):
        super().__init__()
        self.w, self.radius, self.h, self.fixed_h = width, radius, height, height
        self.pix = None
        self.connect("draw", self._draw)
        self.connect("notify::scale-factor", lambda *a: self.set_path(self.path))
        self.set_path(path)

    def set_path(self, path):
        self.path = path
        scale = max(1, self.get_scale_factor())
        try:
            src = GdkPixbuf.Pixbuf.new_from_file(path)
            h = self.fixed_h or round(src.get_height() * self.w / src.get_width())
            # cover: crop to the target aspect ratio
            sw, sh = src.get_width(), src.get_height()
            if sw / sh > self.w / h:
                cw = round(sh * self.w / h)
                src = src.new_subpixbuf((sw - cw) // 2, 0, cw, sh)
            else:
                ch = round(sw * h / self.w)
                src = src.new_subpixbuf(0, (sh - ch) // 2, sw, ch)
            self.h = h
            self.pix = src.scale_simple(self.w * scale, h * scale, GdkPixbuf.InterpType.HYPER)
        except GLib.Error:
            self.h = self.h or round(self.w * 0.3)
            self.pix = None
        self.set_size_request(self.w, self.h)
        self.queue_draw()

    def _draw(self, w, cr):
        r, W, H = self.radius, self.w, self.h
        cr.new_sub_path()
        cr.arc(W - r, r, r, -1.5708, 0)
        cr.arc(W - r, H - r, r, 0, 1.5708)
        cr.arc(r, H - r, r, 1.5708, 3.1416)
        cr.arc(r, r, r, 3.1416, 4.7124)
        cr.close_path()
        cr.clip()
        if self.pix:
            scale = max(1, self.get_scale_factor())
            cr.scale(1 / scale, 1 / scale)
            Gdk.cairo_set_source_pixbuf(cr, self.pix, 0, 0)
            cr.paint()
        else:
            cr.set_source_rgba(0.5, 0.5, 0.5, 0.2)
            cr.paint()
        return False


def icon_button(names, tooltip, cls=None, size=Gtk.IconSize.BUTTON):
    btn = Gtk.Button()
    btn.set_tooltip_text(tooltip)
    btn.set_relief(Gtk.ReliefStyle.NONE)
    btn.set_can_focus(False)
    img = Gtk.Image.new_from_icon_name(pick_icon(names), size)
    btn.add(img)
    if cls:
        btn.get_style_context().add_class(cls)
    return btn


def pick_icon(names):
    if isinstance(names, str):
        names = [names]
    theme = Gtk.IconTheme.get_default()
    for n in names:
        if theme.has_icon(n) or theme.lookup_icon(n, 16, 0):
            return n
    return names[-1]


# --------------------------------------------------------------------------
# Main window
# --------------------------------------------------------------------------
class PlayerWindow(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title=_("Monterra Disc Player"))
        self.settings = load_settings()
        Gtk.IconTheme.get_default().append_search_path(os.path.join(APP_DIR, "icons"))
        self.set_default_size(self.settings["width"], self.settings["height"])
        self.set_icon_name(ICON)

        self.instance = None
        self.player = None
        self.instance_args = None
        self.current = None           # dict(kind, source, mrl, label)
        self.titles = []
        self.in_menu = False
        self.popup_mode = 0.0         # time of last pop-up menu use
        self.dragging = False
        self.is_fs = False
        self.discs = []
        self.known_disc_keys = None
        self.bar_visible_until = 0
        self.menu_open = False
        self.pointer = None             # last pointer position over the window
        self.pointer_over_video = False
        self.cursor_moved = time.monotonic()
        self.cursor_hidden = False
        self.inhibit_cookie = 0
        self._volume_save = 0
        self.power = PowerHold()
        self.user_spu = None
        self.spu_title = None
        self._rescan_id = 0

        provider = Gtk.CssProvider()
        provider.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(), provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

        self._build_header()
        self.stack = Gtk.Stack(transition_type=Gtk.StackTransitionType.NONE)
        self.add(self.stack)
        self.stack.add_named(self._build_start(), "start")
        self.stack.add_named(self._build_video(), "video")

        self.connect("key-press-event", self.on_key)
        self.add_events(Gdk.EventMask.POINTER_MOTION_MASK)
        self.connect("motion-notify-event", self.on_motion)
        self.connect("window-state-event", self.on_window_state)
        self.connect("configure-event", self.on_configure)
        self._normal_size = (self.settings["width"], self.settings["height"])
        self._fs_switching = False
        self.connect("delete-event", self.on_delete)
        self.drag_dest_set(Gtk.DestDefaults.ALL, [], Gdk.DragAction.COPY)
        self.drag_dest_add_uri_targets()
        self.connect("drag-data-received", self.on_drop)

        self.monitor = Gio.VolumeMonitor.get()
        for sig in ("drive-changed", "drive-connected", "drive-disconnected",
                    "volume-added", "volume-removed", "mount-added",
                    "mount-removed", "volume-changed"):
            self.monitor.connect(sig, lambda *a: self.queue_rescan())

        self.show_all()
        self.apply_variant()
        self.show_start("discs")
        self.refresh_drives()
        GLib.timeout_add(250, self.tick)
        GLib.timeout_add_seconds(4, self.periodic_scan)
        if vlc is None:
            self.show_vlc_missing()

    # ---------------------------------------------------------------- UI
    def _build_header(self):
        hb = Gtk.HeaderBar(show_close_button=True)
        hb.set_title(_("Monterra Disc Player"))
        self.header = hb
        self.set_titlebar(hb)

        open_btn = Gtk.MenuButton()
        open_btn.set_tooltip_text(_("Open"))
        open_btn.add(Gtk.Image.new_from_icon_name(
            pick_icon(["document-open-symbolic", "monterra-disc-player-open-symbolic"]), Gtk.IconSize.BUTTON))
        pop = Gtk.Popover()
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, margin=6)
        for label, cb in ((_("Play Disc"), lambda *a: self.play_first_disc()),
                          (_("Open Folder …"), lambda *a: self.choose_folder()),
                          (_("Open Disc Image …"), lambda *a: self.choose_file("image")),
                          (_("Open Video File …"), lambda *a: self.choose_file("video"))):
            mb = Gtk.ModelButton(text=label)
            mb.connect("clicked", cb)
            box.pack_start(mb, False, False, 0)
        box.show_all()
        pop.add(box)
        open_btn.set_popover(pop)
        hb.pack_start(open_btn)

        self.eject_btn = Gtk.Button.new_from_icon_name(
            pick_icon(["media-eject-symbolic", "monterra-disc-player-eject-symbolic"]), Gtk.IconSize.BUTTON)
        self.eject_btn.set_tooltip_text(_("Eject"))
        self.eject_btn.connect("clicked", lambda *a: self.eject())
        hb.pack_start(self.eject_btn)

        menu_btn = Gtk.MenuButton()
        menu_btn.add(Gtk.Image.new_from_icon_name(
            pick_icon(["open-menu-symbolic", "monterra-disc-player-menu-symbolic"]), Gtk.IconSize.BUTTON))
        pop = Gtk.Popover()
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, margin=6)
        for label, cb in ((_("Preferences"), lambda *a: self.show_start("settings")),
                          (_("Keyboard Shortcuts"), lambda *a: self.show_start("keys")),
                          (_("About Monterra Disc Player"), lambda *a: self.show_about())):
            mb = Gtk.ModelButton(text=label)
            mb.connect("clicked", cb)
            box.pack_start(mb, False, False, 0)
        box.show_all()
        pop.add(box)
        menu_btn.set_popover(pop)
        hb.pack_end(menu_btn)

        fs = Gtk.Button.new_from_icon_name(
            pick_icon(["view-fullscreen-symbolic"]), Gtk.IconSize.BUTTON)
        fs.set_tooltip_text(_("Fullscreen"))
        fs.connect("clicked", lambda *a: self.toggle_fullscreen())
        hb.pack_end(fs)

    # ------------------------------------------------- start view (Monterra layout)
    def _build_start(self):
        outer = Gtk.Box()
        outer.get_style_context().add_class("mp-start")

        # sidebar: logo + sections, like the Monterra setup assistant
        self.sidebar = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        self.sidebar.get_style_context().add_class("mw-sidebar")
        self.sidebar.set_size_request(230, -1)
        brand = Gtk.Box(spacing=10, margin_bottom=18, margin_start=6)
        brand.pack_start(SvgImage(os.path.join(APP_DIR, "icons", ICON + ".svg"), 36), False, False, 0)
        brand.pack_start(mlabel(_("Monterra Disc Player"), "mw-brand", wrap=False), False, False, 0)
        self.sidebar.pack_start(brand, False, False, 0)
        self.nav = Gtk.ListBox(selection_mode=Gtk.SelectionMode.SINGLE)
        self.nav.get_style_context().add_class("mw-nav")
        self.nav_rows = {}
        for key, icon, text in (("now", "video", _("Now playing")),
                                ("discs", "dvd", _("Discs")),
                                ("settings", "settings", _("Preferences")),
                                ("keys", "keys", _("Keyboard Shortcuts"))):
            row = Gtk.ListBoxRow()
            row.key = key
            h = Gtk.Box(spacing=10)
            h.get_style_context().add_class("mw-step")
            h.pack_start(SvgImage(asset("card-%s.svg" % icon), 22), False, False, 0)
            lab = mlabel(text, wrap=False)
            lab.set_ellipsize(3)
            h.pack_start(lab, True, True, 0)
            row.add(h)
            row.text_label = lab
            self.nav.add(row)
            self.nav_rows[key] = row
        self.nav.connect("row-activated", self.on_nav)
        self.sidebar.pack_start(self.nav, False, False, 0)
        ver = mlabel("Version %s" % VERSION, "mw-foot", wrap=False)
        self.sidebar.pack_end(ver, False, False, 0)
        outer.pack_start(self.sidebar, False, False, 0)

        self.pages = Gtk.Stack(transition_type=Gtk.StackTransitionType.CROSSFADE,
                               transition_duration=160)
        self.pages.add_named(self._page_discs(), "discs")
        self.pages.add_named(self._page_settings(), "settings")
        self.pages.add_named(self._page_keys(), "keys")
        outer.pack_start(self.pages, True, True, 0)
        self.connect("style-updated", lambda *a: self.apply_variant())
        return outer

    def page_frame(self, title=None, desc=None):
        sc = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8, margin=30)
        box.set_margin_top(26)
        sc.add(box)
        if title:
            box.pack_start(mlabel(title, "mw-title"), False, False, 0)
        if desc:
            d = mlabel(desc, "mw-desc", width=80)
            d.set_margin_bottom(12)
            box.pack_start(d, False, False, 0)
        sc.body = box
        return sc

    def _page_discs(self):
        p = self.page_frame()
        self.hero_img = RoundedImage(asset("hero-light.jpg"), 720, radius=16, height=212)
        self.hero_img.set_halign(Gtk.Align.START)
        p.body.pack_start(self.hero_img, False, False, 6)
        self.hero = mlabel(_("Insert a DVD or Blu-ray"), "mw-title")
        p.body.pack_start(self.hero, False, False, 6)
        self.hero_sub = mlabel(_("The disc starts by itself as soon as the drive has read it."),
                               "mw-desc", width=86)
        p.body.pack_start(self.hero_sub, False, False, 0)

        self.error_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        self.error_box.get_style_context().add_class("mp-error")
        self.error_title = mlabel("", "mp-error-title")
        self.error_text = mlabel("", None, width=90)
        self.error_box.pack_start(self.error_title, False, False, 0)
        self.error_box.pack_start(self.error_text, False, False, 0)
        self.error_box.set_no_show_all(True)
        self.error_box.set_halign(Gtk.Align.START)
        self.error_box.set_size_request(720, -1)
        p.body.pack_start(self.error_box, False, False, 10)

        self.cards = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10, margin_top=10)
        self.cards.set_halign(Gtk.Align.START)
        self.cards.set_size_request(720, -1)
        p.body.pack_start(self.cards, False, False, 0)

        p.body.pack_start(mlabel(_("More sources"), "mw-card-title"), False, False, 16)
        grid = Gtk.Grid(column_spacing=14, row_spacing=14)
        grid.set_halign(Gtk.Align.START)
        for i, (icon, title, desc, cb) in enumerate((
                ("folder", _("Open Folder …"), _("A disc folder with VIDEO_TS or BDMV"),
                 lambda *a: self.choose_folder()),
                ("image", _("Open Disc Image …"), _("An ISO image of a DVD or Blu-ray"),
                 lambda *a: self.choose_file("image")),
                ("video", _("Open Video File …"), _("MKV, MP4 and other video files"),
                 lambda *a: self.choose_file("video")))):
            b = Gtk.Button()
            b.get_style_context().add_class("mw-card")
            v = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
            v.pack_start(SvgImage(asset("card-%s.svg" % icon), 40), False, False, 0)
            v.pack_start(mlabel(title, "mw-card-title", wrap=False), False, False, 0)
            v.pack_start(mlabel(desc, "mw-card-desc", width=26), False, False, 0)
            v.set_size_request(212, -1)
            b.add(v)
            b.connect("clicked", cb)
            grid.attach(b, i, 0, 1, 1)
        p.body.pack_start(grid, False, False, 0)
        return p

    def _row(self, icon, title, desc, control):
        row = Gtk.ListBoxRow(activatable=False, selectable=False)
        h = Gtk.Box(spacing=14)
        h.pack_start(SvgImage(asset("card-%s.svg" % icon), 36), False, False, 0)
        v = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2, valign=Gtk.Align.CENTER)
        v.pack_start(mlabel(title, "mw-card-title", width=44), False, False, 0)
        if desc:
            d = mlabel(desc, "mw-card-desc", width=60)
            v.pack_start(d, False, False, 0)
            row.desc = d
        h.pack_start(v, True, True, 0)
        if control is not None:
            control.set_valign(Gtk.Align.CENTER)
            h.pack_end(control, False, False, 0)
        row.add(h)
        return row

    def _page_settings(self):
        p = self.page_frame(_("Preferences"), _("Changes apply from the next playback."))
        s = self.settings
        lst = Gtk.ListBox(selection_mode=Gtk.SelectionMode.NONE)
        lst.get_style_context().add_class("mw-list")
        lst.set_halign(Gtk.Align.START)
        lst.set_size_request(720, -1)

        widths = Gtk.SizeGroup(mode=Gtk.SizeGroupMode.HORIZONTAL)

        def combo(key, extra):
            c = Gtk.ComboBoxText()
            widths.add_widget(c)
            for k, v in extra + LANGUAGES:
                c.append(k, v)
            c.set_active_id(s.get(key, "auto"))
            c.connect("changed", lambda w: (s.__setitem__(key, w.get_active_id()),
                                            save_settings(s)))
            return c

        def switch(key):
            sw = Gtk.Switch(active=bool(s.get(key)))
            sw.connect("notify::active", lambda w, p_: (s.__setitem__(key, w.get_active()),
                                                        save_settings(s)))
            return sw

        auto = [("auto", _("System language"))]
        lst.add(self._row("language", _("Menu language"),
                          _("Language of the disc menus, if the disc offers it."),
                          combo("menu_lang", auto)))
        lst.add(self._row("language", _("Audio language"),
                          _("Preferred audio track; otherwise the disc decides."),
                          combo("audio_lang", auto)))
        lst.add(self._row("language", _("Subtitles"),
                          _("Applies at the start of every title. During playback, switch with S or in the control bar."),
                          combo("sub_lang", [("off", _("Off")), ("disc", _("As set on the disc"))] + auto)))
        self.bdj_row = self._row("java", _("Blu-ray menus (BD-J)"), "", switch("bdj"))
        lst.add(self.bdj_row)
        lst.add(self._row("speed", _("Full power for Blu-rays"),
                          _("Switches the computer to the energy profile “Performance” while a Blu-ray plays, and back afterwards."),
                          switch("bd_power")))
        lst.add(self._row("autorun", _("Start a disc automatically when it is inserted"),
                          _("Only while Monterra Disc Player is open."), switch("autoplay")))
        p.body.pack_start(lst, False, False, 0)
        self.update_bdj_state()
        return p

    def update_bdj_state(self):
        d = getattr(self.bdj_row, "desc", None)
        if d is None:
            d = mlabel("", "mw-card-desc", width=60)
            self.bdj_row.get_child().get_children()[1].pack_start(d, False, False, 0)
            self.bdj_row.desc = d
        d.set_label(_("Java for Blu-ray menus: found") if bdj_available() else
                    _("Java for Blu-ray menus: missing (packages libbluray-bdj and default-jre)"))

    def _page_keys(self):
        p = self.page_frame(_("Keyboard Shortcuts"), None)
        ctrl = {"de": "Strg", "es": "Ctrl"}.get(LANG, "Ctrl")
        rows = [({"de": "Leertaste", "es": "Espacio"}.get(LANG, "Space"), _("Play / pause")),
                ("Enter", _("Select in disc menu")),
                ("← ↑ → ↓", _("Navigate in disc menu")),
                ("← →  ·  ⇧ 60 s", _("Seek 10 s (outside menus)")),
                ("↑ ↓", _("Volume (outside menus)")),
                ("Bild ↑ · Bild ↓" if LANG == "de" else "Page Up · Page Down",
                 _("Previous / next chapter")),
                ("M", _("Main menu of the disc")),
                ("P", _("Blu-ray pop-up menu")),
                ("A", _("Next audio track")),
                ("S", _("Next subtitles")),
                ("F · F11", _("Fullscreen on / off")),
                ("Esc", _("Leave fullscreen")),
                (ctrl + "+D", _("Play disc")),
                (ctrl + "+O", _("Open file")),
                (ctrl + "+E", _("Eject")),
                (ctrl + "+Q", _("Quit"))]
        lst = Gtk.ListBox(selection_mode=Gtk.SelectionMode.NONE)
        lst.get_style_context().add_class("mw-list")
        lst.set_halign(Gtk.Align.START)
        lst.set_size_request(720, -1)
        for key, text in rows:
            row = Gtk.ListBoxRow(activatable=False, selectable=False)
            h = Gtk.Box(spacing=14)
            k = mlabel(key, "mw-key", wrap=False, xalign=0.5)
            k.set_size_request(150, -1)
            h.pack_start(k, False, False, 0)
            h.pack_start(mlabel(text, None, width=60), True, True, 0)
            row.add(h)
            lst.add(row)
        p.body.pack_start(lst, False, False, 0)
        return p

    def apply_variant(self):
        """Light or dark Monterra look, taken from the active theme's text colour."""
        ctx = self.get_style_context()
        fg = ctx.get_color(Gtk.StateFlags.NORMAL)
        dark = (0.299 * fg.red + 0.587 * fg.green + 0.114 * fg.blue) > 0.5
        vs = "dark" if dark else "light"
        if getattr(self, "_variant", None) == vs:
            return
        self._variant = vs
        sc = self.sidebar.get_style_context()
        sc.remove_class("light" if dark else "dark")
        sc.add_class(vs)
        self.hero_img.set_path(asset("hero-%s.jpg" % vs))

    def on_nav(self, box, row):
        if row.key == "now":
            if self.current:
                self.stack.set_visible_child_name("video")
            return
        self.pages.set_visible_child_name(row.key)
        if row.key == "settings":
            self.update_bdj_state()

    def show_start(self, page="discs"):
        if self.current and self.player and self.player.is_playing():
            self.player.set_pause(1)
        self.stack.set_visible_child_name("start")
        self.pages.set_visible_child_name(page)
        self.nav.select_row(self.nav_rows[page])
        self.update_now_row()

    def update_now_row(self):
        row = self.nav_rows["now"]
        row.set_visible(bool(self.current))
        if self.current:
            row.text_label.set_label(self.current.get("label") or _("Now playing"))
            row.set_tooltip_text(_("Now playing"))

    def build_cards(self):
        for c in self.cards.get_children():
            self.cards.remove(c)
        playable = [d for d in self.discs if not d.empty]
        if not self.discs:
            self.hero.set_label(_("No optical drive found"))
            self.hero_sub.set_label(_("You can still play disc folders and disc images."))
        elif not playable:
            self.hero.set_label(_("Insert a DVD or Blu-ray"))
            self.hero_sub.set_label(_("The disc starts by itself as soon as the drive has read it."))
        else:
            self.hero.set_label(_("Ready to play"))
            self.hero_sub.set_label(_("Choose a disc or open a folder or image."))
        for d in self.discs:
            card = Gtk.Box(spacing=14)
            card.get_style_context().add_class("mw-card")
            icon = "empty" if d.empty else {"bluray": "bluray", "dvd": "dvd", "cd": "cd"}.get(d.kind, "empty")
            card.pack_start(SvgImage(asset("card-%s.svg" % icon), 48), False, False, 0)
            txt = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2, valign=Gtk.Align.CENTER)
            title = _("Drive is empty") if d.empty else (pretty_label(d.label) or d.kind_text())
            t = mlabel(title, "mw-card-title", wrap=False)
            t.set_ellipsize(3)
            sub = d.shown if d.empty else "%s · %s" % (d.kind_text(), d.shown)
            txt.pack_start(t, False, False, 0)
            txt.pack_start(mlabel(sub, "mw-card-desc", wrap=False), False, False, 0)
            card.pack_start(txt, True, True, 0)
            if not d.empty:
                ej = Gtk.Button.new_from_icon_name(
                    pick_icon(["media-eject-symbolic", "monterra-disc-player-eject-symbolic"]),
                    Gtk.IconSize.BUTTON)
                ej.set_tooltip_text(_("Eject"))
                ej.set_valign(Gtk.Align.CENTER)
                ej.connect("clicked", lambda b, dev=d.device: self.eject(dev))
                card.pack_end(ej, False, False, 0)
                if d.kind in ("dvd", "bluray", "cd"):
                    pb = Gtk.Button(label=_("Play"))
                    pb.get_style_context().add_class("suggested-action")
                    pb.get_style_context().add_class("mp-playbtn")
                    pb.set_valign(Gtk.Align.CENTER)
                    pb.connect("clicked", lambda b, disc=d: self.play_disc(disc))
                    card.pack_end(pb, False, False, 0)
            self.cards.pack_start(card, False, False, 0)
        self.cards.show_all()
        self.eject_btn.set_sensitive(bool(playable))

    def _build_video(self):
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        page.get_style_context().add_class("mp-videopage")
        self.video = VideoView()
        # an input window over the picture: pointer motion and the hidden pointer
        self.video_box = Gtk.EventBox(visible_window=False, above_child=True)
        self.video_box.add_events(Gdk.EventMask.ENTER_NOTIFY_MASK | Gdk.EventMask.LEAVE_NOTIFY_MASK)
        self.video_box.connect("enter-notify-event", lambda w, e: self._over_video(True))
        self.video_box.connect("leave-notify-event", lambda w, e: self._over_video(False))
        self.video_box.add(self.video)
        # in fullscreen the control bar floats over the picture
        self.fs_revealer = Gtk.Revealer(transition_type=Gtk.RevealerTransitionType.CROSSFADE,
                                        transition_duration=180, valign=Gtk.Align.END,
                                        halign=Gtk.Align.CENTER, margin_bottom=12)
        overlay = Gtk.Overlay()
        overlay.add(self.video_box)
        overlay.add_overlay(self.fs_revealer)
        page.pack_start(overlay, True, True, 0)
        self.bar_holder = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        page.pack_start(self.bar_holder, False, False, 0)
        self.bar = self._build_bar()
        self.bar_holder.pack_start(self.bar, False, False, 0)
        return page

    def _build_bar(self):
        bar = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        bar.get_style_context().add_class("mp-bar")

        seek_row = Gtk.Box(spacing=10)
        self.time_label = Gtk.Label(label="0:00", xalign=1)
        self.time_label.get_style_context().add_class("mp-time")
        self.len_label = Gtk.Label(label="0:00", xalign=0)
        self.len_label.get_style_context().add_class("mp-time")
        self.seek = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 1000, 1)
        self.seek.set_draw_value(False)
        self.seek.set_can_focus(False)
        self.seek.connect("button-press-event", self.on_seek_press)
        self.seek.connect("button-release-event", self.on_seek_release)
        self.seek.connect("change-value", self.on_seek_change)
        seek_row.pack_start(self.time_label, False, False, 0)
        seek_row.pack_start(self.seek, True, True, 0)
        seek_row.pack_start(self.len_label, False, False, 0)
        bar.pack_start(seek_row, False, False, 0)

        row = Gtk.Box(spacing=4)
        left = Gtk.Box(spacing=2)
        self.menu_btn = Gtk.Button(label=_("Main Menu"))
        self.menu_btn.get_style_context().add_class("mp-textbtn")
        self.menu_btn.set_can_focus(False)
        self.menu_btn.connect("clicked", lambda *a: self.go_menu())
        self.popup_btn = Gtk.Button(label=_("Pop-up Menu"))
        self.popup_btn.get_style_context().add_class("mp-textbtn")
        self.popup_btn.set_can_focus(False)
        self.popup_btn.connect("clicked", lambda *a: self.popup_menu())
        self.menu_btn.set_no_show_all(True)
        self.popup_btn.set_no_show_all(True)
        left.pack_start(self.menu_btn, False, False, 0)
        left.pack_start(self.popup_btn, False, False, 0)

        center = Gtk.Box(spacing=6)
        self.prev_btn = icon_button(["monterra-disc-player-previous-symbolic"], _("Previous Chapter"))
        self.prev_btn.connect("clicked", lambda *a: self.chapter(-1))
        self.play_btn = icon_button(["monterra-disc-player-pause-symbolic"], _("Play / Pause"), "mp-play")
        self.play_btn.connect("clicked", lambda *a: self.toggle_pause())
        self.next_btn = icon_button(["monterra-disc-player-next-symbolic"], _("Next Chapter"))
        self.next_btn.connect("clicked", lambda *a: self.chapter(1))
        self.stop_btn = icon_button(["monterra-disc-player-stop-symbolic"], _("Stop"))
        self.stop_btn.connect("clicked", lambda *a: self.stop())
        for w in (self.stop_btn, self.prev_btn, self.play_btn, self.next_btn):
            center.pack_start(w, False, False, 0)
        spacer = Gtk.Box()
        spacer.set_size_request(32, -1)
        center.pack_start(spacer, False, False, 0)

        right = Gtk.Box(spacing=2)
        self.audio_btn = self._menu_button(
            ["monterra-disc-player-audio-symbolic"], _("Audio"), self.fill_audio)
        self.sub_btn = self._menu_button(
            ["monterra-disc-player-subtitles-symbolic"], _("Subtitles"), self.fill_subs)
        self.chap_btn = self._menu_button(
            ["monterra-disc-player-chapters-symbolic"],
            _("Chapters and Titles"), self.fill_chapters)
        self.vol_btn = Gtk.VolumeButton()
        self.vol_btn.set_can_focus(False)
        self.vol_btn.set_value(self.settings["volume"] / 100.0)
        self.vol_btn.connect("value-changed", self.on_volume)
        fs = icon_button(["monterra-disc-player-fullscreen-symbolic"], _("Fullscreen"))
        fs.connect("clicked", lambda *a: self.toggle_fullscreen())
        self.fs_btn_img = fs.get_child()
        for w in (self.audio_btn, self.sub_btn, self.chap_btn, self.vol_btn, fs):
            right.pack_start(w, False, False, 0)

        row.pack_start(left, True, True, 0)
        row.set_center_widget(center)
        row.pack_end(right, False, False, 0)
        left.set_halign(Gtk.Align.START)
        bar.pack_start(row, False, False, 0)
        return bar

    def _menu_button(self, icons, tooltip, filler):
        btn = Gtk.Button()
        btn.set_can_focus(False)
        btn.set_relief(Gtk.ReliefStyle.NONE)
        btn.set_tooltip_text(tooltip)
        btn.add(Gtk.Image.new_from_icon_name(pick_icon(icons), Gtk.IconSize.BUTTON))
        btn.connect("clicked", lambda b: self.open_track_menu(b, filler))
        return btn

    def open_track_menu(self, btn, filler):
        self.menu_open = True
        pop = Gtk.Popover(relative_to=btn)
        pop.set_position(Gtk.PositionType.TOP)
        filler(pop)
        pop.connect("closed", lambda p_: (setattr(self, "menu_open", False),
                                          setattr(self, "cursor_moved", time.monotonic()),
                                          GLib.idle_add(p_.destroy)))
        pop.popup()

    # --------------------------------------------------------- drives
    def queue_rescan(self):
        if self._rescan_id:
            GLib.source_remove(self._rescan_id)
        self._rescan_id = GLib.timeout_add(700, self._do_rescan)

    def _do_rescan(self):
        self._rescan_id = 0
        self.refresh_drives()
        return False

    def periodic_scan(self):
        if self.stack.get_visible_child_name() == "start":
            self.refresh_drives()
        return True

    def refresh_drives(self):
        discs = scan_drives()
        keys = [d.key() for d in discs]
        if self.known_disc_keys == keys:
            return
        previous = self.known_disc_keys
        self.known_disc_keys = keys
        self.discs = discs
        self.build_cards()
        # Autoplay a newly inserted video disc
        if previous is not None and self.settings.get("autoplay") and \
                self.stack.get_visible_child_name() == "start":
            prev_set = set(previous)
            for d in discs:
                if d.kind in ("dvd", "bluray") and d.key() not in prev_set:
                    self.play_disc(d)
                    break

    def play_first_disc(self):
        self.refresh_drives()
        for d in self.discs:
            if d.kind in ("dvd", "bluray", "cd"):
                self.play_disc(d)
                return

    def play_disc(self, disc):
        self.play(disc.mrl(), disc.kind, pretty_label(disc.label) or disc.kind_text(),
                  device=disc.device)

    def eject(self, device=None):
        if device is None:
            if self.current and self.current.get("device"):
                device = self.current["device"]
            else:
                devs = [d.device for d in self.discs if not d.empty]
                if not devs:
                    return
                device = devs[0]
        if self.current and self.current.get("device") == device:
            self.stop()
        for drive in self.monitor.get_connected_drives():
            if drive.get_identifier("unix-device") == device and drive.can_eject():
                drive.eject_with_operation(Gio.MountUnmountFlags.NONE,
                                           Gtk.MountOperation.new(self), None,
                                           self._eject_done, device)
                return
        self._eject_cmd(device)

    def _eject_done(self, drive, res, device):
        try:
            drive.eject_with_operation_finish(res)
        except Exception:
            self._eject_cmd(device)
        self.queue_rescan()

    def _eject_cmd(self, device):
        if shutil.which("eject"):
            subprocess.Popen(["eject", device], stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL)
        self.queue_rescan()

    # ------------------------------------------------------- opening
    def choose_folder(self):
        dlg = Gtk.FileChooserNative.new(_("Open Folder …"), self,
                                        Gtk.FileChooserAction.SELECT_FOLDER,
                                        _("Open"), _("Cancel"))
        if self.settings.get("last_dir"):
            dlg.set_current_folder(self.settings["last_dir"])
        if dlg.run() == Gtk.ResponseType.ACCEPT:
            self.open_path(dlg.get_filename())

    def choose_file(self, what):
        title = _("Open Disc Image …") if what == "image" else _("Open Video File …")
        dlg = Gtk.FileChooserNative.new(title, self, Gtk.FileChooserAction.OPEN,
                                        _("Open"), _("Cancel"))
        flt = Gtk.FileFilter()
        if what == "image":
            flt.set_name(_("Disc images"))
            for p in ("*.iso", "*.ISO", "*.img", "*.IMG"):
                flt.add_pattern(p)
        else:
            flt.set_name(_("Video files"))
            flt.add_mime_type("video/*")
            for p in ("*.mkv", "*.mp4", "*.m2ts", "*.ts", "*.vob", "*.avi", "*.webm"):
                flt.add_pattern(p)
        dlg.add_filter(flt)
        if self.settings.get("last_dir"):
            dlg.set_current_folder(self.settings["last_dir"])
        if dlg.run() == Gtk.ResponseType.ACCEPT:
            self.open_path(dlg.get_filename())

    def open_path(self, path):
        if not path:
            return
        path = os.path.abspath(path)
        if os.path.exists(path):
            self.settings["last_dir"] = path if os.path.isdir(path) else os.path.dirname(path)
        if path.startswith("/dev/"):
            for d in scan_drives():
                if d.device == os.path.realpath(path) and d.kind in ("dvd", "bluray", "cd"):
                    self.play_disc(d)
                    return
            self.play("dvd://" + path, "dvd", os.path.basename(path), device=path)
            return
        if os.path.isdir(path):
            # A mounted disc: play from the device (needed for disc menus and
            # the system's copy-protection handling)
            for dev, mnt in read_mounts().items():
                if mnt == path and dev.startswith("/dev/sr"):
                    for d in scan_drives():
                        if d.device == dev and d.kind in ("dvd", "bluray"):
                            self.play_disc(d)
                            return
            kind, root = folder_kind(path)
            if not kind:
                self.show_error(_("This folder contains neither VIDEO_TS nor BDMV."), "")
                return
            name = os.path.basename(root.rstrip("/")) or root
            self.play(mrl_for("bluray" if kind == "bluray" else "dvd", root), kind,
                      pretty_label(name))
            return
        low = path.lower()
        base = os.path.basename(low)
        if base in ("video_ts.ifo", "index.bdmv"):
            self.open_path(os.path.dirname(path))
            return
        if low.endswith((".iso", ".img")):
            kind = sniff_image(path)
            name = os.path.splitext(os.path.basename(path))[0]
            self.play(mrl_for("bluray" if kind == "bluray" else "dvd", path), kind,
                      pretty_label(name))
            return
        self.play(Gio.File.new_for_path(path).get_uri(), "file", os.path.basename(path))

    def on_drop(self, widget, ctx, x, y, data, _info, _time):
        uris = data.get_uris()
        if uris:
            f = Gio.File.new_for_uri(uris[0])
            if f.get_path():
                self.open_path(f.get_path())

    # ------------------------------------------------------ playback
    def vlc_args(self):
        s = self.settings
        sys_lang = LANG if LANG in dict(LANGUAGES) else "en"

        def lang(v):
            code = sys_lang if v == "auto" else v
            return code if code == "en" else code + ",en"

        # --no-xlib and no hardware decoding: VLC's only graphics-card decoder here (VDPAU)
        # needs X11; pictures are handed over to VideoView anyway
        args = ["--quiet", "--no-xlib", "--avcodec-hw=none", "--no-video-title-show",
                "--no-snapshot-preview", "--freetype-font=Inter", "--no-stats",
                "--menu-language=" + lang(s["menu_lang"]),
                "--audio-language=" + lang(s["audio_lang"])]
        if s["sub_lang"] not in ("off", "disc"):
            args.append("--sub-language=" + lang(s["sub_lang"]))
        if not s.get("bdj", True):
            args.append("--no-bluray-menu")
        args += os.environ.get("MONTERRA_DISC_PLAYER_VLC_ARGS", "").split()
        return args

    def ensure_player(self):
        args = self.vlc_args()
        if self.player and args == self.instance_args:
            return True
        if self.player:
            self.player.stop()
            self.player.release()
            self.player = None
        if self.instance:
            self.instance.release()
        self.instance = vlc.Instance(args)
        if self.instance is None:
            # an option was refused (e.g. missing plugin) - start with the basics
            sys.stderr.write("monterra-disc-player: libVLC refused %s, retrying\n" % args)
            args = ["--quiet", "--no-xlib", "--avcodec-hw=none"]
            self.instance = vlc.Instance(args)
        if self.instance is None:
            return False
        self.instance_args = args
        self.player = self.instance.media_player_new()
        self.video.attach(self.player)
        em = self.player.event_manager()
        E = vlc.EventType
        em.event_attach(E.MediaPlayerTitleChanged,
                        lambda e: GLib.idle_add(self.on_title_changed))
        em.event_attach(E.MediaPlayerEncounteredError,
                        lambda e: GLib.idle_add(self.on_vlc_error))
        em.event_attach(E.MediaPlayerEndReached,
                        lambda e: GLib.idle_add(self.on_end))
        em.event_attach(E.MediaPlayerESSelected,
                        lambda e: GLib.idle_add(self._on_es_selected))
        em.event_attach(E.MediaPlayerVout,
                        lambda e: GLib.idle_add(self.on_title_changed))
        em.event_attach(E.MediaPlayerVout, lambda e: GLib.idle_add(self.video.update_info))
        return True

    def play(self, mrl, kind, label, device=None):
        if vlc is None:
            self.show_vlc_missing()
            return
        if not self.ensure_player():
            self.show_error(_("libVLC could not be started."),
                            _("Please install the missing parts in a terminal:") +
                            "\n" + FIX_COMMAND)
            return
        self.hide_error()
        self.player.stop()
        self.current = dict(kind=kind, label=label, device=device)
        self.titles, self.in_menu, self.played = [], False, False
        self.user_spu, self.spu_title = None, None
        self.stack.set_visible_child_name("video")
        self.video.clear()
        if self.video.failed:
            self.show_error(_("The video output (OpenGL) could not be started."),
                            _("Please check the graphics driver."))
            return
        media = self.instance.media_new(mrl)
        if kind == "bluray":
            # larger read buffer: Blu-ray drives pause briefly when they change speed or
            # layer, and VLC's default buffer of 0.3 s then runs dry - the picture stutters
            media.add_option(":disc-caching=%d" % BD_CACHING)
        if kind == "bluray" and self.settings.get("bd_power", True):
            self.power.hold()
        else:
            self.power.release()
        self.player.set_media(media)
        self.player.audio_set_volume(int(self.settings["volume"]))
        self.player.play()
        self.header.set_subtitle(label or None)
        self.update_now_row()
        self.menu_btn.set_visible(kind in ("dvd", "bluray"))
        self.popup_btn.set_visible(kind == "bluray")
        if kind == "bluray" and self.settings.get("bdj", True) and not bdj_available():
            GLib.timeout_add(1500, self.osd,
                             _("Blu-ray menus need Java. Without it, the main feature starts directly."),
                             6000)

    def stop(self):
        self.power.release()
        if self.player:
            self.player.stop()
        self.current = None
        self.video.clear()
        self.inhibit_idle(False)
        GLib.timeout_add(1000, give_back_memory)
        self.header.set_subtitle(None)
        if self.is_fs:
            self._fs_switching = True
            self.unfullscreen()
        self.show_start("discs")
        self.refresh_drives()
        self.build_cards()
        GLib.timeout_add(250, self._restore_size)

    def on_configure(self, win, event):
        # remember the normal window size (not maximized, not fullscreen, not while switching)
        if self._fs_switching:
            return False
        state = win.get_window().get_state() if win.get_window() else 0
        if not state & (Gdk.WindowState.FULLSCREEN | Gdk.WindowState.MAXIMIZED |
                        Gdk.WindowState.TILED):
            self._normal_size = self.get_size()
        return False

    def _restore_size(self):
        """Give the window its normal size back after stopping or leaving fullscreen: otherwise
        window manager and GTK may disagree on the height and the bottom of the window is cut."""
        win = self.get_window()
        if win is None:
            return False
        if win.get_state() & (Gdk.WindowState.FULLSCREEN | Gdk.WindowState.MAXIMIZED |
                              Gdk.WindowState.TILED):
            self.queue_resize()
            return False
        w, h = self._normal_size
        self.resize(max(w, 640), max(h, 420))
        self.queue_resize()
        return False

    def on_title_changed(self):
        if not self.player:
            return False
        try:
            self.titles = list(self.player.get_full_title_descriptions() or [])
        except Exception:
            self.titles = []
        self.update_menu_state()
        return False

    def update_menu_state(self):
        idx = self.player.get_title() if self.player else -1
        flags = 0
        if 0 <= idx < len(self.titles):
            flags = self.titles[idx].flags
        self.in_menu = bool(flags & 0x01)          # libvlc_title_menu

    def on_vlc_error(self):
        if not self.current:
            return False
        kind = self.current["kind"]
        self.stop()
        if kind == "cd":
            self.show_error(_("The disc could not be played."), "")
        elif kind in ("dvd", "bluray"):
            self.show_error(_("The disc could not be played."),
                            _("Most bought DVDs and Blu-rays are copy-protected. Monterra Disc Player contains no decryption of its own; it uses the libraries of your system, just like VLC. If the disc does not play in VLC either, your system lacks that support."))
        else:
            self.show_error(_("The file could not be played."), "")
        return False

    def on_end(self):
        if self.current:
            if not self.played:
                # VLC reports the end, not an error, for a file it cannot read at all
                return self.on_vlc_error()
            self.stop()
        return False

    def show_error(self, title, text):
        self.show_start("discs")
        self.error_title.set_label(title)
        self.error_text.set_label(text)
        self.error_text.set_visible(bool(text))
        self.error_box.show()
        self.error_title.show()

    def show_vlc_missing(self):
        self.show_error(_("libVLC is missing."),
                        _("Please install the missing parts in a terminal:") + "\n" +
                        FIX_COMMAND + "\n\n" + VLC_IMPORT_ERROR)
        self.error_text.set_selectable(True)

    def hide_error(self):
        self.error_box.hide()

    def go_menu(self):
        if not self.player or not self.current:
            return
        for i, t in enumerate(self.titles or list(self.player.get_full_title_descriptions() or [])):
            if t.flags & 0x01:
                self.player.set_title(i)
                self.osd(_("Main Menu"))
                return
        if self.current["kind"] == "dvd":
            self.player.set_title(0)

    def popup_menu(self):
        if self.player and self.current and self.current["kind"] == "bluray":
            self.player.navigate(vlc.NavigateMode.popup)
            self.popup_mode = 0.0 if self.popup_mode else time.monotonic()

    def menu_active(self):
        if self.in_menu:
            return True
        return bool(self.popup_mode) and time.monotonic() - self.popup_mode < 30

    def navigate(self, mode):
        if self.player:
            self.player.navigate(mode)
            if self.popup_mode:
                self.popup_mode = time.monotonic()

    def toggle_pause(self):
        if not self.player or not self.current:
            return
        if self.player.is_playing():
            self.player.set_pause(1)
            self.osd(_("Paused"))
        elif self.player.get_state() == vlc.State.Paused:
            self.player.set_pause(0)
        else:
            self.player.play()

    def chapter(self, step):
        if not self.player or not self.current:
            return
        if step > 0:
            self.player.next_chapter()
        else:
            if self.player.get_time() - self.chapter_start() > 3000:
                self.player.set_chapter(self.player.get_chapter())
            else:
                self.player.previous_chapter()
        GLib.timeout_add(400, self._osd_chapter)

    def chapter_start(self):
        try:
            chs = list(self.player.get_full_chapter_descriptions(-1) or [])
            c = self.player.get_chapter()
            if 0 <= c < len(chs):
                return chs[c].time_offset
        except Exception:
            pass
        return 0

    def _osd_chapter(self):
        if self.player:
            n = self.player.get_chapter_count()
            c = self.player.get_chapter()
            if n > 0 and c >= 0:
                self.osd("%s  %d / %d" % (_("Chapters"), c + 1, n))
        return False

    def seek_by(self, ms):
        if self.player and self.current and self.player.is_seekable():
            t = max(0, self.player.get_time() + ms)
            self.player.set_time(t)
            self.osd("%s / %s" % (fmt_time(t), fmt_time(self.player.get_length())))

    def on_volume(self, btn, value):
        self.settings["volume"] = int(round(value * 100))
        if self.player:
            self.player.audio_set_volume(self.settings["volume"])
        if self._volume_save:
            GLib.source_remove(self._volume_save)
        self._volume_save = GLib.timeout_add(800, self._save_volume)

    def _save_volume(self):
        self._volume_save = 0
        save_settings(self.settings)
        return False

    def change_volume(self, step):
        v = max(0, min(100, self.settings["volume"] + step))
        self.vol_btn.set_value(v / 100.0)
        self.osd(_("Volume %d %%") % v)

    def osd(self, text, timeout=1800):
        if not self.player or not self.current:
            return False
        try:
            h = self.player.video_get_size(0)[1]
        except Exception:
            h = 0
        h = h or 576
        M = vlc.VideoMarqueeOption
        p = self.player
        p.video_set_marquee_int(M.Enable, 1)
        p.video_set_marquee_int(M.Size, max(16, int(h / 20)))
        p.video_set_marquee_int(M.Position, 4 | 2)   # top right
        p.video_set_marquee_int(M.X, int(h / 24))
        p.video_set_marquee_int(M.Y, int(h / 24))
        p.video_set_marquee_int(M.Color, 0xFFFFFF)
        p.video_set_marquee_int(M.Opacity, 235)
        p.video_set_marquee_int(M.Timeout, timeout)
        p.video_set_marquee_string(M.Text, text)
        return False

    # ----------------------------------------------- track popovers
    @staticmethod
    def _name(raw):
        if isinstance(raw, bytes):
            raw = raw.decode("utf-8", "replace")
        return raw or ""

    def _fill(self, pop, sections):
        old = pop.get_child()
        if old:
            pop.remove(old)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, margin=6)
        scroller = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER,
                                      propagate_natural_height=True,
                                      max_content_height=420)
        scroller.add(box)
        first = True
        for heading, items in sections:
            if not items:
                continue
            if heading:
                if not first:
                    box.pack_start(Gtk.Separator(margin_top=4, margin_bottom=4), False, False, 0)
                lab = Gtk.Label(xalign=0, margin_start=8, margin_top=2)
                lab.set_markup("<b>%s</b>" % GLib.markup_escape_text(heading))
                box.pack_start(lab, False, False, 2)
            first = False
            for text, active, cb in items:
                mb = Gtk.ModelButton(text=text, role=Gtk.ButtonRole.RADIO, active=active)
                mb.connect("clicked", lambda b, f=cb: (f(), pop.popdown()))
                box.pack_start(mb, False, False, 0)
        if first:
            box.pack_start(Gtk.Label(label="–", margin=8), False, False, 0)
        pop.add(scroller)
        scroller.show_all()

    def fill_audio(self, pop):
        items = []
        if self.player:
            cur = self.player.audio_get_track()
            for tid, name in self.player.audio_get_track_description() or []:
                if tid < 0:
                    continue
                label = self._name(name) or _("Track %d") % tid
                items.append((label, tid == cur,
                              lambda t=tid, l=label: (self.player.audio_set_track(t),
                                                      self.osd(_("Audio: %s") % l))))
        self._fill(pop, [(None, items)])

    def fill_subs(self, pop):
        items = []
        if self.player:
            cur = self.player.video_get_spu()
            for tid, name in self.player.video_get_spu_description() or []:
                label = _("Off") if tid < 0 else (self._name(name) or _("Track %d") % tid)
                items.append((label, tid == cur,
                              lambda t=tid, l=label: (self.choose_spu(t),
                                                      self.osd(_("Subtitles: %s") % l))))
        self._fill(pop, [(None, items)])

    def fill_chapters(self, pop):
        chapters, titles = [], []
        if self.player:
            cur = self.player.get_chapter()
            try:
                chs = list(self.player.get_full_chapter_descriptions(-1) or [])
            except Exception:
                chs = []
            for i, c in enumerate(chs):
                name = self._name(c.name) or _("Chapter %d") % (i + 1)
                chapters.append(("%s   %s" % (name, fmt_time(c.time_offset)), i == cur,
                                 lambda n=i: self.player.set_chapter(n)))
            ct = self.player.get_title()
            for i, t in enumerate(self.titles):
                if t.flags & 0x01:
                    titles.append((_("Menu"), i == ct, lambda n=i: self.player.set_title(n)))
                    continue
                if t.duration and t.duration < 1000:
                    continue
                name = self._name(t.name) or _("Title %d") % i
                titles.append(("%s   %s" % (name, fmt_time(t.duration)), i == ct,
                               lambda n=i: self.player.set_title(n)))
        self._fill(pop, [(_("Chapters"), chapters),
                         (_("Titles") if len(titles) > 1 else None,
                          titles if len(titles) > 1 else [])])

    def cycle_audio(self):
        if not self.player:
            return
        tracks = [t for t in (self.player.audio_get_track_description() or []) if t[0] >= 0]
        if not tracks:
            return
        ids = [t[0] for t in tracks]
        cur = self.player.audio_get_track()
        nxt = tracks[(ids.index(cur) + 1) % len(ids)] if cur in ids else tracks[0]
        self.player.audio_set_track(nxt[0])
        self.osd(_("Audio: %s") % (self._name(nxt[1]) or _("Track %d") % nxt[0]))

    def choose_spu(self, tid):
        """Subtitle track picked by the user: kept until the next title starts."""
        self.user_spu = tid
        self.spu_title = self.player.get_title() if self.player else None
        if self.player:
            self.player.video_set_spu(tid)

    def _on_es_selected(self):
        if self.player and self.current:
            self.update_menu_state()
            self.enforce_subtitles()
        return False

    def enforce_subtitles(self):
        """Every title starts without subtitles (setting "Off"), even if the disc or VLC switch
        them on - VLC re-selects the subtitle track e.g. after a DVD menu, because DVD menus draw
        their button highlights with it. Not inside disc menus, so the highlights stay visible."""
        p = self.player
        if not p or not self.current or self.in_menu:
            return
        title = p.get_title()
        if title != self.spu_title:
            self.spu_title = title
            self.user_spu = None
        if self.user_spu is not None:
            want = self.user_spu
        elif self.settings.get("sub_lang", "off") == "off":
            want = -1
        else:
            return
        if p.video_get_spu() != want:
            p.video_set_spu(want)

    def cycle_subs(self):
        if not self.player:
            return
        tracks = list(self.player.video_get_spu_description() or [])
        if not tracks:
            return
        ids = [t[0] for t in tracks]
        cur = self.player.video_get_spu()
        nxt = tracks[(ids.index(cur) + 1) % len(ids)] if cur in ids else tracks[0]
        self.choose_spu(nxt[0])
        label = _("Off") if nxt[0] < 0 else (self._name(nxt[1]) or _("Track %d") % nxt[0])
        self.osd(_("Subtitles: %s") % label)

    # ------------------------------------------------------- seeking
    def on_seek_press(self, *a):
        self.dragging = True
        return False

    def on_seek_release(self, *a):
        self.dragging = False
        return False

    def on_seek_change(self, scale, _scroll, value):
        if self.player and self.current and self.player.is_seekable():
            self.player.set_position(max(0.0, min(1.0, value / 1000.0)))
        return False

    # --------------------------------------------------------- tick
    def tick(self):
        p = self.player
        if p and self.current:
            length = p.get_length()
            t = p.get_time()
            if t > 0:
                self.played = True
            self.update_menu_state()
            seekable = bool(p.is_seekable()) and length > 0 and not self.in_menu
            self.seek.set_sensitive(seekable)
            if not self.dragging:
                self.seek.set_value(p.get_position() * 1000 if seekable else 0)
            self.time_label.set_label(fmt_time(t) if seekable else "–:––")
            self.len_label.set_label(fmt_time(length) if seekable else "–:––")
            playing = p.is_playing()
            name = "monterra-disc-player-pause-symbolic" if playing else "monterra-disc-player-play-symbolic"
            img = self.play_btn.get_child()
            if img.get_icon_name()[0] != name:
                img.set_from_icon_name(name, Gtk.IconSize.BUTTON)
            has_chapters = p.get_chapter_count() > 1 and not self.in_menu
            self.prev_btn.set_sensitive(has_chapters)
            self.next_btn.set_sensitive(has_chapters)
            if self.popup_mode and time.monotonic() - self.popup_mode > 30:
                self.popup_mode = 0.0
            self.enforce_subtitles()
        self.inhibit_idle(bool(p and self.current and p.is_playing()))
        self.fs_autohide()
        self.cursor_autohide()
        return True

    # --------------------------------------------------- fullscreen
    def toggle_fullscreen(self):
        if self.is_fs:
            self._fs_switching = True
            self.unfullscreen()
        else:
            self.fullscreen_()

    def fullscreen_(self):
        # remember the normal size BEFORE the switch: while switching, the window reports the
        # screen size minus its shadow margins once, which is not its normal size
        win = self.get_window()
        if win is not None and not win.get_state() & (Gdk.WindowState.MAXIMIZED | Gdk.WindowState.TILED):
            self._normal_size = self.get_size()
        self._fs_switching = True
        Gtk.Window.fullscreen(self)

    def on_window_state(self, win, event):
        fs = bool(event.new_window_state & Gdk.WindowState.FULLSCREEN)
        if fs == self.is_fs:
            return False
        GLib.timeout_add(400, lambda: setattr(self, "_fs_switching", False) or False)
        self.is_fs = fs
        icon = "monterra-disc-player-restore-symbolic" if fs else "monterra-disc-player-fullscreen-symbolic"
        self.fs_btn_img.set_from_icon_name(icon,
                                           Gtk.IconSize.BUTTON)
        if fs:
            self.bar_holder.remove(self.bar)
            mon = self.get_display().get_monitor_at_window(self.get_window())
            self.bar.set_size_request(min(mon.get_geometry().width - 80, 1040), -1)
            self.fs_revealer.add(self.bar)
            self.bar_visible_until = time.monotonic() + 2.5
            self.fs_revealer.set_reveal_child(True)
        else:
            GLib.timeout_add(120, self._restore_size)
            self.fs_revealer.set_reveal_child(False)
            self.fs_revealer.remove(self.bar)
            self.bar.set_size_request(-1, -1)
            self.bar_holder.pack_start(self.bar, False, False, 0)
            self.bar.show_all()
            self.menu_btn.set_visible(bool(self.current and self.current["kind"] in ("dvd", "bluray")))
            self.popup_btn.set_visible(bool(self.current and self.current["kind"] == "bluray"))
        return False

    def on_motion(self, win, ev):
        pos = (int(ev.x_root), int(ev.y_root))
        if pos != self.pointer:
            self.pointer = pos
            self.cursor_moved = time.monotonic()
            self.bar_visible_until = self.cursor_moved + 2.5
            if self.cursor_hidden or (self.is_fs and not self.fs_revealer.get_reveal_child()):
                self.cursor_autohide()
                self.fs_autohide()
        return False

    def _over_video(self, over):
        self.pointer_over_video = over
        return False

    def cursor_autohide(self):
        """Hide the mouse pointer over the video after 3 s without movement."""
        win = self.video_box.get_window()
        if win is None:
            return
        hide = (self.current is not None and self.stack.get_visible_child_name() == "video"
                and not self.menu_open and self.pointer_over_video
                and time.monotonic() - self.cursor_moved > 3.0
                and (self.is_fs or self.is_active()))
        if hide != self.cursor_hidden:
            self.cursor_hidden = hide
            win.set_cursor(Gdk.Cursor.new_from_name(self.get_display(), "none") if hide else None)

    def fs_autohide(self):
        if not self.is_fs:
            return
        now = time.monotonic()
        near_bar = self.pointer is not None and self.pointer_over_video is False
        show = now < self.bar_visible_until or near_bar or self.menu_open \
            or not self.current or (self.player and not self.player.is_playing())
        if show != self.fs_revealer.get_reveal_child():
            self.fs_revealer.set_reveal_child(show)
            if show:
                self.menu_btn.set_visible(bool(self.current and self.current["kind"] in ("dvd", "bluray")))
                self.popup_btn.set_visible(bool(self.current and self.current["kind"] == "bluray"))

    def inhibit_idle(self, on):
        """No screen saver or screen lock while a film plays (VLC did this through its own
        video window, which the player no longer uses)."""
        app = self.get_application()
        if on and not self.inhibit_cookie and app is not None:
            self.inhibit_cookie = app.inhibit(self, Gtk.ApplicationInhibitFlags.IDLE |
                                              Gtk.ApplicationInhibitFlags.SUSPEND,
                                              _("A film is playing"))
        elif not on and self.inhibit_cookie and app is not None:
            app.uninhibit(self.inhibit_cookie)
            self.inhibit_cookie = 0

    # ------------------------------------------------------ keyboard
    def on_key(self, win, ev):
        k = Gdk.keyval_name(ev.keyval) or ""
        ctrl = bool(ev.state & Gdk.ModifierType.CONTROL_MASK)
        shift = bool(ev.state & Gdk.ModifierType.SHIFT_MASK)
        playing = self.current is not None
        if ctrl:
            if k in ("o", "O"):
                self.choose_file("image")
            elif k in ("d", "D"):
                self.play_first_disc()
            elif k in ("q", "Q"):
                self.close()
            elif k in ("e", "E"):
                self.eject()
            else:
                return False
            return True
        if k in ("F11", "f", "F"):
            self.toggle_fullscreen()
            return True
        if k == "Escape":
            if self.is_fs:
                self._fs_switching = True
                self.unfullscreen()
                return True
            if self.popup_mode:
                self.popup_mode = 0.0
            return False
        if not playing or self.stack.get_visible_child_name() != "video":
            return False
        menu = self.menu_active()
        N = vlc.NavigateMode
        if k in ("Up", "Down", "Left", "Right") and menu and not shift:
            self.navigate({"Up": N.up, "Down": N.down, "Left": N.left, "Right": N.right}[k])
            return True
        if k in ("Return", "KP_Enter"):
            self.navigate(N.activate)
            return True
        if k == "space":
            self.toggle_pause()
            return True
        if k == "Left":
            self.seek_by(-60000 if shift else -10000)
            return True
        if k == "Right":
            self.seek_by(60000 if shift else 10000)
            return True
        if k == "Up":
            self.change_volume(5)
            return True
        if k == "Down":
            self.change_volume(-5)
            return True
        if k in ("p", "P"):
            self.popup_menu()
            return True
        if k == "Page_Up":
            self.chapter(-1)
            return True
        if k == "Page_Down":
            self.chapter(1)
            return True
        if k in ("m", "M", "Home", "Menu"):
            if k == "Menu" and self.current["kind"] == "bluray":
                self.popup_menu()
            else:
                self.go_menu()
            return True
        if k in ("a", "A"):
            self.cycle_audio()
            return True
        if k in ("s", "S", "v", "V"):
            self.cycle_subs()
            return True
        return False

    # ------------------------------------------------------ dialogs
    def show_about(self):
        dlg = Gtk.AboutDialog(transient_for=self, modal=True)
        dlg.set_program_name(_("Monterra Disc Player"))
        dlg.set_version(VERSION)
        dlg.set_logo_icon_name(ICON)
        dlg.set_comments(_("DVD and Blu-ray player for the Monterra desktop.\nPlayback by libVLC."))
        dlg.set_license_type(Gtk.License.GPL_3_0)
        dlg.set_website("https://github.com/planetblogger/Monterra-Disc-Player")
        if vlc:
            dlg.set_version("%s · libVLC %s" % (VERSION, vlc.libvlc_get_version().decode()))
        dlg.connect("response", lambda d, r: d.destroy())
        dlg.show()

    # ------------------------------------------------------- misc
    def on_delete(self, *a):
        self.power.release()
        self.inhibit_idle(False)
        if self._volume_save:
            GLib.source_remove(self._volume_save)
            self._volume_save = 0
        self.settings["width"], self.settings["height"] = self._normal_size
        save_settings(self.settings)
        if self.player:
            self.player.stop()
            self.player.release()
            self.player = None
        if self.instance:
            self.instance.release()
            self.instance = None
        return False


class PlayerApp(Gtk.Application):
    def __init__(self):
        super().__init__(application_id=APP_ID,
                         flags=Gio.ApplicationFlags.HANDLES_OPEN)
        self.win = None

    def do_activate(self):
        if not self.win:
            self.win = PlayerWindow(self)
        self.win.present()

    def do_open(self, files, _n_files, _hint):
        self.do_activate()
        if files:
            path = files[0].get_path()
            if path:
                GLib.idle_add(self.win.open_path, path)


def notify(title, body):
    """Desktop notification - the player may have been started from the menu, without a terminal."""
    try:
        bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
        bus.call_sync("org.freedesktop.Notifications", "/org/freedesktop/Notifications",
                      "org.freedesktop.Notifications", "Notify",
                      GLib.Variant("(susssasa{sv}i)", (_("Monterra Disc Player"), 0, ICON, title,
                                                       body, [], {}, -1)),
                      None, Gio.DBusCallFlags.NONE, 3000, None)
    except GLib.Error:
        pass


def wayland_session(name):
    """True in a Wayland session; otherwise says why in the terminal and as a notification."""
    display = Gdk.Display.get_default()
    if display is not None and GObject.type_name(display.__gtype__) == "GdkWaylandDisplay":
        return True
    title = _("Monterra Disc Player needs a Wayland session.")
    body = _("Log out and choose Cinnamon (Wayland) on the login screen.")
    sys.stderr.write("%s: %s %s\n" % (name, title, body))
    notify(title, body)
    return False


def main():
    GLib.set_prgname("monterra-disc-player")
    GLib.set_application_name(_("Monterra Disc Player"))
    if not wayland_session("monterra-disc-player"):
        return 1
    app = PlayerApp()
    return app.run(sys.argv)


if __name__ == "__main__":
    sys.exit(main())
