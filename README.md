# Рождественская постановка 2026 — «Я просто хочу свята…»

Единое место для всех материалов постановки и истории правок: сценарий, канон, свет, звук, видео, тайминги и аудио.

Для безопасности в репозитории (включая историю) нет адреса площадки, дат и времени показов и реквизитов организаций. Не добавляйте их.

## Главное
| Файл | Что |
|---|---|
| [`production-bible.md`](production-bible.md) | Канон: текущее решение, бриф, общие правила и запреты |
| [`script/svyato/full-v2.md`](script/svyato/full-v2.md) | **Текущий сценарий** (редакция 2) |
| [`script/svyato/actor-cues.md`](script/svyato/actor-cues.md) | Подсказки актёрам для суфлёра: строка = время от начала видео + реплика или действие (▸) |
| [`timing/timeline.csv`](timing/timeline.csv) | Тайминг всех 225 реплик: номер, сцена, актёр, начало, слот, текст |
| [`light/lighting-tz.md`](light/lighting-tz.md) | ТЗ на автоматический свет, v2 |
| [`light/dmx/`](light/dmx/README.md) | Программа света (DMX) — установка и запуск в её README; там же отдельный свет для проповеди (`shows/sermon.py`) и автосвет под живую музыку (`shows/live.py`) |

## Структура
```
production-bible.md      канон постановки
CLAUDE.md                правила для Claude (синхронизация, безопасность, README)
script/
  svyato/                текущий сценарий: plan, full-v1, full-v2, actor-cues
  archive/               отложенные варианты: offline, yakby («Якби я був там»), dubl («Різдво. Дубль перший»)
concepts/                все концепты и разборы критиков
light/
  lighting-tz.md         ТЗ на свет v2
  cues.draft.yaml        109 сигналов света
  video-pulses.yaml      22 видео-сегмента, 270 пульсов контрового
  dmx/                   программа света: код, приборы, шоу, карточка сигналов, инструкция оператора
sound/                   описание музыки, SFX и озвучки (ElevenLabs → Logic)
video/                   видео для проектора
  *.md                   описания: Харків (сц. 2, реплика 46), окна (сц. 2 и 9), творение (сц. 3), сцена 8
  clips/                 22 ролика 1920×1080 без звука: okno_01…08 (сц. 2), s9_okno_1…8 (сц. 9), scena3_*, scena8_1…4
  previews/              превью с голосами для проверки: scena3_*, scena8_*, scena9_vse_okna
timing/                  данные таймлайна (снимок с Mac, ~/Downloads/theatre-voice/)
  timeline.csv           реплики: n, scene, speaker, remark, start, slot, text
  fx.json                музыка S01–S17 и переходы T1_2…T9_10 с привязками
  fx2.json               46 сигналов спецэффектов и 13 сабвуфера
  cast.json, voices.json голоса и настройки озвучки по ролям
  retime-2026-12-21.md   пересчёт света и видео после правок 21.12: сдвиги по репликам, новые старты клипов, сигналы Q было/стало
  retime-2026-12-23.md   то же после правок 23.12 (текущий таймлайн r11)
tools/                   скрипты озвучки и сборки (render, restamp, rebuild_mix, fx, sub, relayout_r10, apply_r11, rebuild_mix_r11, retime_light, nina_tempo…)
audio/
  lines/                 223 реплики, WAV 48 кГц с BWF-меткой времени (встают на место в Logic: To Recorded Position; метки по r10, кроме дорожек 06 и 12 (r12); для остальных — restamp по timeline.csv)
  scenes/                маркеры «СЦЕНА 1…10»
  fx/music2/             музыка S и переходы T — текущие, обработанные версии
  fx/music/              исходники музыки от генерации (до обработки)
  fx/sfx2/               спецэффекты, текущий набор; fx/sfx/ — первая версия
  fx/sub/                звуки сабвуфера; fx/rings/ — мелодии звонков; fx/song/ — детский хор (реплика 129)
  playback/              плейбеки песен группы (24.12): «Прославляй Христа», «Земле радій» — под них свет `song praise` / `song earth`
org/                     организация: подарки детям, грант
```

## Чего здесь нет и почему
- **Полные стемы** (`stems/v2/*.wav`, `dialogue_key.wav`, «29 Музика», «30 Спецефекти», «31 Саб») — по 200–460 МБ, больше лимита GitHub (100 МБ на файл). Пересобираются из `audio/lines`, `audio/fx` и `timing/` скриптом `tools/rebuild_mix.py`.
- **Проект Logic** и бэкапы `backup_v*` — остаются на Mac в `~/Downloads/theatre-voice/`.
- **Ключ ElevenLabs** — никогда не коммитится (`.gitignore`).
- **Сборки видео на весь спектакль** (`spektakl_*.mp4`, 300–700 МБ) и превью `scena2_vse_okna_preview` (102 МБ), `scena9_vse_okna_preview_1` (119 МБ) — больше лимита GitHub; остаются на Mac в `~/Downloads/`. Устаревшие версии (`scena8_hrest*`, `scena8_nadiya*`, `preview_01/02_*`) не перенесены.

## Соответствие путям в проекте claude.ai
| Было (`claude/…`) | Стало |
|---|---|
| production-bible.md | production-bible.md |
| script-svyato/plan.md, full-v1.md, full-v2.md, actor-cues.md | script/svyato/… |
| script/plan.md, script-v2.md, review.md | script/archive/offline/… |
| script-yakby/plan.md, full.md, review-v1.md | script/archive/yakby/… |
| script-dubl/full.md, review-v1.md | script/archive/dubl/… |
| lighting-tz.md | light/lighting-tz.md |
| lighting-cues.draft.yaml | light/cues.draft.yaml |
| lighting-video-pulses.yaml | light/video-pulses.yaml |
| sound-design.md, voice-pipeline.md | sound/… |
| kharkiv-video.md, windows-video.md, creation-video.md, scene8-video.md | video/… |
| retime-2026-12-21.md | timing/retime-2026-12-21.md |
| retime-2026-12-23.md | timing/retime-2026-12-23.md |
| gifts-candy-set.md | org/gifts-candy-set.md |
| concept*.md | concepts/… |

Ссылки внутри документов на старые пути (`claude/…`) оставлены как были. Тексты перенесены без изменений, кроме вырезанных по соображениям безопасности строк.

## Как вести правки
- Одна правка — один коммит с понятным сообщением («Сц. 5: реплика Господаря», «Свет: Q44 фейд 0.4»).
- Сценарий редактируем в `script/svyato/full-v2.md`; историю показывает git, новые копии файла не нужны.
- Изменился таймлайн или переозвучены реплики на Mac — обновить `timing/` и соответствующие файлы в `audio/lines/` одним коммитом.
- README держать актуальным: любое изменение структуры или новых данных отражается здесь в том же коммите.
