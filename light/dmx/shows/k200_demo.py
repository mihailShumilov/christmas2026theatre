"""ДЕМО Free Color K200: движение, цвета, гобо, призма, зум, ирис, фокус. Идёт само, ~2,5 минуты, яркость до 50 %.
    python -m dmxlight run shows/k200_demo.py --patch patch_k200.yaml     (на линии только K200, адрес A001)
    python -m dmxlight run shows/k200_demo.py                              (K200 в общем patch.yaml)
    ... --dry-run                                                          (без адаптера)
Ctrl+C — остановить (луч гаснет).
Каналы берутся по именам из fixtures/k200.yaml (порядок — по таблице SoundMaster/Muzikant).
Значения цветов и гобо ниже — примерные позиции колёс; после теста заменить на найденные.
"""
import math
import time

MAX = 0.5            # потолок яркости демо
PT_SPEED = 40        # скорость моторов (0 = быстро)

# Примерные позиции колёс (уточнить тестом)
COLORS = [0, 35, 60, 90, 120, 150, 180]       # белый, красный, оранжевый, жёлтый, зелёный (проверено), 150/180 — догадка
GOBOS = [30, 60, 90, 120, 150, 175, 195]      # 7 вращающихся гобо (позиции до 195, звезда = 180 — проверено)
GOBOS_FIXED = [30, 60, 90, 120, 150, 175, 195]  # 7 фиксированных гобо (примерно)
PRISM_IN, PRISM_ROT = 90, 210                  # призма стоит / медленно по часовой (проверено)
STAR = 180                                     # звезда на колесе гобо (проверено)


def main(engine):
    fx = next((f for f in engine.rig.fixtures.values() if f.profile["short"] == "k200"), None)
    if fx is None:
        raise SystemExit("В патче нет прибора с профилем k200. Запустите с --patch patch_k200.yaml")
    name = fx.name
    HP, HT = fx.home or (0.0, 0.0)
    base = {"dimmer": MAX, "pan": HP, "tilt": HT, "pt_speed": PT_SPEED, "color_wheel": 0, "gobo": 0,
            "gobo_rotation": 0, "gobo_fixed": 0, "prism": 0, "iris": 0, "zoom": 128, "focus": 128,
            "control": 0}
    cur = dict(base)

    def step(title, fade=1.0, hold=1.5, **kw):
        cur.update(kw)
        print(f"  • {title}")
        engine.apply({name: dict(cur)}, fade=fade, replace=True)
        time.sleep(fade + hold)

    def dark_move(title, **kw):
        """Правило шоу: голова не едет с открытым лучом. Гасим, едем, зажигаем."""
        level = cur["dimmer"]
        step(title + " (в темноте)", fade=0.5, hold=0, dimmer=0)
        step("…переезд", fade=1.5, hold=0.3, **kw)
        step("…луч", fade=0.5, hold=1.0, dimmer=level)

    def section(t):
        print(f"\n=== {t} ===")

    print("ДЕМО K200. Ctrl+C — стоп. Голова двигается: под ней никого, в глаза не светить.")

    section("1. Луч зажигается")
    step("белый, разгорается за 3 с", fade=3, hold=1)

    section("2. Движение")
    for dp, dt in ((-60, 0), (60, 0), (0, 25), (0, -25), (0, 0)):
        step(f"pan {dp:+d}°, tilt {dt:+d}°", fade=2.5, hold=0.5, pan=HP + dp, tilt=HT + dt)
    print("  • круг (8 с)")
    t0 = time.monotonic()
    while (t := time.monotonic() - t0) < 8:
        a = 2 * math.pi * t / 8
        engine.apply({name: dict(cur, pan=HP + 40 * math.cos(a), tilt=HT + 20 * math.sin(a))}, fade=0.05)
        time.sleep(0.05)
    step("в центр", fade=1.5, hold=0.5, pan=HP, tilt=HT)
    dark_move("переезд с правилом «в темноте»", pan=HP + 50)
    dark_move("и обратно", pan=HP)

    section("3. Цвета")
    for v in COLORS:
        step(f"колесо цветов = {v}", fade=0, hold=1.2, color_wheel=v)
    step("колесо крутится само", fade=0, hold=4, color_wheel=200)
    step("белый", fade=0, hold=0.5, color_wheel=0)

    section("4. Гобо")
    for v in GOBOS:
        step(f"вращающееся гобо = {v}", fade=0, hold=1.2, gobo=v)
    step("гобо вращается", fade=0, hold=4, gobo=GOBOS[1], gobo_rotation=90)
    step("в другую сторону", fade=0, hold=4, gobo_rotation=200)
    step("стоп", fade=0, hold=0.5, gobo_rotation=0, gobo=0)
    for v in GOBOS_FIXED:
        step(f"фиксированное гобо = {v}", fade=0, hold=1.2, gobo_fixed=v)
    step("звезда", fade=0, hold=3, gobo=STAR, gobo_fixed=0)
    step("два колеса вместе", fade=0, hold=3, gobo=GOBOS[2], gobo_fixed=GOBOS_FIXED[3], gobo_rotation=90)
    step("гобо открыто", fade=0, hold=0.5, gobo=0, gobo_fixed=0, gobo_rotation=0)

    section("5. Фокус")
    step("гобо для резкости", fade=0, hold=0.5, gobo=GOBOS[2])
    step("фокус 0", fade=0, hold=1, focus=0)
    step("фокус → 255 за 5 с", fade=5, hold=1, focus=255)
    step("фокус → 128", fade=3, hold=1, focus=128)

    section("6. Зум")
    step("узкий луч", fade=3, hold=1, zoom=0)
    step("широкий луч", fade=4, hold=1, zoom=255)
    step("середина", fade=2, hold=0.5, zoom=128)

    section("6б. Призма")
    step("призма в луч", fade=0, hold=2, prism=PRISM_IN)
    step("призма крутится", fade=0, hold=5, prism=PRISM_ROT)
    step("призма + цвет + движение", fade=4, hold=1, color_wheel=COLORS[2], pan=HP + 30)
    step("призма убрана", fade=1.5, hold=0.5, prism=0, gobo=0, color_wheel=0, pan=HP)

    section("7. Ирис: «окно» на человека")
    step("ирис в точку за 3 с", fade=3, hold=1, iris=220)
    step("раскрывается в полный круг", fade=3, hold=1, iris=0)
    step("пятно на голову и плечи: ирис + мягкий фокус", fade=2, hold=3, iris=150, focus=110)

    section("8. Строб (2 с)")
    step("медленный строб", fade=0, hold=2, strobe=0.2)
    step("стоп", fade=0, hold=0.5, strobe=None, iris=0, focus=128)

    section("9. Финал")
    step("тёплый (оранжевый) луч на 50 %", fade=2, hold=2, color_wheel=COLORS[2])
    step("медленно гаснет", fade=4, hold=0.5, dimmer=0)
    print("\nДемо закончено.")
