# Свет постановки — программа (DMX)

Автоматический свет «Я просто хочу свята…»: Python, адаптер **DMXking ultraDMX MAX**, приборы Free Color.
Свет идёт по своим часам вместе с mp3 фонограммы (звук — с другого устройства, Logic на спектакле не нужен).

**Инструкция оператора — [`docs/christmas_tc_README.md`](docs/christmas_tc_README.md)**, печатная карточка сигналов — [`docs/christmas_tc_sheet.md`](docs/christmas_tc_sheet.md),
сводный список правок Michael с привязками (для переноса при новой озвучке) — [`docs/pravki_michael.md`](docs/pravki_michael.md),
калибровка точек луча и головы по сценам (`calib`) — [`docs/aim_calibration.md`](docs/aim_calibration.md),
план к субботе 19.12 (K200, 4 PAR, дым, ферма) — [`docs/plan_19-12.md`](docs/plan_19-12.md).

**Ферма перед сценой (19.12):** патч `patch_truss.yaml` (10 приборов, шаг 16), тест-сценка `shows/truss_scene.py`:
`python -m dmxlight run shows/truss_scene.py --patch patch_truss.yaml`. K200 на 129 (без сдвига), COB4 на 145. Для перекрытий адресов в патче есть `skip` / `fixed` / `limit` (см. `dmxlight/rig.py`).
Ферма над сценой: 6 PAR (177–257), bar1 273, bar2 289, дым 305 — в том же `patch_truss.yaml`.
Тест всех приборов по очереди (Enter — следующий, по 4 режима; дым — 3 с по `y`): `python -m dmxlight run shows/fixture_test.py --patch patch_truss.yaml`.
Спектакль по таймингу на ферме: `python -m dmxlight run shows/christmas_tc.py --patch patch_truss.yaml` — шоу берёт только
приборы из патча (остальные пропускает), новые PAR добавлены к лицам (ROOM — fpar1/2, правая сторона — fpar3/4), K200 = голова в зал.

## Установка на Mac (один раз)
```bash
git clone https://github.com/mihailShumilov/christmas2026theatre.git ~/christmas2026theatre
cd ~/christmas2026theatre/light/dmx
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m dmxlight ports     # адаптер — /dev/cu.usbmodem…
python -m dmxlight patch     # адреса приборов
```

## Спектакль
```bash
cd ~/christmas2026theatre/light/dmx && source .venv/bin/activate
git pull                                         # последние правки
python shows/christmas_tc.py check               # время сигналов, ошибки, видео-клипы, переезды головы
python -m dmxlight run shows/christmas_tc.py     # спектакль (--dry-run — без адаптера)
```
В шоу: `start 3` вместе с Play на mp3, `=21:05` — перейти к времени, `=Q18` — к сигналу, `p` пауза, `h` HOLD,
`alarm` тревога, `s` уровни, `full cob3` — прибор на 100 % поверх шоу (ещё раз — как было; `full off` — снять все). `song praise` / `song earth` — свет под плейбеки песен (в режиме `lumen` — сам по имени файла), `general` — общая сцена, `welcome` — режим встречи, пока зал заполняется (сам уходит в начало по `start` или по play в LumenStage). Полный список — в инструкции оператора.

## Проповедь: свет с зеркальцем и лучом (Michael 24.12)
В шоу постановки — команда **`sermon`** (или `проповедь`): за 4 с свет плавно перетекает из текущего в свет для речи, без погасания.
Пока идёт проповедь, часы шоу и LumenStage свет не меняют. `q` дважды — за 4 с назад к тому, что сейчас показывает шоу
(или к HOLD, встрече, `general`). Часы шоу во время проповеди не останавливаются. Код — `shows/sermon.py`, в `christmas_tc.py` только вход, выход и переход.
Без команды шоу светит как раньше (24.12 сверено покадрово). Запасной вариант без шоу: `python3 shows/sermon.py` (шоу при этом должно быть закрыто; `--sim` — в браузере).
Клавиши без Enter: `1` речь (уровни как у `general`), `2` приглушить (COB2 и COB3 на 25 %), `3` луч K200, `4` возврат общего света
вручную (`↑`/`↓`, пробел — сам за 15 с; луч гаснет по мере возврата). `Enter` — следующая фаза, `b` — назад, `↑`/`↓` в любой фазе —
яркость того, что в ней главное, `l` — луч отдельно. `n` дважды — наводка луча (клавиши как в `calib`), точка пишется в
`shows/sermon/point.yaml`, не в `positions.yaml`. Уровни и время переходов — `shows/sermon/settings.yaml`.

## Синхронизация с LumenStage — свет за видео (Michael 21.12)
LumenStage на другом компьютере показывает одно длинное видео (mp3 спектакля внутри, с 0:00) и шлёт по сети OSC
`/lumenstage/video` на UDP-порт 7778. В шоу команда **`lumen`** — свет идёт за временем видео: play — идёт,
пауза — замирает, перемотка — переходит в новую точку (мягко за 0,5 с), stop или пропала связь (>1 с) — держит текущий свет.
`clock` — назад к своим часам (запуск по умолчанию не изменился). В режиме lumen `+0.1` / `-0.1` сдвигают свет относительно
видео, `lumen 0` — сброс; `lw` — строка состояния раз в секунду (связь, состояние, время видео, расхождение в мс, что горит),
Enter — то же один раз. Настройки — `rig_map.yaml → lumenstage` (порт, смещение). Один раз: `pip3 install python-osc`;
macOS при первом `lumen` может спросить про входящие соединения для Python — «Разрешить».
Проверка без второго компьютера: в другом окне `python3 tools/lumenstage_sim.py` (p — play/пауза, `21:05` — перемотка,
s — stop, n — обрыв связи на 3 с) или `--demo`; на другой компьютер — `--host <IP>`.

