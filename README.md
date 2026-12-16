# Рождественская постановка 2026 — «Я просто хочу свята…»

Репозиторий — единое место для всех материалов постановки и истории правок. Первый коммит фиксирует состояние документов проекта claude.ai «Рождественская постановка 2026» на 16.12.2026 без изменений, кроме одного: для безопасности из репозитория (включая историю) убраны адрес площадки, даты и время показов и реквизиты заявителя гранта.

## Главное
| Файл | Что |
|---|---|
| [`production-bible.md`](production-bible.md) | Канон: текущее решение, бриф, общие правила и запреты |
| [`script/svyato/full-v2.md`](script/svyato/full-v2.md) | **Текущий сценарий** (редакция 2) |
| [`light/lighting-tz.md`](light/lighting-tz.md) | ТЗ на автоматический свет, v2 |
| [`light/dmx/README.md`](light/dmx/README.md) | Программа света: установка, запуск, инструкция оператора |

## Структура
```
production-bible.md      канон постановки
script/
  svyato/                текущий сценарий «Я просто хочу свята…»: plan, full-v1, full-v2
  archive/               отложенные варианты: offline, yakby («Якби я був там»), dubl («Різдво. Дубль перший»)
light/                   свет: ТЗ, список сигналов (cues), видео-пульсы контрового
  dmx/                   программа света (Python, ultraDMX MAX): запуск — light/dmx/README.md
sound/                   звук: музыка и SFX, озвучка голосами (ElevenLabs → Logic)
video/                   видео для проектора: окна (сц. 2 и 9), творение (сц. 3), сцена 8
concepts/                все концепты и разборы критиков
org/                     организация: подарки детям, грант
```

## Соответствие старым путям в проекте claude.ai
| Было (`claude/…`) | Стало |
|---|---|
| production-bible.md | production-bible.md |
| script-svyato/plan.md, full-v1.md, full-v2.md | script/svyato/… |
| script/plan.md, script-v2.md, review.md | script/archive/offline/… |
| script-yakby/plan.md, full.md, review-v1.md | script/archive/yakby/… |
| script-dubl/full.md, review-v1.md | script/archive/dubl/… |
| lighting-tz.md | light/lighting-tz.md |
| lighting-cues.draft.yaml | light/cues.draft.yaml |
| lighting-video-pulses.yaml | light/video-pulses.yaml |
| sound-design.md, voice-pipeline.md | sound/… |
| windows-video.md, creation-video.md, scene8-video.md | video/… |
| gifts-candy-set.md | org/gifts-candy-set.md |
| concept*.md | concepts/… |

Ссылки внутри документов на старые пути (`claude/…`) оставлены как были.

## Как вести правки
- Одна правка — один коммит с понятным сообщением («Сц. 5: реплика Господаря», «Свет: Q44 фейд 0.4»).
- Сценарий редактируем в `script/svyato/full-v2.md`; историю показывает git, новые копии файла не нужны.
- Большие медиа (wav, mp4, проект Logic) в репозиторий не кладём — они живут на Mac в `~/Downloads/theatre-voice/`.
