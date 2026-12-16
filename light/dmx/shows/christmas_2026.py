"""Рождественская постановка 2026 «Я ПРОСТО ХОЧУ СВЯТА…» (редакция 2).

Запуск:
    python -m dmxlight run shows/christmas_2026.py --dry-run   (без адаптера)
    python -m dmxlight run shows/christmas_2026.py             (с адаптером)

Управление:
    Enter        — GO, следующая кью
    40           — перейти к кью Q40 (номера как в сценарии: [СВІТЛО Q40])
    #12          — перейти к 12-й строке списка
    b            — назад на одну строку
    aim ирина    — навести голову на точку (WASD), напечатает строку для SPOT_POS / WIN_POS
    list         — показать список
    q            — выход (плавное затемнение)

Номера Q1…Q67 совпадают с ремарками [СВІТЛО Qn] в тексте сценария.
Строки «↳» идут сами (follow): голова гаснет, переезжает в темноте и загорается,
оператору ничего жать не надо.

РАССТАНОВКА (Michael, 2026-12-08):
  * Все COB светят на сцену с балкона. Делёж на зоны ниже — cob1 кімната, cob2+cob3
    подиум, cob4 Оповідач — работает, только если каждый COB довернуть на свой участок.
  * Экран на задней стене, сильно выше пятна COB.
  * «Вікна» — люди сидят в зале как слушатели. Их выделяет отдельная поворотная
    голова (zoom wash, будет докуплена). Пока её нет, WIN_FIXTURE = "spot" и окна
    делает спот. Когда появится: добавить профиль и строку в patch.yaml, имя
    прибора вписать в WIN_FIXTURE — больше ничего менять не надо.
ДОПУЩЕНИЯ:
  * PAR у задней стены: par3, par4 — центральные (контровой «источник», «свет ангела»).
    Подтверждено 2026-12-10: сторона cob1/cob2 = par4-6 + bar2, сторона cob3/cob4 = par1-3 + bar1,
    т.е. кімната (cob1) освещается сбоку par4-6/bar2, Оповідач (cob4) — par1-3/bar1.
  * WASH 243 — «небо» на задней стене; если их свет дотягивается до экрана — SKY_WITH_SCREEN.
  * Позиции (SPOT_POS, WIN_POS), гобо «звезда», цвета спота — заглушки, навести aim.
  * Свет в зале и реле гирлянды не на DMX — их делает человек (пометки в кью).
"""
from __future__ import annotations

import math
import random

from dmxlight import Cue, CueList, breathe

# ============================ НАСТРОЙКИ ========================================

ROOM = ["cob1"]                 # кімната слева
PODIUM = ["cob2", "cob3"]       # подиум, центр
NARR = ["cob4"]                 # Оповідач справа + правая авансцена
BACK = ["par3", "par4"]         # контровой центр за подиумом
SIDE = ["par1", "par2", "par5", "par6"]
SKY = ["bar1", "bar2"]          # задняя стена

SKY_WITH_SCREEN = 1.0           # если «небо» засвечивает экран — поставить 0.3 или 0

# Кто выделяет «вікна» в зале: "spot" сейчас, имя новой головы — когда купите.
WIN_FIXTURE = "spot"
WIN_COLOR = "warm_white"        # цвет для головы-wash (у спота — белый)
WIN_EXTRA = {}                  # доп. каналы новой головы, напр. {"zoom": 40} — по её инструкции

# Позиции спота. SPOT_HOME — центр сцены, наведён Michael 2026-12-10 (patch.yaml, home).
# Спот СТОИТ на полу балкона: tilt -135 — предел вниз (≈45° ниже горизонта), а центр уже на -132.
# Значит точки ближе к балкону (авансцена, зал) спот физически не достанет — tilt обрезается на -135.
# Остальные точки — смещения (Δpan, Δtilt) от центра; ЗАГЛУШКИ — уточнить командой aim.
# Направление Δpan (лево/право) не проверено: если «мария» уехала вправо — поменять знак.
SPOT_HOME = (-96, -132)


def _rel(dpan, dtilt):
    return (SPOT_HOME[0] + dpan, max(-135, min(135, SPOT_HOME[1] + dtilt)))


