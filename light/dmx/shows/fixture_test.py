"""ТЕСТ ВСЕХ ПРИБОРОВ ПО ОЧЕРЕДИ (по адресам, слева направо на ферме).
    python -m dmxlight run shows/fixture_test.py --patch patch_truss.yaml     (ферма)
    python -m dmxlight run shows/fixture_test.py                              (общий patch.yaml)
    ... --dry-run                                                             (без адаптера)

Для каждого прибора горит ТОЛЬКО он:
  COB / PAR / бары — 1) белый, 2) красный, 3) зелёный, 4) синий, затем мигание 3 раза (найти глазами);
  головы (Mini Spot, K200) — 1) белый луч, 2) движение pan/tilt, 3) колесо цветов, 4) гобо;
  дым-машина — пропускается (выпуск только по вопросу).
Клавиши (и Enter): Enter — дальше, r — повторить прибор, b — назад, a — автомат (все подряд), q — выход.
Яркость теста — 80 %. Под головами никого: они двигаются.
"""
import time

LEVEL = 0.8


def _wait(prompt):
    try:
        return input(prompt).strip().lower()
    except EOFError:
        return "q"


def _color_test(engine, fx, pause):
    for name in ("white", "red", "green", "blue"):
        print(f"     {name}")
        engine.apply({fx.name: {"dimmer": LEVEL, "color": name}}, fade=0.2, replace=True)
        time.sleep(pause)
    print("     мигает 3 раза")
    for _ in range(3):
        engine.apply({fx.name: {"dimmer": 0.0, "color": "white"}}, fade=0, replace=True)
        time.sleep(0.35)
        engine.apply({fx.name: {"dimmer": LEVEL, "color": "white"}}, fade=0, replace=True)
        time.sleep(0.35)


def _head_test(engine, fx, pause):
    hp, ht = fx.home or (0.0, 0.0)
    base = {"dimmer": LEVEL, "color": "white", "pan": hp, "tilt": ht, "color_wheel": 0, "gobo": 0,
            "auto_mode": 0, "control": 0}
    if "prism" in fx.types:
        base.update(prism=0, iris=0, gobo_fixed=0, gobo_rotation=0)

    def go(title, kw, fade=0.2, hold=pause):
        print(f"     {title}")
        engine.apply({fx.name: dict(base, **kw)}, fade=fade, replace=True)
        time.sleep(fade + hold)

    go("1) белый луч (home)", {})
    print("     2) движение: pan ±30°, tilt ±20°")
    for kw in ({"pan": hp - 30}, {"pan": hp + 30}, {"tilt": ht + 20}, {"tilt": ht - 20}, {}):
        engine.apply({fx.name: dict(base, **kw)}, fade=0.8, replace=True)
        time.sleep(1.0)
    go("3) колесо цветов = 60", {"color_wheel": 60})
    go("4) гобо = 60", {"gobo": 60})
    go("   открытый белый", {}, hold=0.3)


def main(engine):
    fixtures = sorted(engine.rig.fixtures.values(), key=lambda f: f.address)
    print(__doc__)
    print("Порядок:", "  ".join(f"{f.name}@{f.address}" for f in fixtures))
    i, auto = 0, False
    while 0 <= i < len(fixtures):
        fx = fixtures[i]
        kind = ("голова" if "pan" in fx.types else "дым" if "fog" in fx.types else "цвет")
        print(f"\n[{i + 1}/{len(fixtures)}] {fx.name}: адрес {fx.address}, {fx.profile['short']}/{fx.mode} ({kind})")
        if kind == "дым":
            if not auto and _wait("     дать дым 3 с? (y/Enter=нет) ") == "y":
                print("     дым 3 с…")
                engine.apply({fx.name: {"raw": {"fog": 255}}}, fade=0, replace=True)
                time.sleep(3)
                engine.apply({fx.name: {"raw": {"fog": 0}}}, fade=0, replace=True)
                print("     стоп")
        elif kind == "голова":
            _head_test(engine, fx, 1.0)
        else:
            _color_test(engine, fx, 1.0)
        if auto:
            i += 1
            continue
        k = _wait("     Enter — дальше, r — ещё раз, b — назад, a — автомат, q — выход > ")
        if k == "q":
            break
        if k == "r":
            continue
        if k == "b":
            i = max(0, i - 1)
            continue
        if k == "a":
            auto = True
        i += 1
    engine.blackout(0.5)
    time.sleep(0.6)
    print("Тест закончен.")
