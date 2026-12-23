# Ecco the Dolphin: Defender of the Future — Native PC Port

<p align="center">
  <img src="docs/art/box_art.png" alt="Ecco Box Art" width="460" />&nbsp;&nbsp;
  <img src="docs/art/disc_label.png" alt="Ecco Disc Label" width="260" />
</p>

<p align="center">
  <a href="https://github.com"><img src="https://shields.io" alt="Stable v1.5"/></a>
  <a href="https://github.com"><img src="https://shields.io" alt="Beta Releases"/></a>
</p>

Нативный ПК-порт **Ecco the Dolphin: Defender of the Future** (SEGA Dreamcast, 2000) для **Windows x64** и **Linux x64 / Steam Deck**, построенный путём статической рекомпиляции кода SH-4 в C++ (`dreamcomp`). Это не эмулятор: игра работает как нативное приложение с поддержкой Vulkan / DXGI, широких экранов и высокой частоты кадров.

**Требуется ваш собственный образ игры.** Репозиторий не содержит защищённых авторским правом файлов игры. Для запуска используется европейский релиз (`MK-5103350 V1.003`, `0.BIN`, SHA-1 `e6b20996...e921d264c0`) и опционально русский образ `Paradox RUS` (`.cdi` / `.chd` / `.gdi`).

---

## Возможности и обновления (`v1.5` + `v1.6-beta`)

- **Честный широкий формат (16:9 и 21:9, Hor+):** расширение горизонтального угла обзора через родную матрицу проекции без растяжения 2D-интерфейса и курсора меню.
- **Высокое разрешение и плавность:** внутренний рендер до 8x, интерполяция кадров для мониторов выше 60 Гц, попиксельная/потреугольная сортировка полупрозрачной воды.
- **2K DC PC Лаунчер и два независимых профиля:** отдельные настройки (`settings.ini`) и карты памяти (`vmu_a1.bin`) для **Original Version (Europe)** и **Русской Версии (Paradox RUS)**, запуск с геймпада по **Start** / **A** и подводный маячок **`SEGANET • DREAMPIPE.NET`**.
- **Полный оригинальный саундтрек в Paradox RUS:** при переносе перевода (`[F2 / Y]`) извлекаются только 48 файлов уровней (`.GDE`) с русской озвучкой и шрифтами, а повреждённые пиратские `MUSIC_*.AFS` отбрасываются.
- **Новое в бета-ветке (`v1.6-beta`):**
  - Исправлена остаточная 3D-вода по бокам титульного экрана при выходе из меню.
  - Настроена крестовина `D-Pad Left / Right` строго на `Y + поворот` без дублирующих цифровых кнопок.
  - Обновлён русский внутриигровой оверлей RmlUi (`Esc` / `Select`) в единой морской палитре.

---

## Установка (Windows и Linux / Steam Deck)

- **Стабильный релиз `v1.5` и пререлизы `v1.6-beta`:** доступны на странице **[Releases](https://github.com)**.
- **Linux / Steam Deck:**
  ```bash
  chmod +x Ecco_the_Dolphin_Linux_Setup_v15.run
  ./Ecco_the_Dolphin_Linux_Setup_v15.run
  ```
- **KDE Plasma 6 (Dolphin):** откройте *Свойства -> Права -> Является выполняемым* и при первом запуске ярлыка подтвердите *Доверять и запустить*.

---

## Документация проекта

- **[AI_CONTEXT_README.txt](AI_CONTEXT_README.txt)** — краткий паспорт проекта и карта файлов.
- **[PROJECT_CONTEXT.md](PROJECT_CONTEXT.md)** — техническая архитектура движка, лаунчера и профилей.
- **[ROADMAP_v1.6.md](ROADMAP_v1.6.md)** — план развития ветки `v1.6-beta` (Менеджер сохранений VMU `[F3 / X]` и HD-оверлей VMU).
- **[TROUBLESHOOTING_AND_TRAPS.md](TROUBLESHOOTING_AND_TRAPS.md)** — база знаний по сборке, RmlUi и решению типовых проблем.

---

## Благодарности и лицензия

- Оригинальная игра: *Ecco the Dolphin: Defender of the Future* © 2000 Sega / Appaloosa Interactive.
- Рекомпилятор и рантайм: `dreamcomp` / `dream-recomp` / `Flycast`.
- Лицензия кода порта и инструментов: **GPL-2.0** (см. `LICENSE`).