SPOT_POS = {  # сцена, спот на балконе
    "PARK":   _rel(0, 30),        # чуть выше центра, на заднюю стену
    "мария":  _rel(-10, 0), "иосиф": _rel(12, 0), "ясли": _rel(0, -2),
    "костёр": _rel(0, -3),  "звезда": _rel(0, 40), "ирод": _rel(25, 0),
    # вспышки «відлуння» в зале: спот с пола балкона вниз в зал НЕ достанет (предел tilt) —
    # оставлено на будущую голову; пока светит в ближнюю к залу часть сцены
    "максим_зал": _rel(45, -3), "лиля_зал": _rel(-80, -3),
}
WIN_POS = {   # люди-«вікна» в зале
    "PARK":     (0, -80),
    "ирина":    (-60, -60), "вероника": (-45, -60), "максим": (45, -60), "роман": (60, -60),
    "лиля":     (-80, -65), "оля":      (-70, -70), "сергей": (70, -70), "назар": (80, -65),
    "все":      (0, -65),   # все окна сразу (финал) — на новой голове открыть zoom пошире
}
SPOT_WHITE = 0          # color_wheel: 0-9 белый
SPOT_FIRE = 40          # color_wheel: красный/оранжевый — ПОДОБРАТЬ (10-139 выбор цвета)
SPOT_STAR_COLOR = 60    # color_wheel: жёлтый — ПОДОБРАТЬ
GOBO_OPEN = 0
GOBO_STAR = 16          # gobo: 8-63 фиксированные — ПОДОБРАТЬ «звёздочку»

# Цвета постановки
NIGHT = "#1430a0"       # ночное синее
DEEP_NIGHT = "#081a6e"
COLD = "#5a78c8"        # холодная полутьма (сцена 3)
DAWN = {"red": 0.9, "green": 0.35, "blue": 0.45, "white": 0.1}   # предрассветный
MORNING = {"white": 0.9, "amber": 0.8, "red": 0.15}              # тёплое утреннее
DAY = {"white": 1.0, "amber": 0.25}
CROSS_BG = {"red": 0.55, "blue": 0.25, "amber": 0.1}             # фон для силуэта креста

# ============================ ПОСТРОЕНИЕ СЦЕН =================================

MOVERS = ["spot"] + ([WIN_FIXTURE] if WIN_FIXTURE != "spot" else [])


def look(room=0, podium=0, narr=0, back=0, side=0, sky=0,
         room_c="warm_white", podium_c="warm_white", narr_c="warm_white",
         back_c="warm_white", side_c="amber", sky_c=NIGHT,
         spot=None, spot_dim=0.6, spot_color=SPOT_WHITE, gobo=GOBO_OPEN,
         win=None, win_dim=0.6):
    """Собирает сцену по зонам.
    spot = точка из SPOT_POS (сцена), win = точка из WIN_POS (люди в зале); None = погашено."""
    s = {}
    for names, d, c in ((ROOM, room, room_c), (PODIUM, podium, podium_c), (NARR, narr, narr_c),
                        (BACK, back, back_c), (SIDE, side, side_c), (SKY, sky * SKY_WITH_SCREEN, sky_c)):
        for n in names:
            s[n] = {"dimmer": d, "color": c}
    s["spot"] = {"dimmer": spot_dim if spot else 0.0, "_pos": ("spot", spot) if spot else None,
                 "color_wheel": spot_color, "gobo": gobo, "auto_mode": 0, "control": 0, "ring": 0}
    if WIN_FIXTURE == "spot":
        if win and not spot:  # временно: окна делает спот
            s["spot"].update({"dimmer": win_dim, "_pos": ("win", win), "color_wheel": SPOT_WHITE, "gobo": GOBO_OPEN})
    else:
        s[WIN_FIXTURE] = dict(WIN_EXTRA, dimmer=win_dim if win else 0.0, color=WIN_COLOR,
                              _pos=("win", win) if win else None)
    return s


def flicker(target="spot", base=0.35, depth=0.15):
    """Мерцание костра."""
    rnd = random.Random(7)
    state = {"v": base, "t": 0.0}

    def eff(t, rig):
        if t - state["t"] > 0.09:
            state["t"] = t
            state["v"] = base + depth * (rnd.random() - 0.5) * 2 + 0.05 * math.sin(t * 7)
        return {target: {"dimmer": max(0.0, state["v"])}}
    return eff


