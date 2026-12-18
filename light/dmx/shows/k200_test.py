"""ТЕСТ Free Color K200 по шагам: что делает каждый канал. Яркость не выше 40 %.
    python -m dmxlight run shows/k200_test.py --patch patch_k200.yaml            (на линии только K200, адрес A001)
    python -m dmxlight run shows/k200_test.py                                     (K200 в общем patch.yaml)
    ... --dry-run                                                                 (без адаптера, печать каналов)
В начале можно ввести номер шага, чтобы начать с него (6 = цвета).
Enter — следующий шаг, r — повторить шаг, q — выход (свет плавно гаснет).
В шагах цветов, гобо и призмы значения переключаются вручную: Enter — следующее (+5), «-» — назад,
число — сразу это значение, любой текст — заметка («звезда», «синий») в shows/k200_notes.txt.

Порядок каналов в fixtures/k200.yaml — по таблице SoundMaster/Muzikant; значения внутри каналов — догадка. На каждом шаге печатается, какой канал сейчас меняется
и что должно произойти. Запишите, где вышло не так (например «канал 8 крутит гобо, а не цвет»):
по этим заметкам профиль правится за минуту. Для ручного перебора: python -m dmxlight probe k200.

Перед запуском: голова двигается резко и весит 17 кг — под ней никого, кабели не натянуты, в глаза не светить.
"""
import os
import time

SAFE = 0.35          # яркость теста
PT_SPEED = 60        # скорость моторов (0 = быстро); заодно проверяем канал скорости


