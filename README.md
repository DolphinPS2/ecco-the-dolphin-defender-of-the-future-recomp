# Ecco the Dolphin: Defender of the Future: Recompiled (Dreamcast)
<p align="center">
  <img src="docs/art/box_art.png" alt="Ecco Box Art" width="460" />&nbsp;&nbsp;
  <img src="docs/art/disc_label.png" alt="Ecco Disc Label" width="260" />
</p>

<p align="center">
  <a href="https://github.com/DolphinPS2/ecco-the-dolphin-defender-of-the-future-recomp/releases/download/v1.5/Ecco_the_Dolphin_Online_Setup_v15.exe"><img src="https://img.shields.io/badge/Download-Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white" alt="Download Windows"/></a>
  <a href="https://github.com/DolphinPS2/ecco-the-dolphin-defender-of-the-future-recomp/releases/download/v1.5/Ecco_the_Dolphin_Linux_Setup_v15.run"><img src="https://img.shields.io/badge/Download-Linux-FCC624?style=for-the-badge&logo=linux&logoColor=black" alt="Download Linux"/></a>
  <a href="https://github.com/DolphinPS2/ecco-the-dolphin-defender-of-the-future-recomp/releases"><img src="https://img.shields.io/badge/All-Releases-2ea44f?style=for-the-badge&logo=github&logoColor=white" alt="Releases"/></a>
</p>