# Комнатный свет во время библейских сцен («м'яке світло»)
ROOM_SOFT = 0.18
# Оповідач виден почти всегда
N = 0.35

# (метка, сцена, fade, заметка, [effects], [follow])
STEPS = [
    ("Q0",  look(room=0.25, narr=0.2, sky=0.25, sky_c="royal_blue"), 3,
     "ПРЕДШОУ: зал заходит. Свет зала — вручную полный"),
    ("Q0a", look(), 4, "Зал гасят вручную → темно, актёры на места"),

    # --- СЦЕНА 1 «Мені просто хочеться свята» ---------------------------------
    ("Q1",  look(room=0.65, narr=0.15, side=0.15, sky=0.12, sky_c="amber"), 4,
     "СЦ.1 Кімната: тепло, приглушено. ЗВУК S1"),
    ("Q2",  look(room=0.15, narr=0.25, sky=0.05, sky_c="amber"), 6,
     "Кімната медленно в полутьму (после слов Оповідача)"),

    # --- СЦЕНА 2 «Місто, яке чекає» -------------------------------------------
    ("Q3",  look(narr=N, sky=0.12, sky_c=DEEP_NIGHT, win="все", win_dim=0.12), 4,
     "СЦ.2 Вікна (люди в зале) едва проступают. ЭКРАН Харків. ЗВУК S2"),
    ("Q4",  look(narr=0.15, sky=0.1, sky_c=DEEP_NIGHT, win="ирина", win_dim=0.55), 1.5, "Вікно Ірини"),
    ("Q5",  look(narr=0.15, sky=0.1, sky_c=DEEP_NIGHT, win="вероника", win_dim=0.55), 1.5, "Вікно Вероніки"),
    ("Q6",  look(narr=0.15, sky=0.1, sky_c=DEEP_NIGHT, win="максим", win_dim=0.55), 1.5, "Вікно Максима"),
    ("Q7",  look(narr=0.15, sky=0.1, sky_c=DEEP_NIGHT, win="роман", win_dim=0.55), 1.5, "Вікно Романа"),
    ("Q8",  look(narr=0.15, sky=0.1, sky_c=DEEP_NIGHT, win="лиля", win_dim=0.55), 1.5, "Вікно Лілі"),
    ("Q9",  look(narr=0.15, sky=0.1, sky_c=DEEP_NIGHT, win="оля", win_dim=0.55), 1.5, "Вікно Олі"),
    ("Q10", look(narr=0.15, sky=0.1, sky_c=DEEP_NIGHT, win="сергей", win_dim=0.55), 1.5, "Вікно Сергія"),
    ("Q11", look(narr=0.15, sky=0.1, sky_c=DEEP_NIGHT, win="назар", win_dim=0.55), 1.5, "Вікно Назара"),
    ("Q12", look(room=0.4, narr=N, sky=0.08, sky_c=DEEP_NIGHT), 4,
     "Вікна гаснут до силуэтов, мягко кімната (Ліза и Ніна)"),

    # --- СЦЕНА 3 «На початку була любов» --------------------------------------
    ("Q13", look(room=ROOM_SOFT, podium=0.35, podium_c="gold", narr=N, back=1.0, back_c="gold",
                 side=0.55, side_c="amber", sky=0.8, sky_c="gold"), 4,
     "СЦ.3 Золотое, торжественное; сильный источник в глубине (центр. PAR). ЗВУК S3",
     {"sky": breathe("bars", period=9, low=0.6, high=0.85)}),
    ("Q14", look(room=ROOM_SOFT, podium=0.25, podium_c=COLD, narr=N, back=0.9, back_c="gold",
                 side=0.1, side_c="blue", sky=0.3, sky_c=COLD), 5,
     "Центр остаётся, люди — в холодной полутьме"),
    ("Q15", look(room=0.6, narr=N, back=0.15, back_c="gold", sky=0.08, sky_c=COLD), 3,
     "Кімната (Вова и гирлянда). ЗВУК S3 затихает"),
    ("Q16", look(room=0.2, narr=N, sky=0.05), 3, "Кімната в полутьму; ангелы и люди уходят"),

    # --- СЦЕНА 4 «Звістка з неба» ---------------------------------------------
    ("Q17", look(room=ROOM_SOFT, podium=0.15, narr=N, sky=0.15, sky_c="lavender",
                 spot="мария", spot_dim=0.55), 3, "СЦ.4 Мягкий свет на Марии. ЗВУК S4"),
    ("Q18", look(room=ROOM_SOFT, podium=0.7, podium_c="cool_white", narr=N, back=1.0, back_c="white",
                 side=0.6, side_c="white", sky=0.9, sky_c="white", spot="мария", spot_dim=0.8), 1.0,
     "ЯРКОЕ БЕЛОЕ — Гавриїл"),
    ("Q19", look(room=ROOM_SOFT, podium=0.12, narr=N, sky=0.12, sky_c="lavender",
                 spot="мария", spot_dim=0.5), 4, "Свет ангела гаснет, Мария одна"),
    ("Q20", look(room=ROOM_SOFT, podium=0.2, narr=N, side=0.25, side_c="amber",
                 spot="иосиф", spot_dim=0.55), 3, "Другая сторона подиума: верстак Йосипа"),
    ("Q21", look(room=ROOM_SOFT, podium=0.12, podium_c=NIGHT, narr=0.2, back=0.85, back_c="cool_white",
                 sky=0.5, sky_c=NIGHT, spot="иосиф", spot_dim=0.3), 3, "Синее ночное; над Йосипом свет ангела"),
    ("Q22", look(room=ROOM_SOFT, podium=0.55, podium_c=MORNING, narr=N, side=0.4, side_c="amber",
                 sky=0.4, sky_c="#ffb070"), 4, "Ангел исчезает; утренний свет"),
    ("Q23", look(room=0.6, podium=0.08, narr=N, sky=0.05, sky_c="amber"), 3, "Подиум в полутьму; кімната"),
    ("Q23e", look(room=0.6, podium=0.08, narr=N, sky=0.05, sky_c="amber", spot="максим_зал", spot_dim=0.5), 0.3,
     "ВІДЛУННЯ: вспышка у Максима (сама гаснет)", None, 1.5),
    ("Q23f", look(room=0.6, podium=0.08, narr=N, sky=0.05, sky_c="amber"), 1.5, "↳ вспышка гаснет"),

    # --- СЦЕНА 5 «Місця немає» ------------------------------------------------
    ("Q24", look(room=ROOM_SOFT, podium=1.0, podium_c=DAY, narr=0.5, back=0.4, back_c="white",
                 side=0.7, side_c="warm_white", sky=0.8, sky_c="sky"), 2, "СЦ.5 Дневное, яркое. ЗВУК S5"),
    ("Q25", look(room=ROOM_SOFT, podium=0.6, podium_c="candle", narr=N, back=0.3, back_c="amber",
                 side=0.5, side_c="orange", sky=0.6, sky_c="orange"), 5, "Вечернее, тёплое. ЗВУК S6"),
    ("Q26", look(room=ROOM_SOFT, podium=0.05, podium_c="candle", narr=0.25, sky=0.1, sky_c=DEEP_NIGHT,
                 spot="ясли", spot_dim=0.4, spot_color=SPOT_WHITE), 4,
     "Улица гаснет, только тёплое пятно у ясель"),
    ("Q27", look(), 1.5, "ПОЛНАЯ ТЕМНОТА, 5 сек тишины (считать про себя)"),
    ("Q28", look(room=0.1, podium=0.25, podium_c="candle", narr=0.15, back=0.35, back_c="candle",
                 sky=0.15, sky_c=DEEP_NIGHT, spot="ясли", spot_dim=0.5), 10,
     "ОЧЕНЬ медленно: тепло у ясель. Колыбельная S7"),
    ("Q29", look(room=0.1, podium=0.1, podium_c="candle", narr=0.2, back=0.2, back_c="candle",
                 sky=0.1, sky_c=DEEP_NIGHT, win="роман", win_dim=0.5), 2, "Вікно Романа"),
    ("Q30", look(room=0.6, podium=0.05, podium_c="candle", narr=N, sky=0.05, sky_c="amber"), 3, "Кімната"),

    # --- СЦЕНА 6 «Радість для всіх» -------------------------------------------
    ("Q31", look(room=ROOM_SOFT, podium=0.15, podium_c=NIGHT, narr=0.25, narr_c=NIGHT,
                 side=0.25, side_c="blue", sky=0.55, sky_c=DEEP_NIGHT,
                 spot="костёр", spot_dim=0.35, spot_color=SPOT_FIRE), 4,
     "СЦ.6 Тёмно-синее; красное пятно костра (мерцает). ЗВУК S8", {"spot_fire": flicker()}),
    ("Q32", look(room=ROOM_SOFT, podium=1.0, podium_c="white", narr=0.8, narr_c="white", back=1.0,
                 back_c="white", side=1.0, side_c="white", sky=1.0, sky_c="white"), 0.3,
     "РЕЗКО ЯРКОЕ БЕЛОЕ — ангел. ЗВУК S9"),
    ("Q32a", look(room=ROOM_SOFT, podium=1.0, podium_c="white", narr=0.8, narr_c="white", back=1.0,
                  back_c="white", side=1.0, side_c="white", sky=1.0, sky_c="white",
                  win="сергей", win_dim=0.2), 2,
     "(не в сценарии) окно Сергія на полтона — на «Слава Богу на висоті» / «Мир…»"),
    ("Q32b", look(room=ROOM_SOFT, podium=0.9, podium_c="warm_white", narr=0.5, back=1.0, back_c="gold",
                  side=0.8, side_c="amber", sky=0.9, sky_c="gold"), 2,
     "(не в сценарии) ПЕСНЯ ангелов S10 ≈3 мин: золото, дышит",
     {"sky": breathe("bars", period=4, low=0.6, high=1.0)}),
    ("Q33", look(room=ROOM_SOFT, podium=0.25, podium_c="#4050c0", narr=0.3, side=0.3, side_c="purple",
                 sky=0.5, sky_c="royal_blue", spot="костёр", spot_dim=0.3, spot_color=SPOT_FIRE), 4,
     "После песни: снова ночь, но теплее", {"spot_fire": flicker(base=0.3)}),
    ("Q34", look(room=ROOM_SOFT, podium=0.3, podium_c="candle", narr=0.3, back=0.45, back_c="candle",
                 sky=0.2, sky_c=NIGHT, spot="ясли", spot_dim=0.55), 4, "Тёплое пятно у ясель (пастухи)"),
    ("Q35", look(room=0.6, podium=0.08, podium_c="candle", narr=N, sky=0.05, sky_c="amber"), 3,
     "Подиум в полутьму; кімната"),
    ("Q36", look(room=0.45, podium=0.05, narr=N, sky=0.05, sky_c="amber", win="лиля", win_dim=0.5), 1.5,
     "Вікно Лілі"),
    ("Q37", look(room=0.6, podium=0.05, narr=N, sky=0.05, sky_c="amber"), 2, "Вікно Лілі гаснет (відлуння)"),

    # --- СЦЕНА 7 «Три дари» ----------------------------------------------------
    ("Q38", look(room=ROOM_SOFT, podium=0.6, podium_c="gold", narr=N, side=0.5, side_c="amber",
                 sky=0.45, sky_c=DEEP_NIGHT, spot="звезда", spot_dim=0.6,
                 spot_color=SPOT_STAR_COLOR, gobo=GOBO_STAR), 4,
     "СЦ.7 Золотистое; поднимается звезда (спот на звезду). ЗВУК S11. Палац Ирода справа"),
    ("Q39", look(room=ROOM_SOFT, podium=0.15, podium_c="gold", narr=N, sky=0.5, sky_c=DEEP_NIGHT,
                 spot="звезда", spot_dim=1.0, spot_color=SPOT_STAR_COLOR, gobo=GOBO_STAR), 3,
     "Палац гаснет, звезда ярче"),
    ("Q40", look(room=ROOM_SOFT, podium=0.6, podium_c="candle", narr=N, back=0.4, back_c="candle",
                 side=0.3, side_c="amber", sky=0.35, sky_c=NIGHT,
                 spot="звезда", spot_dim=0.6, spot_color=SPOT_STAR_COLOR, gobo=GOBO_STAR), 4,
     "Тёплое на подиуме — дом; звезда остаётся"),
    ("Q41", look(room=ROOM_SOFT, podium=0.12, podium_c=NIGHT, narr=0.2, back=0.85, back_c="cool_white",
                 sky=0.5, sky_c=NIGHT, spot="иосиф", spot_dim=0.3), 3,
     "Синее ночное; над Йосипом свет ангела (сон про Египет)"),
    ("Q42", look(room=ROOM_SOFT, podium=0.18, podium_c=NIGHT, narr=N, sky=0.35, sky_c=NIGHT), 2,
     "Ангел исчезает. Бегство (ЗВУК S12)"),
    ("Q43", look(room=ROOM_SOFT, podium=0.08, podium_c=NIGHT, narr=0.25, sky=0.2, sky_c=NIGHT,
                 win="роман", win_dim=0.5), 1.5, "Вікно Романа"),
    ("Q44", look(room=ROOM_SOFT, podium=0.08, podium_c=NIGHT, narr=0.25, sky=0.2, sky_c=NIGHT,
                 win="вероника", win_dim=0.5), 1.5, "Вікно Вероніки"),
    ("Q45", look(room=0.6, narr=N, sky=0.05, sky_c="amber"), 3, "Вікна гаснут; кімната"),

    # --- СЦЕНА 8 «Чому ясла ведуть до хреста?» --------------------------------
    ("Q46", look(room=0.12, narr=0.2, win="назар", win_dim=0.5), 2, "СЦ.8 Вікно Назара"),
    ("Q47", look(room=0.1, podium=0.2, podium_c="#ffd9a0", narr=N, sky=0.08, sky_c=DEEP_NIGHT,
                 spot="ясли", spot_dim=0.35), 3,
     "Назар тускнеет; на подиуме только пустые ясли. ЗВУК S13"),
    ("Q48", look(room=0.08, podium=0.15, podium_c="#ffd9a0", narr=N, sky=0.45, sky_c=CROSS_BG,
                 spot="ясли", spot_dim=0.3), 12, "МЕДЛЕННО проступает силуэт креста (фон за крестом)"),
    ("Q49", look(sky=0.35, sky_c=CROSS_BG), 2, "ПОЛНАЯ ТЕМНОТА, только силуэт креста; тишина 10 сек"),
    ("Q50", look(podium=0.12, podium_c=COLD, narr=0.12, back=0.25, back_c=DAWN, sky=0.3, sky_c=DAWN), 6,
     "Первый предрассветный свет (Мария Магдалина)"),
    ("Q51", look(room=0.3, podium=1.0, podium_c=MORNING, narr=0.7, back=1.0, back_c="gold",
                 side=0.9, side_c="amber", sky=0.9, sky_c="gold"), 0.8,
     "РЕЗКО ярко: тёплое утреннее, креста нет. ЗВУК S14"),
    ("Q52", look(room=0.65, podium=0.25, podium_c=MORNING, narr=N, sky=0.25, sky_c="gold"), 3, "Кімната"),
    ("Q53", look(room=0.4, podium=0.1, podium_c=MORNING, narr=N, sky=0.15, sky_c="gold",
                 win="ирина", win_dim=0.5), 2, "Вікно Ірини (фотография)"),
    ("Q54", look(room=0.65, podium=0.1, podium_c=MORNING, narr=N, sky=0.15, sky_c="gold"), 2, "Вікно Ірини гаснет"),

    # --- СЦЕНА 9 «А якщо мені все одно важко?» --------------------------------
    ("Q55", look(room=0.15, podium=0.12, podium_c="candle", narr=N, side=0.2, side_c="amber",
                 sky=0.2, sky_c="#3a2a70", win="все", win_dim=0.2), 4, "СЦ.9 Подиум и кімната в полутьме; вікна теплее, чем в сц.2. ЗВУК S15"),
] + [
    (q, look(room=0.12, podium=0.1, podium_c="candle", narr=0.2, side=0.2, side_c="amber",
             sky=0.18, sky_c="#3a2a70", win=w, win_dim=0.6), 1.5, f"Вікно: {w.capitalize()}")
    for q, w in (("Q56", "ирина"), ("Q57", "сергей"), ("Q58", "лиля"), ("Q59", "оля"),
                 ("Q60", "роман"), ("Q61", "вероника"), ("Q62", "максим"), ("Q63", "назар"))
] + [
    ("Q64", look(room=0.6, podium=0.1, podium_c="candle", narr=N, side=0.2, side_c="amber",
                 sky=0.15, sky_c="#3a2a70", win="все", win_dim=0.1), 3, "Вікна тускнеют, но не гаснут; кімната"),
    ("Q64e", look(room=0.6, podium=0.1, podium_c="candle", narr=N, side=0.2, side_c="amber",
                  sky=0.15, sky_c="#3a2a70", win="все", win_dim=0.1, spot="лиля_зал", spot_dim=0.45), 0.4,
     "ВІДЛУННЯ: на слове «втомлені» — вспышка у Лілі (сама гаснет)", None, 1.5),
    ("Q64f", look(room=0.6, podium=0.1, podium_c="candle", narr=N, side=0.2, side_c="amber",
                  sky=0.15, sky_c="#3a2a70", win="все", win_dim=0.1), 1.5, "↳ вспышка гаснет"),

    # --- СЦЕНА 10 «Я просто хочу свята…» --------------------------------------
    ("Q65", look(room=0.85, room_c="candle", podium=0.15, podium_c="candle", narr=N, side=0.3,
                 side_c="amber", sky=0.25, sky_c="amber"), 6, "СЦ.10 Кімната теплеет. ЗВУК S16"),
    ("Q66", look(room=1.0, room_c="warm_white", podium=0.9, podium_c="warm_white", narr=0.8, back=0.8,
                 back_c="gold", side=1.0, side_c="amber", sky=0.9, sky_c="gold", win="все", win_dim=0.9), 1.5,
     "ГИРЛЯНДА (реле — вручную, одновременно с GO) + всё тепло. ЗВУК S17"),
    ("Q67", look(room=1.0, podium=1.0, narr=1.0, back=1.0, back_c="gold", side=1.0, side_c="amber",
                 sky=1.0, sky_c="gold", win="все", win_dim=0.8), 3,
     "Полный тёплый свет. СВЕТ ЗАЛА — вручную. Колядка S18",
     {"sky": breathe("bars", period=6, low=0.7, high=1.0)}),
    ("Q68", look(room=0.4, podium=0.5, narr=0.4, side=0.5, side_c="amber", sky=0.4, sky_c="royal_blue"), 5,
     "Поклоны / выход зрителей"),
]

