"""Тест-сценка на первой ферме (19.12). Enter — следующий шаг.
    python -m dmxlight run shows/truss_scene.py --patch patch_truss.yaml     (--dry-run — без адаптера)
Сначала: `python -m dmxlight test --patch patch_truss.yaml` (порядок/адреса) и `aim spot` / `aim k200` (центр сцены),
иначе головы светят в home = [0, 0] — у висящих головой вниз это примерно прямо вниз под ферму.
"""
from dmxlight import Cue

HEAD_OFF = {"dimmer": 0.0}
SPOT_W = {"dimmer": 0.8, "color_wheel": 0, "gobo": 0, "auto_mode": 0, "control": 0, "ring": 0}
K_W = {"dimmer": 0.8, "color_wheel": 0, "gobo": 0, "gobo_fixed": 0, "gobo_rotation": 0, "prism": 0,
       "iris": 0, "zoom": 128, "focus": 128, "pt_speed": 40, "control": 0}

CUES = [
    Cue("1. Фронт: только COB, тёплый 60 %", {"cobs": {"dimmer": 0.6, "color": "warm_white"},
                                             "heads": HEAD_OFF}, fade=2, replace=True),
    Cue("2. + новые PAR — свет в лицо (всё тёплое 70 %)", {"front": {"dimmer": 0.7, "color": "warm_white"}}, fade=3),
    Cue("3. Только левая сторона (кімната): fpar1, cob1, cob2, fpar2",
        {"front_left": {"dimmer": 0.75, "color": "warm_white"}}, fade=2, replace=True),
    Cue("4. Только правая сторона (Библия): fpar3, cob3, cob4, fpar4",
        {"front_right": {"dimmer": 0.75, "color": "warm_white"}}, fade=2, replace=True),
    Cue("5. Ночь: фронт синий 20 %", {"front": {"dimmer": 0.2, "color": "royal_blue"}}, fade=4, replace=True),
    Cue("6. Ангел: два луча в центр (Mini Spot + K200), фронт синий 10 %",
        {"front": {"dimmer": 0.1, "color": "royal_blue"}, "spot": SPOT_W, "k200": K_W}, fade=0.3, replace=True),
    Cue("7. Хор ангелов: K200 вращающаяся призма", {"k200": dict(K_W, prism=210, focus=100)}, fade=1),
    Cue("8. Звезда: K200 гобо-звезда, Mini Spot погас", {"spot": HEAD_OFF, "k200": dict(K_W, prism=0, gobo=180)}, fade=1),
    Cue("9. Всё тёплое 80 % (финал)", {"front": {"dimmer": 0.8, "color": "warm_white"}, "heads": HEAD_OFF}, fade=3,
        replace=True),
    Cue("10. Затемнение", {}, fade=3, replace=True),
]
