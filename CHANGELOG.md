# Changelog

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
