# Monterra Disc Player

> **English:** [README.md](README.md) · **Deutsch:** [README.de.md](README.de.md)

Un reproductor de DVD y Blu-ray con el estilo **Monterra**: menús de disco, pistas de audio, subtítulos, capítulos y pantalla completa. Una aplicación independiente para el [tema Monterra](https://github.com/planetblogger/Monterra) en Linux Mint / Cinnamon; **no** forma parte de su paquete de instalación y funciona también con cualquier otro tema. Reproducción con libVLC.

![Monterra Disc Player](previews/monterra-disc-player.jpg)

> **Solo para Linux Mint 27 Cinnamon (Wayland).** Todas las aplicaciones de la serie Monterra se han desarrollado y optimizado exclusivamente para Linux Mint 27 Cinnamon (Wayland). X11 ya no es compatible.

Hecho para la **sesión Wayland de Linux Mint 27** (Cinnamon 6.8). X11 no es compatible: en la pantalla de inicio de sesión elige **Cinnamon (Wayland)**.

## Galería

| **Claro y oscuro** | |
|---|---|
| <img src="previews/start-light.jpg" alt="Página de inicio, clara"> | <img src="previews/start-dark.jpg" alt="Página de inicio, oscura"> |
| **Menús de disco** | **Capítulos, audio y subtítulos** |
| <img src="previews/dvd-menu.jpg" alt="Menú de DVD"> | <img src="previews/chapters.jpg" alt="Capítulos"> |
| **Pantalla completa** | **Preferencias** |
| <img src="previews/fullscreen.jpg" alt="Pantalla completa"> | <img src="previews/settings.jpg" alt="Preferencias"> |
| **Asistente de instalación** | |
| <img src="previews/installer.jpg" alt="Asistente de instalación"> | |

*Las capturas muestran «The Quiet Horizon», una breve película de demostración ficticia dibujada para este proyecto.*

## Funciones

- **Menús de disco:** menús de DVD (libdvdnav) y de Blu-ray – HDMV y BD-J/Java (libbluray). Con las flechas e Intro.
- **Menú principal y menú emergente:** botones en la barra de control, teclas **M** y **P**.
- **Audio, subtítulos, capítulos y títulos:** en la barra de control; **A** / **S** pasan al siguiente.
- **Subtítulos desactivados por defecto:** cada título empieza sin subtítulos, aunque el disco los active. Actívalos con **S** o en la barra de control (hasta el siguiente título), o elige «Como indica el disco» o un idioma fijo.
- **Detección de la unidad:** los discos insertados aparecen en la página de inicio y pueden reproducirse solos; expulsar con el botón o **Ctrl+E**.
- **Carpetas, imágenes y archivos:** carpetas `VIDEO_TS` y `BDMV`, imágenes `.iso` (se detecta DVD o Blu-ray) y archivos de vídeo como MKV o MP4. También arrastrando y soltando.
- **Wayland nativo:** el propio reproductor dibuja la imagen con OpenGL: nítida, con la proporción correcta (también en DVD 16:9) y con bandas negras cuando hace falta. El salvapantallas y el bloqueo de pantalla no se activan mientras se reproduce una película. La decodificación la hace el procesador.
- **Pantalla completa** con una barra de control que se oculta tras un momento; el puntero desaparece a los tres segundos.
- **Blu-ray fluidos:** un búfer de lectura de 2 segundos salva las pausas breves de la unidad, y mientras se reproduce un Blu-ray el ordenador pasa al perfil de energía «Rendimiento»; después vuelve el perfil anterior (preferencia «Máxima potencia con Blu-ray», requiere power-profiles-daemon). No se cierra ningún otro programa.
- **Idiomas del disco:** idioma de los menús y del audio (por defecto: el del sistema).
- **Diseño Monterra:** barra lateral, imagen de cabecera y tarjetas – claro u oscuro según el tema, con su color de acento.

## Instalación

```bash
bash install.sh
```

Se abre un asistente con el estilo Monterra: muestra qué paquetes ya están instalados (libVLC, Java para los menús Blu-ray), instala los que faltan tras introducir tu contraseña y, si quieres, abre el reproductor al insertar un disco. Después encontrarás Monterra Disc Player en el menú, en **Multimedia**.

El instalador solo funciona en una sesión Wayland; fuera de ella explica qué hacer y no instala nada. Con `bash install.sh --text` la instalación se hace en la terminal. Desinstalar: «Eliminar Monterra Disc Player» en el asistente, o `bash install.sh --remove`.

### Sin preguntas

```bash
bash install.sh --text --yes --autorun=yes --bdj=yes --lang=es
```

Paquetes utilizados: `python3-vlc libvlc5 vlc-plugin-base python3-gi-cairo librsvg2-common`, opcionalmente `libbluray-bdj`.

## Atajos de teclado

| Tecla | Acción |
|---|---|
| Espacio | Reproducir / pausa |
| Flechas, Intro | Moverse y elegir en los menús del disco |
| ← / → (⇧: 60 s) | Saltar 10 s (fuera de menús) |
| ↑ / ↓ | Volumen (fuera de menús) |
| Re Pág / Av Pág | Capítulo anterior / siguiente |
| M | Menú principal del disco |
| P | Menú emergente del Blu-ray |
| A / S | Siguiente pista de audio / siguientes subtítulos |
| F, F11 / Esc | Pantalla completa sí/no / salir |
| Ctrl+D / Ctrl+O / Ctrl+E | Reproducir disco / abrir archivo / expulsar |

## Protección anticopia

Monterra Disc Player no incluye descifrado de protecciones anticopia (CSS, AACS, BD+) ni claves. Reproduce lo que pueden leer las bibliotecas instaladas en tu sistema, igual que VLC. Si un disco no se reproduce en VLC, tampoco lo hará aquí. Respeta la legislación sobre derechos de autor de tu país.

## Cómo se hizo

El reproductor se desarrolló con la ayuda de un asistente de IA (Claude de Anthropic). Yo decidí qué debía hacer y cómo debía verse, probé cada parte en mis propios equipos y corregí los errores encontrados. Todo el código es de código abierto bajo la GPL-3.0. Los informes de errores y los pull requests son bienvenidos.

## La serie Monterra

Un mismo estilo para todo el escritorio. Las demás aplicaciones de la serie:

| App | Qué es |
|---|---|
| **[Monterra](https://github.com/planetblogger/Monterra)** | El tema: claro y oscuro, dock, barra de menús, 13 colores de acento, iconos y fondos |
| **[Monterra Files](https://github.com/planetblogger/Monterra-Files)** | Gestor de archivos con cinco vistas, vista previa rápida, dos paneles y etiquetas |
| **[Monterra AVision Center](https://github.com/planetblogger/Monterra-AVision-Center)** | Centro multimedia para imágenes, vídeos, música, radio web, IPTV, YouTube y mediatecas |
| **[Monterra Analog Audio Recorder](https://github.com/planetblogger/Monterra-Analog-Audio-Recorder)** | Reproduce y graba vinilos, casetes y cintas, con vúmetros |
| **[Monterra Extension Suite](https://github.com/planetblogger/Monterra-Extension-Suite)** | Cinco widgets de escritorio: Tiempo, Tareas, Notas, Reloj, Media Reminder |
| **[Monterra Wallpaper Pack (4-Seasons)](https://github.com/planetblogger/Monterra-Wallpaper-Pack-4-Seasons)** | Ocho fondos 4K con movimiento suave, también para bloqueo e inicio de sesión |
| **[Monterra Cleaner](https://github.com/planetblogger/Monterra-Cleaner)** | Elimina sin riesgo lo que dejan los programas |

![La serie Monterra](previews/monterra-series.jpg)

## Licencia

GPL-3.0 – ver [LICENSE](LICENSE). Iconos basados en [Phosphor Icons](https://phosphoricons.com) (MIT).