def main(engine):
    fx = next((f for f in engine.rig.fixtures.values() if f.profile["short"] == "k200"), None)
    if fx is None:
        raise SystemExit("В патче нет прибора с профилем k200. Запустите с --patch patch_k200.yaml")
    name = fx.name
    HP, HT = fx.home or (0.0, 0.0)

    def ch(t):
        for i, c in enumerate(fx.channels):
            if c["type"] == t:
                return f"канал {i + 1} (DMX {fx.address + i})"
        return "канала нет в профиле"

    base = {"dimmer": SAFE, "pan": HP, "tilt": HT, "pt_speed": PT_SPEED, "color_wheel": 0, "gobo": 0,
            "gobo_rotation": 0, "gobo_fixed": 0, "prism": 0, "iris": 0, "zoom": 128, "focus": 128,
            "control": 0}

    def look(**kw):
        return {name: dict(base, **kw)}

    def show(scene, fade=0.0, hold=0.0):
        engine.apply(scene, fade=fade, replace=True)
        time.sleep(fade + hold)

    def steps_values(t, values, hold=1.5, **kw):
        for v in values:
            print(f"      {t} = {v}")
            show(look(**{t: v}, **kw), hold=hold)

    notes_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "k200_notes.txt")

    def manual(t, values, **kw):
        """Значения по одному, переключение вручную. Текст = заметка к текущему значению (пишется в файл)."""
        print("      Enter — следующее значение, - — назад, число — поставить его, текст — заметка, q — конец шага")
        i = 0
        cur = values[0]
        while True:
            show(look(**{t: cur}, **kw))
            k = input(f"      {t} = {cur:3} > ").strip()
            if k in ("q", "й"):
                break
            if k == "":
                i += 1
                if i >= len(values):
                    break
                cur = values[i]
            elif k == "-":
                i = max(0, i - 1)
                cur = values[i]
            elif k.isdigit():
                cur = max(0, min(255, int(k)))
            else:
                with open(notes_path, "a", encoding="utf-8") as f:
                    f.write(f"{time.strftime('%d.%m %H:%M')}  {t} = {cur}: {k}\n")
                print(f"      записано в {os.path.basename(notes_path)}")
        show(look(), hold=0.3)

    def sweep(t, lo, hi, secs=4.0, **kw):
        print(f"      {t}: {lo} → {hi} за {secs:g} с, потом обратно")
        show(look(**{t: lo}, **kw), hold=0.5)
        show(look(**{t: hi}, **kw), fade=secs, hold=0.5)
        show(look(**{t: lo}, **kw), fade=secs, hold=0.3)

    steps = [
        ("Включение: белый луч 35 %, голова в центре", f"диммер {ch('dimmer')}, затвор {ch('shutter')}. "
         "Должен быть ровный белый луч. Нет луча — дальше идти нет смысла: запустите probe и найдите диммер/затвор.",
         lambda: show(look(), fade=1.0, hold=1.0)),
        ("Диммер плавно", f"{ch('dimmer')}: 0 → 40 % → 0 → 35 %. Яркость должна меняться плавно, без ступенек.",
         lambda: (show(look(dimmer=0), fade=1.0), show(look(dimmer=0.4), fade=3.0, hold=0.5),
                  show(look(dimmer=0), fade=3.0, hold=0.5), show(look(), fade=1.0))),
        ("Строб", f"{ch('shutter')}: медленный строб 3 с, потом открыто.",
         lambda: (show(look(strobe=0.15), hold=3.0), show(look(), hold=0.5))),
        ("Pan (поворот)", f"pan {ch('pan')} + {ch('pan_fine')}: влево 45°, вправо 45°, в центр. "
         f"Скорость {ch('pt_speed')} = {PT_SPEED}, движение небыстрое.",
         lambda: (show(look(pan=HP - 45), fade=2.5, hold=1.0), show(look(pan=HP + 45), fade=4.0, hold=1.0),
                  show(look(), fade=2.5, hold=0.5))),
        ("Tilt (наклон)", f"tilt {ch('tilt')} + {ch('tilt_fine')}: +30°, −30°, в центр.",
         lambda: (show(look(tilt=HT + 30), fade=2.5, hold=1.0), show(look(tilt=HT - 30), fade=4.0, hold=1.0),
                  show(look(), fade=2.5, hold=0.5))),
        ("Колесо цветов", f"{ch('color_wheel')}: вручную по 5 до 255. Запишите, на каком значении какой цвет "
         "(6 цветов + белый). Тёплый/жёлтый фильтр особенно нужен для людей в зале.",
         lambda: manual("color_wheel", list(range(0, 256, 5)))),
        ("Колесо вращающихся гобо", f"{ch('gobo')}: вручную по 5 до 255 (7 гобо + режимы). Запишите значение звёздочки, если есть.",
         lambda: manual("gobo", list(range(0, 256, 5)))),
        ("Вращение гобо", f"{ch('gobo_rotation')}: гобо 2 на колесе, вращение в одну и в другую сторону.",
         lambda: (steps_values("gobo_rotation", [0, 80, 200, 0], hold=3.0, gobo=30))),
        ("Колесо фиксированных гобо", f"{ch('gobo_fixed')}: вручную по 5 до 255 (7 гобо + режимы).",
         lambda: manual("gobo_fixed", list(range(0, 256, 5)))),
        ("Призма", f"{ch('prism')}: ввод призмы и вращение в одном канале. Вручную по 10 — запишите, "
         "где призма входит, где начинает крутиться и в какую сторону.",
         lambda: (manual("prism", list(range(0, 256, 10)), gobo=30),
                  show(look(), hold=0.5))),
        ("Зум", f"{ch('zoom')}: от 0 до 255 и обратно — луч должен становиться шире/уже.",
         lambda: (sweep("zoom", 0, 255), show(look(), hold=0.3))),
        ("Фокус", f"{ch('focus')}: от 0 до 255 и обратно (на гобо видно резкость).",
         lambda: (sweep("focus", 0, 255, gobo=30), show(look(), hold=0.3))),
        ("Ирис", f"{ch('iris')}: от 0 до 255 и обратно — луч должен сужаться в точку и раскрываться.",
         lambda: (sweep("iris", 0, 255), show(look(), hold=0.3))),
        ("Ирис + фокус: пятно на человека", "Узкий ирис, лёгкая расфокусировка — так будет светить на людей в зале.",
         lambda: show(look(iris=150, focus=110, color_wheel=0), fade=1.5, hold=2.0)),
    ]

    print(__doc__)
    print(f"Прибор {name}: адрес {fx.address}, {fx.footprint} каналов.")
    for n, (title, _, _) in enumerate(steps, 1):
        print(f"  {n:2}. {title}")
    k = input("Enter — начать с 1-го шага, номер — начать с него (6 = цвета), q — выход > ").strip().lower()
    if k in ("q", "й"):
        return
    i = int(k) - 1 if k.isdigit() and 1 <= int(k) <= len(steps) else 0
    if i:
        show(look(), fade=1.0, hold=0.5)
    while i < len(steps):
        title, info, run = steps[i]
        print(f"\n[{i + 1}/{len(steps)}] {title}\n    {info}")
        run()
        k = input("    Enter — дальше, r — повторить, q — выход > ").strip().lower()
        if k in ("q", "й"):
            break
        if k not in ("r", "к"):
            i += 1
    print("\nТест закончен. Пришлите заметки: номер шага, что ожидалось, что вышло.")
    engine.blackout(2.0)
    time.sleep(2.2)
