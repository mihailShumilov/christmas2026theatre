# DMX Light: автоматизация света в церкви

Python-скрипты для света Free Color через адаптер **DMXking ultraDMX MAX**
(он говорит на протоколе Enttec DMX USB Pro). Позже можно подключить пульт на ту же линию.

```
dmx-light/
  fixtures/        профили приборов (карты каналов) — YAML
  patch.yaml       кто на каком адресе + группы (cobs, pars, bars, spot…)
  dmxlight/        библиотека: драйвер, профили, движок сцен/фейдов/эффектов, CLI
  shows/           сценарии мероприятий (список кью)
  docs/channel-maps.md   карты каналов с пометками, что проверено, а что догадка
```

## Установка (macOS)
```bash
cd dmx-light
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m dmxlight ports        # адаптер появится как /dev/cu.usbmodem…
python -m dmxlight patch        # таблица адресов
```
Драйвер на macOS не нужен: ultraDMX MAX — USB CDC-устройство.

## Первый запуск
1. На каждом приборе выставить адрес и режим как в `patch.yaml` (или поправить `patch.yaml` под текущие настройки).
2. `python -m dmxlight test --step 2`: приборы по очереди загорятся белым. Так проверяются адреса.
3. `python -m dmxlight run shows/service_example.py`: Enter = следующая кью, `b` = назад, `q` = выход.
4. Без адаптера всё можно прогнать с `--dry-run` (печатает каналы).

## Как писать сцену
```python
WORSHIP = {
    "cobs": {"dimmer": 0.9, "color": "warm_white"},
    "pars_left": {"dimmer": 0.8, "color": "purple"},
    "bars": {"dimmer": 0.9, "color": "#4060ff"},
    "spot": {"dimmer": 0.7, "pan": 0, "tilt": -30, "gobo": 0},
}
```
* `dimmer` 0..1; `color`: имя из `dmxlight/colors.py`, `#RRGGBB`, `(r,g,b)` или dict эмиттеров.
* `strobe` 0..1 (скорость), `None` значит без строба.
* `pan` / `tilt` в градусах от центра (только spot).
* Любой канал профиля по имени: `gobo=40`, `macro=12`, `shutter="open"`, `control="motor_reset"`.
* Эффекты: `breathe`, `chase`, `rainbow`, `pixel_wave` (для WASH 243 в 24ch).

## Что надо проверить на месте
* Версия **COB200** (RGBW или White) и её режим: профиль 8ch/6ch пока догадка.
* **MINI SPOT 60 HALO**: на сайте указано 11/13 каналов, а в файлах производителя 10/12.
* Значения каналов Macro у P1815 и канал кольца HALO у спота.