# ====================== ПРЕВРАЩЕНИЕ В СПИСОК КЬЮ ==============================
# Поворотные головы не должны «ехать» горящими. Поэтому:
#  * погашенная голова заранее стоит там, где загорится в следующий раз;
#  * если горящая голова должна перейти на другую точку — вставляются авто-шаги
#    «↳ гаснет» и «↳ едет в темноте»;
#  * погасшая голова сначала гаснет на месте, потом сама переезжает к следующей точке.

PARK = {"spot": ("spot", "PARK"), "win": ("win", "PARK")}


def _lit(sc, m):
    return sc[m]["dimmer"] > 0


def _copy(sc):
    return {k: dict(v) for k, v in sc.items()}


def _non_mover_effects(effects):
    return {k: v for k, v in (effects or {}).items() if not k.startswith("spot")}


def build_cues(steps):
    rows = []
    for st in steps:
        label, scene, fade, note = st[:4]
        rows.append([label, scene, fade, note, st[4] if len(st) > 4 else None, st[5] if len(st) > 5 else None])

    def next_pos(i, m):
        for r in rows[i + 1:]:
            if _lit(r[1], m):
                return r[1][m]["_pos"]
        return PARK["spot" if m == "spot" else "win"]

    out = []
    where = {m: None for m in MOVERS}     # где голова физически стоит
    was_lit = {m: False for m in MOVERS}
    for i, (label, scene, fade, note, effects, follow) in enumerate(rows):
        sc = _copy(scene)
        for m in MOVERS:
            if not _lit(sc, m):
                sc[m]["_pos"] = where[m] if was_lit[m] else next_pos(i, m)
        dark_then_move = [m for m in MOVERS if _lit(sc, m) and was_lit[m] and where[m] != sc[m]["_pos"]]
        move_only = [m for m in MOVERS if _lit(sc, m) and not was_lit[m] and where[m] not in (None, sc[m]["_pos"])]
        if dark_then_move or move_only:
            first = label
            if dark_then_move:
                a = _copy(sc)
                for m in dark_then_move + move_only:
                    a[m]["dimmer"], a[m]["_pos"] = 0.0, where[m]
                out.append([first, a, 0.8, note + " — голова гаснет", _non_mover_effects(effects), 0.9])
                first = "↳"
            mv = _copy(sc)
            for m in dark_then_move + move_only:
                mv[m]["dimmer"] = 0.0
            out.append([first, mv, 0.0, "едет в темноте", _non_mover_effects(effects), 1.3])
            out.append(["↳", sc, max(fade, 1.0), "загорается" if first == "↳" else note, effects, follow])
        else:
            out.append([label, sc, fade, note, effects, follow])
        late = [m for m in MOVERS if not _lit(sc, m) and was_lit[m] and next_pos(i, m) != where[m]]
        for m in MOVERS:
            where[m] = sc[m]["_pos"]
            was_lit[m] = _lit(sc, m)
        if late and out[-1][5] is None:
            out[-1][5] = out[-1][2] + 0.3
            mv = _copy(sc)
            for m in late:
                mv[m]["_pos"] = next_pos(i, m)
                where[m] = mv[m]["_pos"]
            out.append(["↳", mv, 0.0, "голова едет в темноте к след. точке", effects, None])

    cues = []
    for label, scene, fade, note, effects, follow in out:
        sc = {}
        for name, attrs in scene.items():
            a = dict(attrs)
            p = a.pop("_pos", None)
            if name in MOVERS:
                kind, point = p or ("spot", "PARK")
                pan, tilt = (SPOT_POS if kind == "spot" else WIN_POS)[point]
                a["pan"], a["tilt"] = pan, tilt
            sc[name] = a
        title = f"{label:5} {note}" if label != "↳" else f"  ↳   {note}"
        c = Cue(title, sc, fade=fade, effects=dict(effects or {}), follow=follow)
        c.label = label
        cues.append(c)
    return cues


