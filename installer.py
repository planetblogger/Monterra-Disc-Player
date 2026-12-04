#!/usr/bin/env python3
# Monterra Disc Player – graphical installer in the style of the Monterra setup assistant.
# The work is done by install.sh (--password-stdin --steps); this window shows the
# choices and the progress. The password only goes to install.sh via stdin.
# License: GPL-3.0-or-later

import importlib.util
import os
import re
import subprocess
import sys
import threading

HERE = os.path.dirname(os.path.realpath(__file__))
_spec = importlib.util.spec_from_file_location("mplayer", os.path.join(HERE, "monterra-disc-player.py"))
mp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mp)

Gtk, Gdk, GLib = mp.Gtk, mp.Gdk, mp.GLib
mlabel, SvgImage, RoundedImage, asset = mp.mlabel, mp.SvgImage, mp.RoundedImage, mp.asset

INSTALLED_PY = os.path.expanduser("~/.local/share/monterra-disc-player/monterra-disc-player.py")
VLC_PKGS = ["python3-vlc", "libvlc5", "vlc-plugin-base", "vlc-plugin-video-output",
            "python3-gi-cairo", "librsvg2-common"]
BDJ_PKGS = ["libbluray-bdj"]

TEXTS = {
    "de": {
        "Install Monterra Disc Player": "Monterra Disc Player einrichten",
        "Welcome": "Willkommen", "Components": "Bestandteile", "Summary": "Übersicht",
        "Installation": "Installation", "Confirm": "Bestätigen", "Removal": "Entfernen",
        "Welcome to Monterra Disc Player": "Willkommen bei Monterra Disc Player",
        "The DVD and Blu-ray player for the Monterra desktop – with disc menus, audio tracks, subtitles and chapters. This assistant sets up everything it needs.":
            "Der DVD- und Blu-ray-Player für den Monterra-Desktop – mit Disc-Menüs, Tonspuren, Untertiteln und Kapiteln. Dieser Assistent richtet alles ein, was er braucht.",
        "Language": "Sprache",
        "Install or update": "Installieren oder aktualisieren",
        "Sets up the player and the packages it needs.": "Richtet den Player und die nötigen Pakete ein.",
        "Remove Monterra Disc Player": "Monterra Disc Player entfernen",
        "Removes the program, menu entry and settings.": "Entfernt Programm, Menüeintrag und Einstellungen.",
        "What should be set up?": "Was soll eingerichtet werden?",
        "Missing packages are installed from the Linux Mint software sources.":
            "Fehlende Pakete kommen aus den Paketquellen von Linux Mint.",
        "Playback with libVLC": "Wiedergabe mit libVLC",
        "Video library, picture output and disc menus for DVD and Blu-ray. Required.":
            "Videobibliothek, Bildausgabe und Disc-Menüs für DVD und Blu-ray. Erforderlich.",
        "Blu-ray menus (Java)": "Blu-ray-Menüs (Java)",
        "Most Blu-rays use Java menus. Without them, the main feature starts directly.":
            "Die meisten Blu-rays nutzen Java-Menüs. Ohne sie startet direkt der Hauptfilm.",
        "Open when a disc is inserted": "Beim Einlegen öffnen",
        "Monterra Disc Player starts as soon as you insert a video DVD or Blu-ray.":
            "Monterra Disc Player startet, sobald du eine Video-DVD oder Blu-ray einlegst.",
        "Program and menu entry": "Programm und Menüeintrag",
        "Monterra Disc Player under Sound & Video, with its own icon.":
            "Monterra Disc Player unter Multimedia, mit eigenem Symbol.",
        "installed": "installiert", "missing": "fehlt", "new": "neu",
        "Ready to install": "Bereit zur Installation",
        "Check your choice. You can change everything later in the player's preferences.":
            "Prüfe deine Auswahl. Alles lässt sich später in den Einstellungen des Players ändern.",
        "Packages to install": "Zu installierende Pakete",
        "none – everything is there": "keine – alles vorhanden",
        "Version": "Version",
        "Password for installing packages": "Passwort für die Paketinstallation",
        "Your password is only passed to sudo and is not stored.":
            "Dein Passwort geht nur an sudo und wird nicht gespeichert.",
        "Continue without installing packages": "Ohne Paketinstallation fortfahren",
        "Checking password …": "Passwort wird geprüft …",
        "Wrong password. Please try again.": "Falsches Passwort. Bitte noch einmal versuchen.",
        "Remove Monterra Disc Player?": "Monterra Disc Player entfernen?",
        "The program, its menu entry, the automatic opening and its settings are removed. The VLC packages stay installed.":
            "Programm, Menüeintrag, automatisches Öffnen und Einstellungen werden entfernt. Die VLC-Pakete bleiben installiert.",
        "Installing Monterra Disc Player …": "Monterra Disc Player wird installiert …",
        "Removing Monterra Disc Player …": "Monterra Disc Player wird entfernt …",
        "This only takes a moment.": "Das dauert nur einen Moment.",
        "Details": "Details",
        "Done!": "Fertig!",
        "Monterra Disc Player is ready. You will find it in the menu under Sound & Video.":
            "Monterra Disc Player ist bereit. Du findest ihn im Menü unter Multimedia.",
        "Monterra Disc Player has been removed.": "Monterra Disc Player wurde entfernt.",
        "Not everything worked": "Nicht alles hat geklappt",
        "The details show what went wrong.": "In den Details steht, was schiefging.",
        "Start Monterra Disc Player": "Monterra Disc Player starten",
        "Back": "Zurück", "Next": "Weiter", "Cancel": "Abbrechen", "Install": "Installieren",
        "Remove": "Entfernen", "Close": "Schließen",
        "Quit the installation?": "Installation abbrechen?",
    },
    "es": {
        "Install Monterra Disc Player": "Instalar Monterra Disc Player",
        "Welcome": "Bienvenida", "Components": "Componentes", "Summary": "Resumen",
        "Installation": "Instalación", "Confirm": "Confirmar", "Removal": "Eliminación",
        "Welcome to Monterra Disc Player": "Bienvenido a Monterra Disc Player",
        "The DVD and Blu-ray player for the Monterra desktop – with disc menus, audio tracks, subtitles and chapters. This assistant sets up everything it needs.":
            "El reproductor de DVD y Blu-ray para el escritorio Monterra, con menús de disco, pistas de audio, subtítulos y capítulos. Este asistente configura todo lo necesario.",
        "Language": "Idioma",
        "Install or update": "Instalar o actualizar",
        "Sets up the player and the packages it needs.": "Configura el reproductor y los paquetes necesarios.",
        "Remove Monterra Disc Player": "Eliminar Monterra Disc Player",
        "Removes the program, menu entry and settings.": "Elimina el programa, la entrada del menú y los ajustes.",
        "What should be set up?": "¿Qué se debe configurar?",
        "Missing packages are installed from the Linux Mint software sources.":
            "Los paquetes que faltan se instalan desde las fuentes de software de Linux Mint.",
        "Playback with libVLC": "Reproducción con libVLC",
        "Video library, picture output and disc menus for DVD and Blu-ray. Required.":
            "Biblioteca de vídeo, salida de imagen y menús de disco para DVD y Blu-ray. Necesario.",
        "Blu-ray menus (Java)": "Menús Blu-ray (Java)",
        "Most Blu-rays use Java menus. Without them, the main feature starts directly.":
            "La mayoría de los Blu-ray usan menús Java. Sin ellos empieza directamente la película.",
        "Open when a disc is inserted": "Abrir al insertar un disco",
        "Monterra Disc Player starts as soon as you insert a video DVD or Blu-ray.":
            "Monterra Disc Player se abre en cuanto insertas un DVD o Blu-ray de vídeo.",
        "Program and menu entry": "Programa y entrada del menú",
        "Monterra Disc Player under Sound & Video, with its own icon.":
            "Monterra Disc Player en Multimedia, con su propio icono.",
        "installed": "instalado", "missing": "falta", "new": "nuevo",
        "Ready to install": "Listo para instalar",
        "Check your choice. You can change everything later in the player's preferences.":
            "Revisa tu elección. Todo se puede cambiar después en las preferencias del reproductor.",
        "Packages to install": "Paquetes a instalar",
        "none – everything is there": "ninguno: todo está instalado",
        "Version": "Versión",
        "Password for installing packages": "Contraseña para instalar paquetes",
        "Your password is only passed to sudo and is not stored.":
            "Tu contraseña solo se pasa a sudo y no se guarda.",
        "Continue without installing packages": "Continuar sin instalar paquetes",
        "Checking password …": "Comprobando la contraseña …",
        "Wrong password. Please try again.": "Contraseña incorrecta. Inténtalo de nuevo.",
        "Remove Monterra Disc Player?": "¿Eliminar Monterra Disc Player?",
        "The program, its menu entry, the automatic opening and its settings are removed. The VLC packages stay installed.":
            "Se eliminan el programa, la entrada del menú, la apertura automática y los ajustes. Los paquetes de VLC siguen instalados.",
        "Installing Monterra Disc Player …": "Instalando Monterra Disc Player …",
        "Removing Monterra Disc Player …": "Eliminando Monterra Disc Player …",
        "This only takes a moment.": "Solo tarda un momento.",
        "Details": "Detalles",
        "Done!": "¡Listo!",
        "Monterra Disc Player is ready. You will find it in the menu under Sound & Video.":
            "Monterra Disc Player está listo. Lo encontrarás en el menú, en Multimedia.",
        "Monterra Disc Player has been removed.": "Monterra Disc Player se ha eliminado.",
        "Not everything worked": "No todo ha funcionado",
        "The details show what went wrong.": "Los detalles muestran qué falló.",
        "Start Monterra Disc Player": "Iniciar Monterra Disc Player",
        "Back": "Atrás", "Next": "Siguiente", "Cancel": "Cancelar", "Install": "Instalar",
        "Remove": "Eliminar", "Close": "Cerrar",
        "Quit the installation?": "¿Cancelar la instalación?",
    },
}

