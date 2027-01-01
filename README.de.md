# Monterra Disc Player

> **English:** [README.md](README.md) · **Español:** [README.es.md](README.es.md)

Ein DVD- und Blu-ray-Player im **Monterra**-Stil – mit Disc-Menüs, Tonspuren, Untertiteln, Kapiteln und Vollbild. Ein eigenständiges Programm zum [Monterra-Theme](https://github.com/planetblogger/Monterra) für Linux Mint / Cinnamon – **nicht** Teil des Monterra-Pakets, und es läuft auch mit jedem anderen Theme. Wiedergabe mit libVLC.

![Monterra Disc Player](previews/monterra-disc-player.jpg)

> **Nur für Linux Mint 27 Cinnamon (Wayland).** Alle Apps der Monterra-Serie sind ausschließlich für Linux Mint 27 Cinnamon (Wayland) entwickelt und optimiert. Es gibt keinen X11-Support mehr.

Gemacht für die **Wayland-Sitzung von Linux Mint 27** (Cinnamon 6.8). X11 wird nicht unterstützt – auf dem Anmeldebildschirm **Cinnamon (Wayland)** wählen.

## Galerie

| **Hell und dunkel** | |
|---|---|
| <img src="previews/start-light.jpg" alt="Startseite, hell"> | <img src="previews/start-dark.jpg" alt="Startseite, dunkel"> |
| **Disc-Menüs** | **Kapitel, Tonspuren und Untertitel** |
| <img src="previews/dvd-menu.jpg" alt="DVD-Menü"> | <img src="previews/chapters.jpg" alt="Kapitel"> |
| **Vollbild** | **Einstellungen** |
| <img src="previews/fullscreen.jpg" alt="Vollbild"> | <img src="previews/settings.jpg" alt="Einstellungen"> |
| **Einrichtungs-Assistent** | |
| <img src="previews/installer.jpg" alt="Einrichtungs-Assistent"> | |

*Die Bilder zeigen „The Quiet Horizon“, einen kurzen fiktiven Demofilm, der eigens für dieses Projekt gezeichnet wurde.*

## Funktionen

- **Disc-Menüs:** DVD-Menüs (libdvdnav) und Blu-ray-Menüs – HDMV und BD-J/Java (libbluray). Bedienung mit Pfeiltasten und Enter.
- **Hauptmenü und Pop-up-Menü:** Knöpfe in der Steuerleiste, Tasten **M** und **P**.
- **Tonspur, Untertitel, Kapitel und Titel:** Auswahl in der Steuerleiste; Tasten **A** / **S** schalten weiter.
- **Untertitel standardmäßig aus:** Jeder Titel startet ohne Untertitel – auch wenn die Disc sie einschaltet. Mit **S** oder über die Steuerleiste einschalten (gilt bis zum nächsten Titel), oder „Wie auf der Disc vorgegeben“ bzw. eine feste Sprache wählen.
- **Laufwerkserkennung:** Eingelegte Discs erscheinen auf der Startseite und starten auf Wunsch von selbst; Auswerfen per Knopf oder **Strg+E**.
- **Ordner, Abbilder und Dateien:** `VIDEO_TS`- und `BDMV`-Ordner, `.iso`-Abbilder (DVD oder Blu-ray wird erkannt) sowie normale Videodateien wie MKV oder MP4. Auch per Drag-and-drop.
- **Wayland-nativ:** Der Player zeichnet das Bild selbst mit OpenGL – scharf, im richtigen Seitenverhältnis (auch bei 16:9-DVDs) und bei Bedarf mit schwarzen Rändern. Bildschirmschoner und Bildschirmsperre bleiben aus, solange ein Film läuft. Das Decodieren übernimmt der Prozessor.
- **Vollbild** mit eingeblendeter Steuerleiste, die sich nach kurzer Zeit ausblendet; der Mauszeiger verschwindet nach drei Sekunden.
- **Flüssige Blu-rays:** Ein Lesepuffer von 2 Sekunden überbrückt kurze Pausen des Laufwerks, und während einer Blu-ray schaltet der Rechner auf das Energieprofil „Leistung“ – danach gilt wieder das vorherige Profil (Einstellung „Volle Leistung bei Blu-rays“, braucht power-profiles-daemon). Andere Programme werden nicht beendet.
- **Sprachen der Disc:** Menü- und Tonsprache einstellbar (Standard: Systemsprache).
- **Monterra-Layout:** Seitenleiste mit Bereichen, Hero-Bild und Karten – hell oder dunkel passend zum Theme, Akzentfarbe aus dem Theme.

## Installation

```bash
bash install.sh
```

Es öffnet sich ein Einrichtungs-Assistent im Monterra-Stil: Er zeigt, welche Pakete schon da sind (libVLC, Java für Blu-ray-Menüs), installiert fehlende nach Eingabe deines Passworts und richtet auf Wunsch das automatische Öffnen beim Einlegen einer Disc ein. Danach steht Monterra Disc Player im Menü unter **Multimedia**.

Der Installer läuft nur in einer Wayland-Sitzung; außerhalb erklärt er, was zu tun ist, und installiert nichts. Mit `bash install.sh --text` läuft die Installation im Terminal. Entfernen: im Assistenten „Monterra Disc Player entfernen“ oder `bash install.sh --remove`.

### Ohne Rückfragen

```bash
bash install.sh --text --yes --autorun=yes --bdj=yes --lang=de
```

`--autorun=yes|no` öffnet den Player beim Einlegen einer Video-Disc, `--bdj=yes|no` installiert Java für Blu-ray-Menüs, `--lang=de|en|es` wählt die Sprache des Installers.

Verwendete Pakete: `python3-vlc libvlc5 vlc-plugin-base python3-gi-cairo librsvg2-common`, optional `libbluray-bdj`.

## Tastenkürzel

| Taste | Funktion |
|---|---|
| Leertaste | Wiedergabe / Pause |
| Pfeiltasten, Enter | Im Disc-Menü bewegen und auswählen |
| ← / → (⇧: 60 s) | 10 s springen (außerhalb von Menüs) |
| ↑ / ↓ | Lautstärke (außerhalb von Menüs) |
| Bild ↑ / Bild ↓ | Vorheriges / nächstes Kapitel |
| M | Hauptmenü der Disc |
| P | Pop-up-Menü der Blu-ray |
| A / S | Nächste Tonspur / nächste Untertitel |
| F, F11 / Esc | Vollbild ein/aus / verlassen |
| Strg+D / Strg+O / Strg+E | Disc abspielen / Datei öffnen / Auswerfen |

## Blu-ray-Menüs

Die meisten Blu-rays nutzen Java-Menüs (BD-J). Dafür braucht libbluray das Paket `libbluray-bdj` samt Java-Laufzeit. Ohne Java startet bei solchen Discs direkt der Hauptfilm. Der Stand wird unter **Einstellungen** angezeigt.

## Kopierschutz

Monterra Disc Player enthält keine Entschlüsselung von Kopierschutz (CSS, AACS, BD+) und liefert keine Schlüssel mit. Er spielt, was die auf deinem System installierten Bibliotheken lesen können – genau wie VLC. Läuft eine Disc in VLC nicht, läuft sie auch hier nicht. Bitte beachte das Urheberrecht deines Landes: In Deutschland ist das Umgehen eines wirksamen Kopierschutzes nach § 95a UrhG nicht erlaubt.

## Sprachen

Die Oberfläche gibt es auf Deutsch, Englisch und Spanisch; sie folgt der Systemsprache.

## Ordnerinhalt

```
install.sh                der Installer (startet den Einrichtungs-Assistenten)
installer.py              der Einrichtungs-Assistent
monterra-disc-player.py   der Player
icons/                    App-Symbol und symbolische Symbole
assets/                   Karten und Hero-Bilder
previews/                 Bildschirmfotos
```

Installiert nach `~/.local/share/monterra-disc-player/`, Einstellungen in `~/.config/monterra-disc-player/settings.json`.

## Wie der Player entstanden ist

Der Player wurde mit Hilfe eines KI-Assistenten (Claude von Anthropic) entwickelt. Ich habe festgelegt, was er können und wie er aussehen soll, jeden Teil auf meinen eigenen Rechnern getestet und die dabei gefundenen Fehler behoben. Der gesamte Code ist Open Source unter der GPL-3.0 – jede Zeile lässt sich lesen, ändern und weitergeben. Fehlerberichte und Pull Requests sind willkommen.

## Die Monterra-Serie

Ein Look für den ganzen Desktop. Die anderen Apps der Serie:

| App | Was es ist |
|---|---|
| **[Monterra](https://github.com/planetblogger/Monterra)** | Das Theme selbst: hell und dunkel, Dock, Menüleiste, 13 Akzentfarben, Symbole und Hintergründe |
| **[Monterra Files](https://github.com/planetblogger/Monterra-Files)** | Dateimanager mit fünf Ansichten, Schnellvorschau, zwei Bereichen und Tags |
| **[Monterra AVision Center](https://github.com/planetblogger/Monterra-AVision-Center)** | Medienzentrale für Bilder, Videos, Musik, Webradio, IPTV, YouTube und Mediatheken |
| **[Monterra Analog Audio Recorder](https://github.com/planetblogger/Monterra-Analog-Audio-Recorder)** | Spielt Schallplatten, Kassetten und Tonbänder ab und nimmt sie auf, mit VU-Metern |
| **[Monterra Extension Suite](https://github.com/planetblogger/Monterra-Extension-Suite)** | Fünf Schreibtisch-Widgets: Wetter, To-Do, Notizen, Uhr, Media Reminder |
| **[Monterra Wallpaper Pack (4-Seasons)](https://github.com/planetblogger/Monterra-Wallpaper-Pack-4-Seasons)** | Acht 4K-Hintergründe mit ruhiger Bewegung, auch für Sperr- und Anmeldebildschirm |
| **[Monterra Cleaner](https://github.com/planetblogger/Monterra-Cleaner)** | Entfernt gefahrlos, was Programme zurücklassen |

![Die Monterra-Serie](previews/monterra-series.jpg)

## Lizenz

GPL-3.0 – siehe [LICENSE](LICENSE). Symbole auf Basis der [Phosphor Icons](https://phosphoricons.com) (MIT). Die Demo-Bilder in den Bildschirmfotos nutzen die Monterra-Hintergründe.
