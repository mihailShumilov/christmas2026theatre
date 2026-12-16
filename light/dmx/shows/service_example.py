"""Пример: воскресное богослужение. Запуск:
    python -m dmxlight run shows/service_example.py            (с адаптером)
    python -m dmxlight run shows/service_example.py --dry-run  (без адаптера)
Оператор жмёт Enter — переход к следующей кью.
"""
from dmxlight import Cue, breathe, chase, rainbow

# --- Сцены (можно переиспользовать в других сценариях) ---------------------------

PRE_SERVICE = {  # люди собираются: мягкий тёплый фон
    "cobs": {"dimmer": 0.35, "color": "warm_white"},
    "pars": {"dimmer": 0.4, "color": "amber"},
    "bars": {"dimmer": 0.5, "color": "royal_blue"},
    "spot": {"dimmer": 0.0},
}

WORSHIP = {  # прославление: сцена ярко, задник цветной
    "cobs": {"dimmer": 0.9, "color": "warm_white"},
    "pars_left": {"dimmer": 0.8, "color": "purple"},
    "pars_right": {"dimmer": 0.8, "color": "royal_blue"},
    "bars": {"dimmer": 0.9, "color": "lavender"},
    "spot": {"dimmer": 0.7, "pan": 0, "tilt": -30, "gobo": 0, "color_wheel": 0},
}

WORSHIP_CALM = {  # медленная песня
    "cobs": {"dimmer": 0.6, "color": "warm_white"},
    "pars": {"dimmer": 0.5, "color": "royal_blue"},
    "bars": {"dimmer": 0.4, "color": "blue"},
    "spot": {"dimmer": 0.0},
}

SERMON = {  # проповедь: ровный белый на кафедру, без цветных отвлечений
    "cobs": {"dimmer": 1.0, "color": "white"},
    "pars": {"dimmer": 0.25, "color": "warm_white"},
    "bars": {"dimmer": 0.15, "color": "amber"},
    "spot": {"dimmer": 0.0},
}

PRAYER = {  # молитва: приглушённо, тёпло
    "cobs": {"dimmer": 0.25, "color": "candle"},
    "pars": {"dimmer": 0.3, "color": "deep_red"},
    "bars": {"dimmer": 0.3, "color": "amber"},
    "spot": {"dimmer": 0.0},
}

CUES = [
    Cue("Перед служением", PRE_SERVICE, fade=3),
    Cue("Прославление — быстрые", WORSHIP, fade=2,
        effects={"pars": chase(["par1", "par2", "par3", "par4", "par5", "par6"],
                               ["purple", "royal_blue", "magenta"], step=1.5, dimmer=0.8)}),
    Cue("Прославление — медленные", WORSHIP_CALM, fade=4,
        effects={"bars": breathe("bars", period=8, low=0.2, high=0.6)}),
    Cue("Проповедь", SERMON, fade=3),
    Cue("Молитва", PRAYER, fade=5, effects={"cobs": breathe("cobs", period=10, low=0.15, high=0.3)}),
    Cue("Финальная песня (праздник)", WORSHIP, fade=2,
        effects={"bars": rainbow(["bar1", "bar2"], period=15, dimmer=0.9)}),
    Cue("Выход людей", PRE_SERVICE, fade=4),
]