CUES = build_cues(STEPS)


# ============================ ПУЛЬТ ОПЕРАТОРА ==================================

def _aim(engine, name):
    if name in WIN_POS:
        fx, table, extra = WIN_FIXTURE, "WIN_POS", ({"color": WIN_COLOR, **WIN_EXTRA} if WIN_FIXTURE != "spot" else {})
        pan, tilt = WIN_POS[name]
    else:
        fx, table, extra = "spot", "SPOT_POS", {}
        pan, tilt = SPOT_POS.get(name, SPOT_HOME)
    if fx == "spot":
        extra = {"color_wheel": 0, "gobo": 0, "auto_mode": 0, "control": 0}
    print(f"Наводка {fx}. a/d = pan ∓2°, w/s = tilt ±2°, A/D/W/S = шаг 10°, Enter = готово")
    while True:
        engine.apply({fx: dict(extra, dimmer=0.6, pan=pan, tilt=tilt)}, fade=0.0)
        k = input(f"  {name}: pan={pan} tilt={tilt} > ").strip()
        if not k:
            break
        for ch in k:
            step = 10 if ch.isupper() else 2
            ch = ch.lower()
            if ch == "a":
                pan -= step
            elif ch == "d":
                pan += step
            elif ch == "w":
                tilt += step
            elif ch == "s":
                tilt -= step
    print(f'Вставьте в {table}:  "{name}": ({pan}, {tilt}),')


