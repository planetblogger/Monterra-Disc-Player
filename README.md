# Monterra Disc Player

> **Deutsch:** [README.de.md](README.de.md) · **Español:** [README.es.md](README.es.md)

A DVD and Blu-ray player in the **Monterra** style – with disc menus, audio tracks, subtitles, chapters and fullscreen. A stand-alone app for the [Monterra theme](https://github.com/planetblogger/Monterra) on Linux Mint / Cinnamon – **not** part of its setup package, and it works with any other theme as well. Playback by libVLC.

![Monterra Disc Player](previews/start-light.jpg)

Made for Linux Mint 22.x (Cinnamon 6.6) and Mint 23 (Cinnamon 6.8).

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

- **Disc menus:** DVD menus (libdvdnav) and Blu-ray menus – HDMV and BD-J/Java (libbluray). Use the arrow keys and Enter, or click directly in the menu.
- **Main menu and pop-up menu:** buttons in the control bar, keys **M** and **P**.
- **Audio, subtitles, chapters and titles:** pick them in the control bar; **A** / **S** cycle through them.
- **Subtitles off by default:** every title starts without subtitles – even if the disc switches them on. Turn them on with **S** or in the control bar (until the next title), or choose "As set on the disc" or a fixed language.
- **Drive detection:** inserted discs appear on the start page and can start by themselves; eject with the button or **Ctrl+E**.
- **Folders, images and files:** `VIDEO_TS` and `BDMV` folders, `.iso` images (DVD or Blu-ray is detected) and ordinary video files such as MKV or MP4. Drag and drop works too.
- **Fullscreen** with a control bar that fades out after a moment; the mouse pointer hides after three seconds.
- **Smooth Blu-rays:** a 2-second read buffer bridges the short pauses of the drive, and while a Blu-ray plays the computer switches to the energy profile “Performance” – afterwards the previous profile returns (preference “Full power for Blu-rays”, needs power-profiles-daemon). No other programs are closed.
- **Disc languages:** menu and audio language can be set (default: system language).
- **Monterra layout:** sidebar with sections, hero image and cards – light or dark to match the theme, accent colour from the theme.

## Installation

```bash
bash install.sh
```

A setup assistant in the Monterra style opens: it shows which packages are already there (libVLC with picture output, Java for Blu-ray menus), installs missing ones after you enter your password, and can set up automatic opening when a disc is inserted. Afterwards Monterra Disc Player is in the menu under **Sound & Video**.

Without a graphical session, or with `bash install.sh --text`, the installation runs in the terminal. Remove: "Remove Monterra Disc Player" in the assistant, or `bash install.sh --remove`.

### Without questions

```bash
bash install.sh --text --yes --autorun=yes --bdj=yes --lang=en
```

`--autorun=yes|no` opens the player when a video disc is inserted, `--bdj=yes|no` installs Java for Blu-ray menus, `--lang=de|en|es` picks the language of the installer.

Packages used: `python3-vlc libvlc5 vlc-plugin-base vlc-plugin-video-output python3-gi-cairo librsvg2-common`, optionally `libbluray-bdj`.

Updating from "Monterra Player" (up to version 1.2.3): just install – the old installation is removed, your settings and automatic opening are kept.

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

The player was developed with the help of an AI assistant (Claude by Anthropic). I decided what it should do and look like, tested every part on my own machines with Linux Mint 22.3 / Cinnamon 6.6 and fixed the bugs that came up. All code is open source under the GPL-3.0 – you can read, change and share every line. Bug reports and pull requests are welcome.

## License

GPL-3.0 – see [LICENSE](LICENSE). Icons based on [Phosphor Icons](https://phosphoricons.com) (MIT). The demo pictures in the screenshots use the Monterra wallpapers.
