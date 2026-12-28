# Changelog

## Monterra Disc Player 1.4.3 – 2026-12-28

- **Graphical installer on Linux Mint 27:** the check before the installer window loaded the Gdk library of GTK 4 (installed on Mint 27 as well) and then failed with GTK 3 – it reported `gir1.2-gtk-3.0` as missing and installed in the terminal. Now all GTK 3 libraries are chosen first, and if something still fails, the real error is shown instead of a guessed package.
- When automatic opening is turned off, the installer now says "Automatic opening stays off" instead of "Setting up automatic opening".

## Monterra Disc Player 1.4.2 – 2026-12-28

- **Graphical installer starts reliably:** `bash install.sh` no longer needs `WAYLAND_DISPLAY` in the terminal – Linux Mint's terminal does not always have it in a Wayland session, and the installer then fell back to the terminal without a word. GTK now finds the Wayland display by itself.
- If the installer window still cannot start, install.sh says why. If only packages are missing for it (`python3-gi-cairo`, `librsvg2-common`), it offers to install them first and then opens the window.
- **New app icon:** the disc is now the big mark, the Monterra mark sits on the small badge. The header images of the start page and the installer follow it.

## Monterra Disc Player 1.4.1 – 2026-12-27

Smoother Blu-ray playback.

- **No colour conversion on the processor:** VLC now hands over the pictures as they come out of the decoder (YUV 4:2:0); the graphics card turns them into colours (BT.709 for HD, BT.601 for DVDs). Per picture, 3 MB instead of 8 MB go to the graphics card, and the decoder no longer converts every picture to RGB.
- **No more waiting for the graphics card:** the player now uses three picture buffers instead of two. Before, VLC had to wait while a picture was uploaded – a short hang of the graphics driver or the desktop made VLC drop pictures or stop the picture altogether. Now VLC keeps decoding, and the newest picture is shown as soon as the screen is ready again.
- One call into the player less per picture (VLC no longer reports when it has finished writing a buffer).

## Monterra Disc Player 1.4.0 – 2026-12-26

Made for the Wayland session of Linux Mint 27 (Cinnamon 6.8) only. X11 is no longer supported.

- **Native Wayland:** the player now draws the picture itself with OpenGL (GTK), instead of handing VLC an X11 window. Aspect ratio and black bars are computed by the player – 16:9 DVDs, which store their picture squeezed, are shown correctly.
- **Fullscreen:** the control bar is now part of the window (it fades in over the picture) instead of a separate pop-up window; the chapter, audio and subtitle lists open over the picture as well.
- **Screen saver and screen lock** stay off while a film plays and come back on pause or stop (through the Cinnamon session).
- **Disc menus** are used with the arrow keys and Enter; clicking into a disc menu is no longer possible.
- **Decoding** always runs on the processor – the only graphics-card decoder of VLC on Linux Mint (VDPAU) needs X11. The preference for hardware decoding is gone.
- **Memory:** playing one film after the other no longer makes the player grow (before, about 50 MB per film stayed reserved). The player stays at about 70 MB on the start page.
- **Outside of Wayland** the player and the installer explain in a message how to log in with Cinnamon (Wayland) and do nothing else. Removing works in any session (`bash install.sh --remove`).
- **Packages:** `vlc-plugin-video-output` is no longer needed.
- **Removed:** all X11 code (video window, X error handling, pop-up bar window, pointer hiding by VLC, menu fallback without popovers), the hardware decoding preference and its texts, and styles that only the old fullscreen bar used.

## Monterra Disc Player 1.3.7 – 2026-12-24

Full function test and code review: fixes and clean-up, no new functions.

- **Keys on the start pages:** while a film was paused in the background, the arrow keys changed its volume and Space resumed it even on the preferences or disc page. Playback keys now only work while the video is shown; on the other pages the keys move the focus as usual.
- **Display scaling:** icons and the hero image are loaded again when the scaling is changed while the player is open.
- **Removing automatic opening** keeps other programs that are listed for DVDs and Blu-rays (before, a line with another program in it stayed untouched).
- **Disc names and mount points** with special characters are shown correctly (udev and `/proc/mounts` escape them).
- **X error handling** is only active while the player sets the black video background, instead of replacing the handler of the whole program.
- **Unreadable video files** now show "The file could not be played." – VLC reports such a file as finished, not as an error, so the player used to return to the start page without a word.
- **Unreadable audio CD:** the message now speaks of the disc, not of a file.
- **Volume** is saved shortly after it changes, like every other preference (before only when the player was closed).
- **Preferences:** the three lists have the same width; tracks without a name are called "Track N" both in the menu and when switching with A or S.
- **Pause / resume:** resuming only uses VLC's pause switch; playback is only started anew when VLC has stopped.
- **Graphical installer:** "Continue without installing packages" no longer ends with "Not everything worked".
- **Removed:** code for the old name "Monterra Player" (before the first public release), old settings migrations, unused texts, styles, attributes and debug output.

## Monterra Disc Player 1.3.6 – 2026-12-20

- **Full power for Blu-rays** (new preference, on by default): while a Blu-ray plays, the player holds the energy profile “Performance” through the power profile service (power-profiles-daemon), so the processor does not slow down. Afterwards the previous profile returns – also if the player crashes, because the service then ends the hold by itself. Without the service, or on computers without a “Performance” profile, nothing changes. No other programs are closed.

## Monterra Disc Player 1.3.5 – 2026-12-05

- **Larger read buffer for Blu-rays** (2 s instead of VLC's 0.3 s): drives that briefly pause when they change speed or layer no longer make the picture stutter. Nothing else changes – no new packages, no change to decoding.

## Monterra Disc Player 1.3.4 – 2026-12-04

First public release. Up to version 1.2.3 the program was called *Monterra Player*; installing 1.3.4 removes such an installation and keeps its settings.

- **Playback** of DVDs and Blu-rays with full disc menus (DVD via libdvdnav, Blu-ray via libbluray incl. BD-J/Java), disc folders (`VIDEO_TS`, `BDMV`), ISO images and video files – by libVLC with its OpenGL output.
- **Control bar** with main menu, Blu-ray pop-up menu, chapters, audio tracks, subtitles, volume and fullscreen; keyboard shortcuts for everything.
- **Subtitles off by default** at the start of every title, even if the disc switches them on; your own choice lasts until the next title.
- **Fullscreen** with a control bar of its own that fades out, real menus for tracks and chapters, mouse pointer hidden after three seconds.
- **Start page in the Monterra layout:** sidebar, hero image, a card for each drive with *Play* and *Eject*, preferences and keyboard shortcuts as pages; light and dark follow the theme.
- **Drive detection** and optional automatic start when a disc is inserted.
- **Setup assistant** in the Monterra style: shows which packages are there, installs missing ones after a password check, sets up automatic opening; terminal installer with `--text`.
- **Interface** in English, German and Spanish.

### Fixed during development
- No second rounded corner under the title bar (also fixed in the Monterra theme 1.5.1).
- The window keeps its size after leaving fullscreen or stopping a disc.
- No leftovers of the control bar or the desktop in or around the picture – the video area has an opaque visual and a black background.
- Menus for tracks and chapters are no longer cut off in fullscreen.