EXTRA_CSS = b"""
.mw-step { padding: 7px 10px; border-radius: 9px; }
.mw-step.current { background-color: alpha(@theme_selected_bg_color, 0.16); }
.mw-step.current label { font-weight: 700; }
.mw-step.todo label { opacity: 0.55; }
.mw-bubble { min-width: 22px; min-height: 22px; border-radius: 11px; font-size: 11px; font-weight: 700;
             background-color: alpha(@theme_fg_color, 0.10); }
.mw-step.current .mw-bubble { background-color: @theme_selected_bg_color; color: @theme_selected_fg_color; }
.mw-step.done .mw-bubble { background-color: alpha(@theme_selected_bg_color, 0.55); color: @theme_selected_fg_color; }
.mw-step.done label, .mw-step.todo .mw-bubble { opacity: 1; }
radiobutton.mw-card, button.mw-card { padding: 12px; }
.mw-card:checked, .mw-card:checked:hover { border-color: @theme_selected_bg_color;
           background-color: alpha(@theme_selected_bg_color, 0.12); }
.mw-badge { font-size: 10.5px; font-weight: 700; padding: 1px 8px; border-radius: 9px;
            background-color: @theme_selected_bg_color; color: @theme_selected_fg_color; }
.mw-badge.ok { background-color: alpha(#28C840, 0.18); color: #1E9E35; }
.mw-badge.missing { background-color: alpha(#FF9500, 0.20); color: #C26F00; }
.mw-bottom { padding: 14px 26px; border-top: 1px solid alpha(@theme_fg_color, 0.08); }
.mw-chip { padding: 3px 10px; border-radius: 10px; font-size: 12px;
           background-color: alpha(@theme_selected_bg_color, 0.14); }
.mw-sum-key { opacity: 0.65; }
.mw-sum-val { font-weight: 600; }
.mw-error { color: #E5484D; }
.mw-big-step { font-size: 14px; font-weight: 600; }
.mw-log { font-family: monospace; font-size: 11px; }
"""


