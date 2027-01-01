# Monterra Disc Player

> **Deutsch:** [README.de.md](README.de.md) · **Español:** [README.es.md](README.es.md)

A DVD and Blu-ray player in the **Monterra** style – with disc menus, audio tracks, subtitles, chapters and fullscreen. A stand-alone app for the [Monterra theme](https://github.com/planetblogger/Monterra) on Linux Mint / Cinnamon – **not** part of its setup package, and it works with any other theme as well. Playback by libVLC.

![Monterra Disc Player](previews/monterra-disc-player.jpg)

> **Only for Linux Mint 27 Cinnamon (Wayland).** All apps of the Monterra series are developed and optimised exclusively for Linux Mint 27 Cinnamon (Wayland). There is no X11 support any more.

Made for the **Wayland session of Linux Mint 27** (Cinnamon 6.8). X11 is not supported – on the login screen choose **Cinnamon (Wayland)**.

## Gallery

| **Light and dark** | |
|---|---|
| <img src="previews/start-light.jpg" alt="Start page, light"> | <img src="previews/start-dark.jpg" alt="Start page, dark"> |
| **Disc menus** | **Chapters, audio and subtitles** |
| <img src="previews/dvd-menu.jpg" alt="DVD menu"> | <img src="previews/chapters.jpg" alt="Chapters"> |
| **Fullscreen** | **Preferences** |
| <img src="previews/fullscreen.jpg" alt="Fullscreen"> | <img src="previews/settings.jpg" alt="Preferences"> |
| **Setup assistant** | |
| <img src="previews/installer.jpg" alt="Setup assistant"> | |

*The screenshots show “The Quiet Horizon”, a short fictional demo film drawn for this project.*

## Features

- **Disc menus:** DVD menus (libdvdnav) and Blu-ray menus – HDMV and BD-J/Java (libbluray). Use the arrow keys and Enter.
- **Main menu and pop-up menu:** buttons in the control bar, keys **M** and **P**.
- **Audio, subtitles, chapters and titles:** pick them in the control bar; **A** / **S** cycle through them.
- **Subtitles off by default:** every title starts without subtitles – even if the disc switches them on. Turn them on with **S** or in the control bar (until the next title), or choose "As set on the disc" or a fixed language.
- **Drive detection:** inserted discs appear on the start page and can start by themselves; eject with the button or **Ctrl+E**.
- **Folders, images and files:** `VIDEO_TS` and `BDMV` folders, `.iso` images (DVD or Blu-ray is detected) and ordinary video files such as MKV or MP4. Drag and drop works too.
- **Native Wayland:** the picture is drawn by the player itself with OpenGL – sharp, with the right aspect ratio (also for 16:9 DVDs) and black bars where needed. Screen saver and screen lock stay off while a film plays. Decoding runs on the processor.
- **Fullscreen** with a control bar that fades out after a moment; the mouse pointer hides after three seconds.
- **Smooth Blu-rays:** a 2-second read buffer bridges the short pauses of the drive, and while a Blu-ray plays the computer switches to the energy profile “Performance” – afterwards the previous profile returns (preference “Full power for Blu-rays”, needs power-profiles-daemon). No other programs are closed.
- **Disc languages:** menu and audio language can be set (default: system language).
- **Monterra layout:** sidebar with sections, hero image and cards – light or dark to match the theme, accent colour from the theme.

## Installation

```bash
bash install.sh
```

A setup assistant in the Monterra style opens: it shows which packages are already there (libVLC, Java for Blu-ray menus), installs missing ones after you enter your password, and can set up automatic opening when a disc is inserted. Afterwards Monterra Disc Player is in the menu under **Sound & Video**.

The installer only runs in a Wayland session; outside of it, it explains what to do and installs nothing. With `bash install.sh --text` the installation runs in the terminal. Remove: "Remove Monterra Disc Player" in the assistant, or `bash install.sh --remove`.

### Without questions

```bash
bash install.sh --text --yes --autorun=yes --bdj=yes --lang=en
```

`--autorun=yes|no` opens the player when a video disc is inserted, `--bdj=yes|no` installs Java for Blu-ray menus, `--lang=de|en|es` picks the language of the installer.

Packages used: `python3-vlc libvlc5 vlc-plugin-base python3-gi-cairo librsvg2-common`, optionally `libbluray-bdj`.

## Keyboard shortcuts

| Key | Action |
|---|---|
| Space | Play / pause |
| Arrow keys, Enter | Move and select in disc menus |
| ← / → (⇧: 60 s) | Seek 10 s (outside menus) |
| ↑ / ↓ | Volume (outside menus) |
| Page Up / Page Down | Previous / next chapter |
| M | Main menu of the disc |
| P | Blu-ray pop-up menu |
| A / S | Next audio track / next subtitles |
| F, F11 / Esc | Toggle / leave fullscreen |
| Ctrl+D / Ctrl+O / Ctrl+E | Play disc / open file / eject |

## Blu-ray menus

Most Blu-rays use Java menus (BD-J). libbluray needs the package `libbluray-bdj` and a Java runtime for them. Without Java, such discs start directly with the main feature. The state is shown under **Preferences**.

## Copy protection

Monterra Disc Player contains no decryption of copy protection (CSS, AACS, BD+) and ships no keys. It plays what the libraries installed on your system can read – just like VLC. If a disc does not play in VLC, it will not play here either. Please respect the copyright law of your country.

## Languages

The interface is in English, German and Spanish and follows the system language.

## Folder contents

```
install.sh                the installer (starts the setup assistant)
installer.py              the setup assistant
monterra-disc-player.py   the player
icons/                    app icon and symbolic icons
assets/                   cards and hero images
previews/                 screenshots
```

Installed to `~/.local/share/monterra-disc-player/`, settings in `~/.config/monterra-disc-player/settings.json`.

## How the player was made

The player was developed with the help of an AI assistant (Claude by Anthropic). I decided what it should do and look like, tested every part on my own machines and fixed the bugs that came up. All code is open source under the GPL-3.0 – you can read, change and share every line. Bug reports and pull requests are welcome.

## The Monterra series

One look for the whole desktop. The other apps of the series:

| App | What it is |
|---|---|
| **[Monterra](https://github.com/planetblogger/Monterra)** | The theme itself: light and dark, dock, menu bar, 13 accent colours, icons and wallpapers |
| **[Monterra Files](https://github.com/planetblogger/Monterra-Files)** | File manager with five views, quick preview, two panes and tags |
| **[Monterra AVision Center](https://github.com/planetblogger/Monterra-AVision-Center)** | Media centre for pictures, videos, music, web radio, IPTV, YouTube and media libraries |
| **[Monterra Analog Audio Recorder](https://github.com/planetblogger/Monterra-Analog-Audio-Recorder)** | Plays and records vinyl, cassettes and tapes, with VU meters |
| **[Monterra Extension Suite](https://github.com/planetblogger/Monterra-Extension-Suite)** | Five desktop widgets: Weather, To-Do, Notes, Clock, Media Reminder |
| **[Monterra Wallpaper Pack (4-Seasons)](https://github.com/planetblogger/Monterra-Wallpaper-Pack-4-Seasons)** | Eight 4K wallpapers with gentle motion, also for lock and login screen |
| **[Monterra Cleaner](https://github.com/planetblogger/Monterra-Cleaner)** | Safely removes what programs leave behind |

![The Monterra series](previews/monterra-series.jpg)

## License

GPL-3.0 – see [LICENSE](LICENSE). Icons based on [Phosphor Icons](https://phosphoricons.com) (MIT). The demo pictures in the screenshots use the Monterra wallpapers.