def main(engine):
    import time
    cl = CueList(engine, CUES)

    def show_list():
        for i, c in enumerate(CUES, 1):
            print(f"  #{i:<3} {c.name}" + (f"  [авто {c.follow}s]" if c.follow is not None else ""))

    print(__doc__.split("ДОПУЩЕНИЯ")[0])
    show_list()
    while True:
        cur = cl.index
        if 0 <= cur < len(CUES) - 1 and CUES[cur].follow is not None:
            time.sleep(CUES[cur].follow)
            cl.go()
            continue
        nxt = CUES[cur + 1].name if cur + 1 < len(CUES) else "— конец —"
        cmd = input(f"след.: {nxt}\nGO> ").strip()
        low = cmd.lower()
        if low == "q":
            break
        if low == "b":
            cl.go(max(0, cl.index - 1))
        elif low == "list":
            show_list()
        elif low.startswith("aim"):
            _aim(engine, low[3:].strip() or "PARK")
            if cl.index >= 0:
                cl.go(cl.index)
        elif low.startswith("#") and low[1:].isdigit():
            cl.go(int(low[1:]) - 1)
        elif low:
            want = low.upper() if low.startswith("q") else "Q" + low
            idx = next((i for i, c in enumerate(CUES) if c.label.upper() == want), None)
            if idx is None:
                print(f"Нет кью {want}")
            else:
                cl.go(idx)
        else:
            cl.go()