def have_pkg(name):
    try:
        out = subprocess.run(["dpkg-query", "-W", "-f=${Status}", name],
                             capture_output=True, text=True, timeout=10).stdout
        return "install ok installed" in out
    except Exception:
        return False


OLD_INSTALLED_PY = os.path.expanduser("~/.local/share/monterra-player/monterra-player.py")


def installed_version():
    """Installed version – also of the old name "Monterra Player" (up to 1.2.3)."""
    for path in (INSTALLED_PY, OLD_INSTALLED_PY):
        try:
            m = re.search(r'^VERSION = "([^"]+)"', open(path, encoding="utf-8").read(), re.M)
            if m:
                return m.group(1)
        except OSError:
            pass
    return None


def autorun_active():
    try:
        out = subprocess.run(["gio", "mime", "x-content/video-dvd"], capture_output=True,
                             text=True, timeout=5).stdout
        first = out.split("\n")[0]
        return "monterra-disc-player.desktop" in first or "monterra-player.desktop" in first
    except Exception:
        return False


class Installer(Gtk.Window):
    def __init__(self, lang):
        super().__init__(title="Monterra Disc Player")
        self.lang = lang
        self.set_default_size(1000, 680)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_icon_from_file(os.path.join(HERE, "icons", "monterra-disc-player.svg"))
        self.running = False
        self.finished_ok = False
        self.proc = None
        self.c = {"mode": "install", "bdj": True, "autorun": True}
        self.connect("delete-event", self._on_delete)

        for css in (mp.CSS, EXTRA_CSS):
            prov = Gtk.CssProvider()
            prov.load_from_data(css)
            Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), prov,
                                                     Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        self.hb = Gtk.HeaderBar(show_close_button=True)
        self.set_titlebar(self.hb)
        self.root = Gtk.Box()
        self.root.get_style_context().add_class("mp-start")
        self.add(self.root)
        self.scan()
        self.build()
        self.show_all()
        self.show_page(self.cur)

    # ------------------------------------------------------------ state
    def t(self, s):
        return TEXTS.get(self.lang, {}).get(s, s)

    def scan(self):
        self.missing_vlc = [p for p in VLC_PKGS if not have_pkg(p)]
        self.missing_bdj = [p for p in BDJ_PKGS if not have_pkg(p)]
        fake = os.environ.get("MONTERRA_INSTALLER_FAKE_MISSING")    # test aid
        if fake:
            self.missing_vlc += [p for p in fake.split(",") if p not in BDJ_PKGS]
            self.missing_bdj += [p for p in fake.split(",") if p in BDJ_PKGS]
        self.old_version = installed_version()
        if self.old_version:
            self.c["autorun"] = autorun_active()

    def packages(self):
        return self.missing_vlc + (self.missing_bdj if self.c["bdj"] else [])

    def variant(self):
        fg = self.get_style_context().get_color(Gtk.StateFlags.NORMAL)
        return "dark" if (0.299 * fg.red + 0.587 * fg.green + 0.114 * fg.blue) > 0.5 else "light"

    def flow(self):
        if self.c["mode"] == "remove":
            return ["welcome", "remove", "run"]
        return ["welcome", "components", "summary", "run"]

    def step_title(self, k):
        return self.t({"welcome": "Welcome", "components": "Components", "summary": "Summary",
                       "remove": "Confirm",
                       "run": "Installation" if self.c["mode"] == "install" else "Removal"}[k])

    # ------------------------------------------------------------ layout
    def build(self):
        for ch in self.root.get_children():
            self.root.remove(ch)
        self.hb.set_title(self.t("Install Monterra Disc Player"))
        self.sidebar = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        self.sidebar.get_style_context().add_class("mw-sidebar")
        self.sidebar.get_style_context().add_class(self.variant())
        self.sidebar.set_size_request(230, -1)
        brand = Gtk.Box(spacing=10, margin_bottom=18, margin_start=6)
        brand.pack_start(SvgImage(os.path.join(HERE, "icons", "monterra-disc-player.svg"), 36), False, False, 0)
        brand.pack_start(mlabel("Monterra Disc Player", "mw-brand", wrap=False), False, False, 0)
        self.sidebar.pack_start(brand, False, False, 0)
        self.step_rows = []
        self.root.pack_start(self.sidebar, False, False, 0)

        right = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.stack = Gtk.Stack(transition_type=Gtk.StackTransitionType.CROSSFADE,
                               transition_duration=180)
        right.pack_start(self.stack, True, True, 0)
        bottom = Gtk.Box(spacing=10)
        bottom.get_style_context().add_class("mw-bottom")
        self.btn_cancel = Gtk.Button(label=self.t("Cancel"))
        self.btn_cancel.connect("clicked", lambda *a: self._on_delete())
        self.btn_back = Gtk.Button(label=self.t("Back"))
        self.btn_back.connect("clicked", lambda *a: self.go(-1))
        self.btn_next = Gtk.Button(label=self.t("Next"))
        self.btn_next.get_style_context().add_class("suggested-action")
        self.btn_next.connect("clicked", lambda *a: self.go(+1))
        self.btn_start = Gtk.Button(label=self.t("Start Monterra Disc Player"))
        self.btn_start.connect("clicked", lambda *a: self.start_player())
        self.btn_start.set_no_show_all(True)
        bottom.pack_start(self.btn_cancel, False, False, 0)
        bottom.pack_end(self.btn_next, False, False, 0)
        bottom.pack_end(self.btn_start, False, False, 0)
        bottom.pack_end(self.btn_back, False, False, 0)
        right.pack_start(bottom, False, False, 0)
        self.root.pack_start(right, True, True, 0)

        self.pages = {"welcome": self.page_welcome(), "components": self.page_components(),
                      "summary": self.page_summary(), "remove": self.page_remove(),
                      "run": self.page_run()}
        for k, w in self.pages.items():
            self.stack.add_named(w, k)
        self.root.show_all()
        self.show_page(getattr(self, "cur", "welcome"))

    def refresh_sidebar(self):
        for r in self.step_rows:
            self.sidebar.remove(r)
        self.step_rows = []
        fl = self.flow()
        idx = fl.index(self.cur)
        for i, k in enumerate(fl):
            row = Gtk.Box(spacing=10)
            row.get_style_context().add_class("mw-step")
            state = "done" if self.finished_ok else ("current" if i == idx else
                                                     "done" if i < idx else "todo")
            row.get_style_context().add_class(state)
            row.pack_start(mlabel("✓" if state == "done" else str(i + 1), "mw-bubble",
                                  wrap=False, xalign=0.5), False, False, 0)
            row.pack_start(mlabel(self.step_title(k), wrap=False), False, False, 0)
            self.sidebar.pack_start(row, False, False, 0)
            self.step_rows.append(row)
        self.sidebar.show_all()

    def show_page(self, key):
        self.cur = key
        if key == "summary":
            self.fill_summary()
        self.stack.set_visible_child_name(key)
        self.refresh_sidebar()
        i = self.flow().index(key)
        self.btn_back.set_visible(0 < i and key != "run")
        self.btn_cancel.set_visible(key != "run")
        ctx = self.btn_next.get_style_context()
        ctx.remove_class("destructive-action")
        if key == "summary":
            self.btn_next.set_label(self.t("Install"))
        elif key == "remove":
            self.btn_next.set_label(self.t("Remove"))
            ctx.add_class("destructive-action")
        elif key == "run":
            self.btn_next.set_label(self.t("Close"))
        else:
            self.btn_next.set_label(self.t("Next"))
        self.btn_next.set_sensitive(key != "run" or not self.running)

    def go(self, d):
        fl = self.flow()
        if self.cur == "run":
            if not self.running:
                Gtk.main_quit()
            return
        if d > 0 and self.cur in ("summary", "remove"):
            self.start_run()
            return
        i = max(0, min(len(fl) - 1, fl.index(self.cur) + d))
        self.show_page(fl[i])

    # ------------------------------------------------------------ pages
    def frame(self, title=None, desc=None):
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

    def page_welcome(self):
        p = self.frame()
        hero = RoundedImage(asset("hero-%s.jpg" % self.variant()), 680, radius=16, height=200)
        hero.set_halign(Gtk.Align.START)
        p.body.pack_start(hero, False, False, 6)
        p.body.pack_start(mlabel(self.t("Welcome to Monterra Disc Player"), "mw-title"), False, False, 6)
        p.body.pack_start(mlabel(self.t(
            "The DVD and Blu-ray player for the Monterra desktop – with disc menus, audio tracks, subtitles and chapters. This assistant sets up everything it needs."),
            "mw-desc", width=86), False, False, 0)
        lrow = Gtk.Box(spacing=12, margin_top=14, margin_bottom=10)
        lrow.pack_start(mlabel(self.t("Language"), "mw-card-title", wrap=False), False, False, 0)
        combo = Gtk.ComboBoxText()
        for code, name in (("de", "Deutsch"), ("en", "English"), ("es", "Español")):
            combo.append(code, name)
        combo.set_active_id(self.lang if self.lang in ("de", "en", "es") else "en")
        combo.connect("changed", self._on_lang)
        lrow.pack_start(combo, False, False, 0)
        p.body.pack_start(lrow, False, False, 0)

        grid = Gtk.Grid(column_spacing=14, row_spacing=14)
        group = None
        for i, (key, icon, title, desc) in enumerate((
                ("install", "install", "Install or update", "Sets up the player and the packages it needs."),
                ("remove", "remove", "Remove Monterra Disc Player", "Removes the program, menu entry and settings."))):
            rb = Gtk.RadioButton.new_from_widget(group)
            group = group or rb
            rb.set_mode(False)
            rb.get_style_context().add_class("mw-card")
            h = Gtk.Box(spacing=12)
            h.pack_start(SvgImage(asset("card-%s.svg" % icon), 44), False, False, 0)
            v = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3, valign=Gtk.Align.CENTER)
            v.pack_start(mlabel(self.t(title), "mw-card-title", width=30), False, False, 0)
            v.pack_start(mlabel(self.t(desc), "mw-card-desc", width=36), False, False, 0)
            h.pack_start(v, True, True, 0)
            h.set_size_request(300, -1)
            rb.add(h)
            rb.set_active(key == self.c["mode"])
            rb.connect("toggled", lambda b, k=key: b.get_active() and self._on_mode(k))
            if key == "remove" and not self.old_version:
                rb.set_sensitive(False)
            grid.attach(rb, i, 0, 1, 1)
        p.body.pack_start(grid, False, False, 0)
        return p

    def _on_lang(self, combo):
        code = combo.get_active_id()
        if code and code != self.lang:
            self.lang = code
            GLib.idle_add(self.build)

    def _on_mode(self, key):
        self.c["mode"] = key
        self.refresh_sidebar()

    def badge(self, text, cls):
        b = mlabel(text, "mw-badge " + cls, wrap=False, xalign=0.5)
        b.set_valign(Gtk.Align.CENTER)
        return b

    def comp_row(self, icon, title, desc, status, control):
        row = Gtk.ListBoxRow(activatable=False, selectable=False)
        h = Gtk.Box(spacing=14)
        h.pack_start(SvgImage(asset("card-%s.svg" % icon), 40), False, False, 0)
        v = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3, valign=Gtk.Align.CENTER)
        top = Gtk.Box(spacing=8)
        top.pack_start(mlabel(title, "mw-card-title", wrap=False), False, False, 0)
        if status:
            top.pack_start(self.badge(*status), False, False, 0)
        v.pack_start(top, False, False, 0)
        v.pack_start(mlabel(desc, "mw-card-desc", width=62), False, False, 0)
        h.pack_start(v, True, True, 0)
        if control is not None:
            control.set_valign(Gtk.Align.CENTER)
            h.pack_end(control, False, False, 0)
        row.add(h)
        return row

    def page_components(self):
        p = self.frame(self.t("What should be set up?"),
                       self.t("Missing packages are installed from the Linux Mint software sources."))
        lst = Gtk.ListBox(selection_mode=Gtk.SelectionMode.NONE)
        lst.get_style_context().add_class("mw-list")
        lst.set_size_request(680, -1)
        lst.set_halign(Gtk.Align.START)

        def st(missing):
            return (self.t("missing"), "missing") if missing else (self.t("installed"), "ok")

        if self.old_version and self.old_version != mp.VERSION:
            app_status = ("%s → %s" % (self.old_version, mp.VERSION), "")
        elif self.old_version:
            app_status = (self.t("installed") + " · " + mp.VERSION, "ok")
        else:
            app_status = (self.t("new") + " · " + mp.VERSION, "")
        lst.add(self.comp_row("install", self.t("Program and menu entry"),
                              self.t("Monterra Disc Player under Sound & Video, with its own icon."),
                              app_status, None))
        req = Gtk.Switch(active=True, sensitive=False)
        lst.add(self.comp_row("vlc", self.t("Playback with libVLC"),
                              self.t("Video library, picture output and disc menus for DVD and Blu-ray. Required."),
                              st(self.missing_vlc), req))
        sw = Gtk.Switch(active=self.c["bdj"] or not self.missing_bdj)
        sw.set_sensitive(bool(self.missing_bdj))
        sw.connect("notify::active", lambda w, _p: self.c.__setitem__("bdj", w.get_active()))
        lst.add(self.comp_row("java", self.t("Blu-ray menus (Java)"),
                              self.t("Most Blu-rays use Java menus. Without them, the main feature starts directly."),
                              st(self.missing_bdj), sw))
        sw2 = Gtk.Switch(active=self.c["autorun"])
        sw2.connect("notify::active", lambda w, _p: self.c.__setitem__("autorun", w.get_active()))
        lst.add(self.comp_row("autorun", self.t("Open when a disc is inserted"),
                              self.t("Monterra Disc Player starts as soon as you insert a video DVD or Blu-ray."),
                              None, sw2))
        p.body.pack_start(lst, False, False, 0)
        return p

    def page_summary(self):
        p = self.frame(self.t("Ready to install"),
                       self.t("Check your choice. You can change everything later in the player's preferences."))
        self.sum_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        p.body.pack_start(self.sum_box, False, False, 0)
        self.pw = self.password_box()
        p.body.pack_start(self.pw, False, False, 0)
        return p

    def fill_summary(self):
        for ch in self.sum_box.get_children():
            self.sum_box.remove(ch)
        h = Gtk.Box(spacing=24)
        img = RoundedImage(asset("hero-%s.jpg" % self.variant()), 250, radius=12, height=150)
        img.set_valign(Gtk.Align.START)
        h.pack_start(img, False, False, 0)
        g = Gtk.Grid(column_spacing=18, row_spacing=8)
        yes = {"de": "ja", "es": "sí"}.get(self.lang, "yes")
        no = {"de": "nein", "es": "no"}.get(self.lang, "no")
        rows = [(self.t("Version"), mp.VERSION if not self.old_version or self.old_version == mp.VERSION
                 else "%s → %s" % (self.old_version, mp.VERSION)),
                (self.t("Blu-ray menus (Java)"), yes if (self.c["bdj"] or not self.missing_bdj) else no),
                (self.t("Open when a disc is inserted"), yes if self.c["autorun"] else no)]
        for i, (k, v) in enumerate(rows):
            g.attach(mlabel(k, "mw-sum-key", wrap=False), 0, i, 1, 1)
            g.attach(mlabel(v, "mw-sum-val", wrap=False), 1, i, 1, 1)
        h.pack_start(g, False, False, 0)
        self.sum_box.pack_start(h, False, False, 0)
        self.sum_box.pack_start(mlabel(self.t("Packages to install"), "mw-card-title"), False, False, 8)
        fb = Gtk.FlowBox(selection_mode=Gtk.SelectionMode.NONE, max_children_per_line=4,
                         column_spacing=6, row_spacing=6)
        pk = self.packages()
        for name in pk or [self.t("none – everything is there")]:
            chip = Gtk.Box(spacing=6)
            chip.get_style_context().add_class("mw-chip")
            chip.pack_start(mlabel(name, wrap=False), False, False, 0)
            fb.add(chip)
        fb.set_size_request(680, -1)
        fb.set_halign(Gtk.Align.START)
        self.sum_box.pack_start(fb, False, False, 0)
        self.sum_box.show_all()
        self.pw.set_visible(bool(pk))
        if pk:
            GLib.idle_add(self.pw.entry.grab_focus)

    def password_box(self):
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8, margin_top=18)
        box.pack_start(mlabel("🔒  " + self.t("Password for installing packages"), "mw-card-title"), False, False, 0)
        box.pack_start(mlabel(self.t("Your password is only passed to sudo and is not stored."),
                              "mw-card-desc", width=80), False, False, 0)
        entry = Gtk.Entry(visibility=False, input_purpose=Gtk.InputPurpose.PASSWORD)
        entry.set_size_request(320, -1)
        entry.set_halign(Gtk.Align.START)
        entry.connect("activate", lambda *a: self.go(+1))
        box.pack_start(entry, False, False, 0)
        err = mlabel("", "mw-error")
        box.pack_start(err, False, False, 0)
        skip = Gtk.CheckButton(label=self.t("Continue without installing packages"))
        skip.connect("toggled", lambda b: entry.set_sensitive(not b.get_active()))
        box.pack_start(skip, False, False, 0)
        box.entry, box.err, box.skip = entry, err, skip
        box.set_no_show_all(True)
        for w in (box.get_children()):
            w.show_all()
        return box

    def page_remove(self):
        p = self.frame(self.t("Remove Monterra Disc Player?"))
        h = Gtk.Box(spacing=18)
        h.pack_start(SvgImage(asset("card-remove.svg"), 56), False, False, 0)
        h.pack_start(mlabel(self.t(
            "The program, its menu entry, the automatic opening and its settings are removed. The VLC packages stay installed."),
            "mw-desc", width=74), False, False, 0)
        p.body.pack_start(h, False, False, 0)
        return p

    def page_run(self):
        p = self.frame()
        self.run_icon = SvgImage(asset("card-install.svg"), 64)
        self.run_icon.set_halign(Gtk.Align.START)
        p.body.pack_start(self.run_icon, False, False, 4)
        self.run_title = mlabel("", "mw-title")
        p.body.pack_start(self.run_title, False, False, 4)
        self.run_desc = mlabel(self.t("This only takes a moment."), "mw-desc", width=80)
        p.body.pack_start(self.run_desc, False, False, 0)
        self.run_bar = Gtk.ProgressBar()
        self.run_bar.set_size_request(620, -1)
        self.run_bar.set_halign(Gtk.Align.START)
        self.run_bar.set_margin_top(18)
        p.body.pack_start(self.run_bar, False, False, 0)
        self.run_step = mlabel("", "mw-big-step", width=80)
        p.body.pack_start(self.run_step, False, False, 6)
        self.run_fail = mlabel("", "mw-error", width=80)
        p.body.pack_start(self.run_fail, False, False, 0)
        exp = Gtk.Expander(label=self.t("Details"))
        exp.set_margin_top(8)
        sw = Gtk.ScrolledWindow()
        sw.set_size_request(680, 200)
        self.run_log = Gtk.TextView(editable=False, cursor_visible=False, monospace=True,
                                    wrap_mode=Gtk.WrapMode.WORD_CHAR)
        self.run_log.get_style_context().add_class("mw-log")
        sw.add(self.run_log)
        exp.add(sw)
        p.body.pack_start(exp, False, False, 0)
        self.run_scroll = sw
        return p

    # ------------------------------------------------------------ run
    def check_password(self, pw):
        try:
            r = subprocess.run(["sudo", "-S", "-k", "-p", "", "-v"], input=pw + "\n", text=True,
                               capture_output=True, timeout=20)
            return r.returncode == 0
        except (OSError, subprocess.TimeoutExpired):
            return False

    def start_run(self):
        pw = ""
        inst = self.c["mode"] == "install"
        if inst and self.packages() and not self.pw.skip.get_active():
            pw = self.pw.entry.get_text()
            self.pw.err.set_text(self.t("Checking password …"))
            while Gtk.events_pending():
                Gtk.main_iteration()
            if not pw or not self.check_password(pw):
                self.pw.err.set_text(self.t("Wrong password. Please try again."))
                self.pw.entry.grab_focus()
                self.pw.entry.select_region(0, -1)
                return
            self.pw.err.set_text("")
        self.show_page("run")
        self.running = True
        self.btn_next.set_sensitive(False)
        self.run_title.set_text(self.t("Installing Monterra Disc Player …") if inst
                                else self.t("Removing Monterra Disc Player …"))
        self.total = (1 if self.packages() and pw else 0) + 4 if inst else 1
        self.done = 0
        self.failed = []
        self.run_bar.set_fraction(0.03)
        args = ["bash", os.path.join(HERE, "install.sh"), "--steps", "--lang=" + self.lang]
        if inst:
            args += ["--yes", "--password-stdin", "--bdj=" + ("yes" if self.c["bdj"] else "no"),
                     "--autorun=" + ("yes" if self.c["autorun"] else "no")]
        else:
            args += ["--remove"]
        env = dict(os.environ, LANG=os.environ.get("LANG", "C.UTF-8"))
        self.proc = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=subprocess.STDOUT, text=True, bufsize=1, env=env, cwd=HERE)
        try:
            self.proc.stdin.write(pw + "\n")
            self.proc.stdin.close()
        except OSError:
            pass
        pw = ""
        self.pw.entry.set_text("")
        threading.Thread(target=self._reader, daemon=True).start()

    def _reader(self):
        for line in self.proc.stdout:
            GLib.idle_add(self._on_line, line.rstrip("\n"))
        self.proc.wait()
        GLib.idle_add(self._on_finished, self.proc.returncode)

    def _on_line(self, line):
        if line.startswith("@@STEP "):
            self.done += 1
            self.run_step.set_text(line[7:])
            self.run_bar.set_fraction(min(0.95, self.done / (self.total + 1)))
        elif line.startswith("@@FAIL "):
            self.failed.append(line[7:])
        elif line.startswith("@@DONE"):
            pass
        else:
            buf = self.run_log.get_buffer()
            buf.insert(buf.get_end_iter(), line + "\n")
            adj = self.run_scroll.get_vadjustment()
            GLib.idle_add(lambda: adj.set_value(adj.get_upper()) or False)
        return False

    def _on_finished(self, code):
        self.running = False
        self.btn_next.set_sensitive(True)
        self.btn_next.set_label(self.t("Close"))
        self.run_bar.set_fraction(1.0)
        self.run_step.set_text("")
        inst = self.c["mode"] == "install"
        if self.failed or code not in (0, None):
            self.run_icon.path = asset("card-warning.svg")
            self.run_title.set_text(self.t("Not everything worked"))
            self.run_desc.set_text(self.t("The details show what went wrong."))
            self.run_fail.set_text("\n".join("• " + f for f in self.failed))
        else:
            self.run_icon.path = asset("card-done.svg")
            self.run_title.set_text(self.t("Done!"))
            self.run_desc.set_text(self.t("Monterra Disc Player is ready. You will find it in the menu under Sound & Video.")
                                   if inst else self.t("Monterra Disc Player has been removed."))
            self.finished_ok = True
            self.run_bar.hide()
            if inst:
                self.btn_start.show()
        self.run_icon._load()
        self.refresh_sidebar()
        return False

    def start_player(self):
        exe = os.path.expanduser("~/.local/bin/monterra-disc-player")
        try:
            subprocess.Popen([exe], start_new_session=True, stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL)
        except OSError:
            pass
        Gtk.main_quit()

    def _on_delete(self, *a):
        if self.running:
            d = Gtk.MessageDialog(transient_for=self, modal=True, message_type=Gtk.MessageType.QUESTION,
                                  buttons=Gtk.ButtonsType.YES_NO, text=self.t("Quit the installation?"))
            r = d.run()
            d.destroy()
            if r != Gtk.ResponseType.YES:
                return True
            if self.proc:
                self.proc.terminate()
        Gtk.main_quit()
        return False


def main():
    lang = mp.LANG
    for a in sys.argv[1:]:
        if a.startswith("--lang="):
            lang = a.split("=", 1)[1][:2]
    GLib.set_prgname("monterra-disc-player-installer")
    win = Installer(lang)
    win.connect("destroy", lambda *a: Gtk.main_quit())
    Gtk.main()


if __name__ == "__main__":
    main()