## Симулятор дома — свет без приборов (Michael 20.12)
Вместо адаптера сцена рисуется в браузере: кімната слева, историческая справа, обе фермы, контровой, бары на стене,
лучи Mini Spot и K200 (pan/tilt, зум, ирис, звезда, призма), дым, экран с видео-клипом. Шоу то же самое, с теми же командами.
```bash
python -m dmxlight run shows/christmas_tc.py --patch patch_truss.yaml --sim
#   откроется http://127.0.0.1:8765 ; --audio ~/путь/фонограмма.mp3 — сразу со звуком (или выбрать mp3 на странице)
#   --video-dir ~/christmas2026theatre/video/clips — клипы на экран (по умолчанию ищутся там сами)
```
На странице: ▶/пробел — пуск и пауза mp3 (часы шоу идут за звуком), ←/→ — ∓5 с, клик по шкале — перейти,
поле «команда шоу» — то же, что в терминале (`=Q18`, `h`, `bo`, `fx`…), **📍 Метка (M)** — записать время и сигнал,
список меток копируется кнопкой и присылается Claude для правки таймингов. Справа внизу — план сверху (куда бьют лучи в зале).
`calib` и `aim` в симуляторе выключены (они перезаписали бы `positions.yaml`). Где висит прибор и куда светит —
`sim_layout.yaml` (по фото зала: фермы 8,6 и 6,4 м, экран высоко над PAR1–3, выступ с крестом, бары у выступа, дым под крестом; лучи голов считаются от `home` = центр сцены и
сведены так, что NARR/K_NARR попадают на Оповідача в ближнем левом углу; остальные точки примерно — смотреть на месте).
Работает и с другими шоу: `python -m dmxlight run shows/fixture_test.py --patch patch_truss.yaml --sim`.

## Рабочая копия на Mac: `~/apps/dmx-light` (Michael 16.12)
Репетиции идут из `/Users/mihailshumilov/apps/dmx-light` — копии этой папки `light/dmx`. Там рядом с шоу лежат копии
общих файлов ТЗ: `shows/christmas_tc/cues.yaml` (= `light/cues.draft.yaml`) и `shows/christmas_tc/video_pulses.yaml`
(= `light/video-pulses.yaml`). В `rig_map.yaml → files` указаны оба варианта, берётся первый найденный, поэтому одни и те же
файлы работают и в репо, и в `dmx-light`. После правок в репо копию обновляет Claude (или вручную: всё из `light/dmx` +
два файла ТЗ под этими именами). Наведённые на месте позиции (`aim` → `positions.yaml`) переносить обратно в репо.
```bash
cd ~/apps/dmx-light && source .venv/bin/activate      # если venv там есть
python shows/christmas_tc.py check
python -m dmxlight run shows/christmas_tc.py
```

## Что где
```
light/
  lighting-tz.md        ТЗ на свет (v2) — от звукового проекта
  cues.draft.yaml       список сигналов (шоу читает его напрямую)
  video-pulses.yaml     видео-сегменты и пульсы контрового (шоу читает напрямую)
  dmx/
    dmxlight/           библиотека: драйвер ultraDMX, профили, движок, CLI (подробно — README_dmxlight.md)
    fixtures/           профили приборов (карты каналов)
    patch.yaml          адреса и группы приборов
    sim_layout.yaml     геометрия сцены для симулятора (--sim): где висят приборы, куда светят
    dmxlight/sim.py, sim.html   симулятор в браузере вместо адаптера
    dmxlight/lumenstage.py      приём времени видео из LumenStage (OSC), режим lumen
    tools/lumenstage_sim.py     имитатор LumenStage для проверки режима lumen
    tools/video_luma.py         яркость роликов окон → shows/christmas_tc/data/video_luma.json (контровой гаснет с видео)
    tools/song_analyze.py       разбор плейбеков песен (громкость, доли, части) → shows/christmas_tc/data/songs.json
    shows/christmas_tc.py           шоу по часам фонограммы (основное)
    shows/christmas_tc/rig_map.yaml группы ТЗ → наши приборы, палитры, видео-слой, голова в зал
    shows/christmas_tc/effects.yaml «живые» эффекты по смыслу сцен
    shows/christmas_tc/positions.yaml позиции луча и головы (aim ИМЯ перезаписывает)
    shows/christmas_tc/data/        копия timeline.csv, fx.json, fx2.json + line_ends.csv (концы реплик по звуку)
                                    + voice_env.json (громкость голоса и музыки для «эквалайзера» контрового)
    shows/sermon.py                 свет для проповеди, 4 фазы вручную (команда sermon в шоу или отдельно)
    shows/sermon/settings.yaml      его уровни и переходы; point.yaml — точка луча (пишет наводка)
    shows/christmas_2026.py         старый ручной вариант (GO по сигналам, ред. 1) — архив
    docs/               инструкция оператора, карточка, карты каналов
```
Звук и таймлайн берутся из `~/Downloads/theatre-voice/` на Mac (если нет — копия в `shows/christmas_tc/data/`).
Если звук переделали: `python shows/christmas_tc.py build` (концы реплик и громкость для эквалайзера; нужен numpy,
файлы берутся из `~/Downloads/theatre-voice` или из `audio/` репозитория), `check`, закоммитить `data/`.

Логи показов (`shows/christmas_tc/logs/`) в git не попадают.