A native PC port of **Ecco the Dolphin: Defender of the Future** (Dreamcast, Europe, Appaloosa
Interactive / Sega 2000), built with [dreamcomp](https://github.com/cherryduck/dreamcomp/tree/linux-ecco).
The game's SH-4 code is statically recompiled to C++ ahead of time, and the Dreamcast's graphics,
sound and disc hardware run as native code around it. It is not an emulator running the
original binary.

**You need your own copy of the game.** This repository contains no game code or data. The port
reads your disc image at run time and refuses any release other than the one it was built from:
Europe, MK-5103350 V1.003, boot file `0.BIN`, SHA-1 `e6b20996...e921d264c0`.

## Status

The whole game can be played through on Linux: intro, menus, all levels, music and effects, and
memory-card saves. Checked by playing it end to end and with scripted runs that compare the
recompiled code against the engine's SH-4 interpreter.

| | |
|---|---|
| Platform | Linux x64 (CachyOS, g++ 16, Vulkan, Wayland) and **Windows x64** (Windows 10/11, clang-cl / MSVC, Vulkan / DXGI). macOS untested |
| Disc | Europe only (MK-5103350). The USA and Japanese releases are different binaries |
| Recompiled code | 17,574 functions, 0 untranslated calls over menus and gameplay |

## Features

- **Widescreen without stretching** (Aspect ratio: Expanded, up to 21:9). The field of view gets
  wider and the vertical view stays the same. This is done through the game's own projection
  function, not Flycast's cheat, which changes `tan()` everywhere in the game. The health and air
  bars keep their 4:3 shape. The menu cursor is fixed up for wide shapes
- **Internal resolution** up to 8x (`scale`)
- **High refresh rate**: frames blended between game frames on displays above 60 Hz (`fps`). The
  game logic stays at its own rate
- **Accurate translucency**: see-through surfaces are sorted per triangle, so above-water rock no
  longer shows through the sea surface from below
- Saves to a per-user virtual memory card; rumble; keyboard and gamepad, rebindable in game
- Texture dumping and replacement packs, file mods (dreamcomp `docs/TEXTURE-PACKS.md`, `docs/MODS.md`)

## Windows & Linux Installers + Dual-Version 2K DC PC Launcher (`v1.5-beta`)

Download the graphical installer for your platform to set up this native Dreamcast-to-PC static recompilation port with the interactive **2K DC PC Graphical Launcher**, animated 3D dolphin, and two completely isolated game editions:

- **Windows Installer (`v1.5-beta`):** **[Ecco_the_Dolphin_Online_Setup_v15.exe](https://github.com/DolphinPS2/ecco-the-dolphin-defender-of-the-future-recomp/releases/download/v1.5/Ecco_the_Dolphin_Online_Setup_v15.exe)** (with 2K intro video, background music, desktop/Start/taskbar shortcuts, and automatic VC++ / disc setup).
- **Linux / Steam Deck Installer (`v1.5-beta`):** **[Ecco_the_Dolphin_Linux_Setup_v15.run](https://github.com/DolphinPS2/ecco-the-dolphin-defender-of-the-future-recomp/releases/download/v1.5/Ecco_the_Dolphin_Linux_Setup_v15.run)** (fast prebuilt Vulkan engine setup with `.desktop` application shortcuts).
- **What's New in v1.5:**
  - **Full Original Soundtrack in Paradox Russian Edition:** extracts all 48 localized `.GDE` level files (full Russian voiceover & fonts) while stripping broken pirate `MUSIC_*.AFS` archives — restoring the complete original Dreamcast CD soundtrack!
  - **In-Launcher Translation & Music Transfer (`[F2 / Y]`):** underwater wave progress bar with bubbles, native `.cdi` / `.chd` / `.gdi` disc parser, and clean overwrite on re-import.
  - **Animated `SEGANET • DREAMPIPE.NET` Underwater Beacon:** subtle glowing link in the ocean depths opening the revived Dreamcast portal.
  - **Full Gamepad & Dual-Profile Support:** instant launch via **Start** or **A**, plus isolated `settings.ini` and `VMU` memory cards for **Europe Original** and **Paradox RUS**.
  - *Next up (`v1.6` — see [ROADMAP_v1.6.md](ROADMAP_v1.6.md)):* Built-in **VMU Save Manager (`[F3 / X]`)** with `.VMI`/`.VMS` import/export & cross-profile save cloning, plus an interactive HD VMU screen overlay.

---

### Установка и новинки версии v1.5 (на русском языке)

Погрузитесь в нативный ПК-порт **Ecco the Dolphin: Defender of the Future** с фирменным **2K-лаунчером в стиле Dreamcast**, 3D-дельфином и двумя независимыми версиями игры в одном окне:

- **Установщик для Windows (`v1.5-beta`):** Скачайте и запустите **[Ecco_the_Dolphin_Online_Setup_v15.exe](https://github.com/DolphinPS2/ecco-the-dolphin-defender-of-the-future-recomp/releases/download/v1.5/Ecco_the_Dolphin_Online_Setup_v15.exe)** — мастер установки с фоновой музыкой сам скачает движок, настроит ярлыки (Рабочий стол, меню «Пуск», Панель задач) и подготовит ваши образы дисков (**Europe** `.chd`/`.cue`/`.gdi` и опционально **Paradox RUS** `.cdi`/`.chd`/`.gdi`).
- **Установщик для Linux / Steam Deck (`v1.5-beta`):** Скачайте **[Ecco_the_Dolphin_Linux_Setup_v15.run](https://github.com/DolphinPS2/ecco-the-dolphin-defender-of-the-future-recomp/releases/download/v1.5/Ecco_the_Dolphin_Linux_Setup_v15.run)** в папку «Загрузки», откройте терминал и выполните:
```bash
chmod +x Ecco_the_Dolphin_Linux_Setup_v15.run
./Ecco_the_Dolphin_Linux_Setup_v15.run
```

#### Что нового в обновлении v1.5:
- **Полная оригинальная музыка в русской версии (`Paradox RUS`):** при переносе перевода с диска Paradox извлекаются только **48 файлов уровней (`.GDE`)** с русской озвучкой и шрифтами, а обрезанные пиратские аудиоархивы отбрасываются — теперь в русской версии играет **весь оригинальный саундтрек**!
- **Перенос перевода прямо из лаунчера (`[F2 / Y]`):** при выборе «Русской Версии» внизу появляется живая подводная волна с пузырьками прогресса; поддерживаются образы `.cdi`, `.chd` и `.gdi` без лишних программ.
- **Пасхалка `SEGANET • DREAMPIPE.NET`:** едва заметный колышущийся маячок на глубине между кнопками, открывающий возрождённый онлайн-портал эпохи Dreamcast.
- **Независимые профили и управление с геймпада:** отдельные настройки и карты памяти `VMU` для **Original Version** и **Русской Версии**, фирменная 2K-заставка и старт игры по кнопке **Start** или **A**.
- **Документация и планы (`v1.6`):** подробный паспорт проекта доступен в **[AI_CONTEXT_README.txt](AI_CONTEXT_README.txt)** и **[ROADMAP_v1.6.md](ROADMAP_v1.6.md)** (в следующей версии запланирован встроенный **Менеджер сохранений VMU** с поддержкой `.VMI`/`.VMS` и переносом сохранений между версиями).

## One-Click Automated Build (Windows & Linux)

1. Place your **Europe** disc image (.chd / .cue / .gdi) and optionally your **Paradox Russian** disc image (.cdi / .chd / .gdi) on disk.
2. Run **windows\build_windows.bat** or **linux/build_linux.sh** to build the game, download the [DC PC Graphical Launcher](https://github.com/DolphinPS2/ecco-the-dolphin-defender-of-the-future-recomp/releases/tag/v1.1), and extract Russian mod files automatically.

## Building (Windows)

Tested and verified on Windows 10/11 x64. See **[docs/WINDOWS-BUILD.md](docs/WINDOWS-BUILD.md)** for full prerequisites, step-by-step PowerShell commands, standalone launcher/installer sources (`windows/`), and solutions to known Windows build traps:

- **CMake font download hang:** `DreamcompFrontend.cmake` can stall indefinitely while downloading `Inter` / `PromptFont` fonts during CMake configuration (pre-cache the fonts or pass `-DDREAMCOMP_FRONTEND=OFF` when using `windows/launcher.py`).
- **Required `linux-ecco` branch:** Always build against `cherryduck/dreamcomp` branch `linux-ecco` (`DREAM_GEN_SHARDS`); building without code sharding emits all 17,574 functions into one file and hangs the compiler.
- **Environment:** Initialize `vcvars64.bat` (needed for `ml64.exe` when building `chdr.dll`) and set `$env:PYTHONUTF8 = "1"` on non-UTF-8 Windows locales.

## Building (Linux)

Needs cmake, ninja, a C++20 compiler, Python 3, SDL3, the Vulkan headers and `glslc`. On Arch or
CachyOS:

```sh
sudo pacman -S --needed cmake ninja sdl3 vulkan-headers vulkan-icd-loader shaderc python
```

The port builds inside a dreamcomp checkout. The Linux fixes and the engine changes this port needs
are on the `linux-ecco` branch of the fork:

```sh
git clone -b linux-ecco --recurse-submodules https://github.com/cherryduck/dreamcomp
cd dreamcomp
python3 -m venv .venv && .venv/bin/pip install -e "engine/tools/dcdisc[test]" pillow
git clone https://github.com/cherryduck/ecco-the-dolphin-defender-of-the-future-recomp \
    ports/ecco-the-dolphin-defender-of-the-future-recomp

P=ports/ecco-the-dolphin-defender-of-the-future-recomp
.venv/bin/python tools/dc.py setup $P --disc "/path/to/Ecco the Dolphin - Defender of the Future (Europe) (En,Fr,De,Es).cue"
.venv/bin/python tools/dc.py build $P
.venv/bin/python tools/dc.py run   $P --window
```

`setup` checks the disc and extracts only the boot executable, which the recompiler needs at build
time. Everything else is read from the image while you play. Accepted formats are Redump
`.cue`/`.bin`, `.gdi` and `.chd`. The generated code is split into one part per CPU thread
(`DREAM_GEN_SHARDS`), so a fresh build takes about a minute on a 32-thread machine.

The executable ends up at `$P/build/game/ecco-the-dolphin-defender-of-the-future-recomp`. Started
with no arguments, it opens with your saved settings.

## Playing

| | |
|---|---|
| Keyboard | arrows = d-pad, Z X A S = A B X Y, Enter = Start, Q W = triggers |
| Menu | Escape or the pad's Select: settings, controls, quit |
| Keys | F1 HUD editor, F2 HUD list, F10 FPS counter, F11 frame capture, F12 screenshot |
| Settings | `~/.config/dreamcomp/ecco/settings.ini` (edited by the in-game menu) |
| Memory card | `~/.config/dreamcomp/ecco/vmu_a1.bin` |

When you start the game, *Select a Game* lists your existing saves under *New Game*. The game
refuses to create a second save with initials it already has, so pick the existing one.

## Known limitations

- Widescreen is limited to 21:9; wider shapes have not been checked
- About 1 % of the screen can still have see-through layers in the wrong order where triangles
  really pass through each other; the console sorts per pixel
- In fast turns at high refresh rates, some in-between frames are skipped instead of tearing, so
  the motion there briefly drops back to the game's own rate
- The frame-wait idle skip used by other dreamcomp ports does not apply to this game's library
  (Kamui2), so the game thread busy-waits for vblank

Environment switches for A/B comparisons: `DREAM_STRIP_SORT=1` (old per-strip translucency sort),
`DREAMCOMP_NO_HUD_FIX=1` (stretched HUD).

## How it was made

`docs/GAME-INTERNALS.md` records what was measured about the game and how: the CodeWarrior link
address, the Katana stub relocations, the projection builder, the HUD layers and the menu cursor.
`docs/PLAN.md` has the phases, decisions and verified checkpoints, and `docs/findings/phase-00.md`
the disc survey. The engine changes are listed in dreamcomp's `docs/engine-changes.md`, and the
traps found along the way are entries T26-T31 in its playbook.

## Credits

- Ecco the Dolphin: Defender of the Future (c) 2000 Sega, developed by Appaloosa Interactive. This
  project is not affiliated with Sega or Appaloosa.
- [dreamcomp](https://github.com/danielgomesvieira2000/dreamcomp) (danielgomesvieira2000), built
  on [dream-recomp](https://github.com/phobos665/dream-recomp) (phobos665), which draws on
  [Flycast](https://github.com/flyinghead/flycast).
- The widescreen projection was located from Flycast's widescreen cheat table entry for
  MK-5103350.

## AI use

Developed with AI assistance (Claude), following dreamcomp's workflow; see dreamcomp's README.

## Licence

GPL-2.0.



---
### Поисковые теги / Search Keywords
**Русский:** Экко Дельфин: Защитник Будущего на ПК (Windows / Linux / Steam Deck) — нативный порт версии SEGA Dreamcast (не эмулятор). Включает европейскую версию (Europe MK-5103350) и русскую версию с полной озвучкой и переводом Paradox (Paradox RUS), поддержку широкоформатных экранов 16:9 и 21:9, высокое разрешение и 60+ FPS.

**English:** Ecco the Dolphin: Defender of the Future Native PC Port for Windows 10/11, Linux, and Steam Deck (SEGA Dreamcast static recompilation via dreamcomp). Supports Europe Original edition (MK-5103350) and Paradox Russian edition (Paradox RUS) with graphical launcher, widescreen 21:9, and high refresh rate.


- **Launching `.run` / `.sh` & Desktop Shortcuts in KDE Plasma 6 (Dolphin):**
  1. Right-click `Ecco_the_Dolphin_Linux_Setup.run` (or `Ecco_the_Dolphin.sh`) → **Properties** → **Permissions** → check **Is executable**.
  2. Open **Dolphin** → **Configure Dolphin** (`Ctrl+Shift+,`) → **Confirmations** → set **When opening an executable file** to **Always execute** (or **Ask what to do**).
  3. On first click of the Desktop shortcut, click **Trust and Launch** (or launch directly from **Application Menu → Games → Ecco the Dolphin**).

- **Запуск `.run` / `.sh` и ярлыка в KDE Plasma 6 (Dolphin) без терминала:**
  1. Правый клик по `Ecco_the_Dolphin_Linux_Setup.run` (или `Ecco_the_Dolphin.sh`) → **Свойства** → **Права** → поставьте галочку **«Является выполняемым»**.
  2. Откройте **Dolphin** → **Настроить Dolphin** (`Ctrl+Shift+,`) → **Подтверждения** → в пункте **«При открытии исполняемого файла»** выберите **«Всегда запускать»** (или **«Спрашивать, что делать»**).
  3. При первом клике по ярлыку на Рабочем столе нажмите **«Доверять и запустить»** (или запускайте игру напрямую из **Меню приложений → Игры → Ecco the Dolphin**).

### Verified Test System (Linux x64) / Проверенная тестовая система (Linux x64)
- **OS:** EndeavourOS (64-bit, Kernel `7.3.4-arch1-2`)
- **Desktop Environment:** KDE Plasma `6.8.3` / KDE Frameworks `6.32.0` / Qt `6.12.0` (`Wayland`)
- **CPU:** AMD Ryzen 9 5900X (24 threads)
- **RAM:** 32 GiB
- **GPU:** NVIDIA GeForce RTX 2070 SUPER
