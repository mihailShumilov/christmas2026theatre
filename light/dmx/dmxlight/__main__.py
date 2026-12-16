"""Командная строка:
  python -m dmxlight ports                 — найти адаптер
  python -m dmxlight patch                 — таблица адресов
  python -m dmxlight test [имя|группа]     — по очереди зажечь приборы (проверка адресов)
  python -m dmxlight run shows/service_example.py   — запустить сценарий (список кью)
  python -m dmxlight channel 41 255        — выставить один канал (отладка)
  python -m dmxlight rgb bars 200 255 160  — сырые R G B без баланса (подбор белого)
  python -m dmxlight aim [spot]            — навести голову на центр сцены (WASD) и сохранить в patch.yaml
  python -m dmxlight sides [--step 3]      — проверка сторон: левая красная, правая синяя (по кругу)
  python -m dmxlight blackout
Общие опции: --port /dev/cu.usbmodemXXXX, --dry-run (без адаптера), --patch other.yaml
"""
from __future__ import annotations

import argparse
import importlib.util
import os
import sys
import time

from .driver import find_port, list_ports, open_driver
from .rig import Rig
from .show import CueList, Engine


def _load_show(path):
    spec = importlib.util.spec_from_file_location("show_module", path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(os.path.abspath(path)))
    spec.loader.exec_module(mod)
    return mod


def _save_home(patch_path, name, pan, tilt):
    """Записать home: [pan, tilt] в строку прибора в patch.yaml, сохранив комментарии."""
    import re
    lines = open(patch_path, encoding="utf-8").read().split("\n")
    pat = re.compile(r"^(\s*-\s*\{name:\s*" + re.escape(name) + r"\s*,.*?)(,\s*home:\s*\[[^\]]*\])?\}(.*)$")
    for i, line in enumerate(lines):
        m = pat.match(line)
        if m:
            lines[i] = f"{m.group(1)}, home: [{pan:g}, {tilt:g}]}}{m.group(3)}"
            open(patch_path, "w", encoding="utf-8").write("\n".join(lines))
            return
    raise SystemExit(f"Не нашёл строку прибора {name} в {patch_path}")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="dmxlight", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["ports", "patch", "test", "run", "channel", "rgb", "sides", "aim", "blackout"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--port")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--patch")
    ap.add_argument("--step", type=float, default=2.0, help="секунд на прибор в test")
    a = ap.parse_args(argv)

    if a.cmd == "ports":
        ports = list_ports()
        if not ports:
            print("Последовательных портов не найдено (или не установлен pyserial).")
        for p in ports:
            print(f"{p.device:30} {p.description or ''} {p.manufacturer or ''}")
        print("Похоже на DMX-адаптер:", find_port())
        return

    rig = Rig(a.patch)
    if a.cmd == "patch":
        print(rig.table())
        return

    engine = Engine(rig, open_driver(a.port, a.dry_run)).start()
    try:
        if a.cmd == "blackout":
            engine.blackout(0)
            time.sleep(0.3)
        elif a.cmd == "channel":
            ch, val = int(a.args[0]), int(a.args[1])
            engine.apply({}, replace=True)
            with engine._lock:
                engine._to[ch - 1] = val
                engine._from[ch - 1] = val
            print(f"Канал {ch} = {val}. Ctrl+C — выход.")
            while True:
                time.sleep(1)
        elif a.cmd == "rgb":
            target, r, g, b = a.args[0], *(int(x) for x in a.args[1:4])
            engine.apply({target: {"dimmer": 1.0, "raw": {"red": r, "green": g, "blue": b, "white": 0}}}, replace=True)
            print(f"{target}: R={r} G={g} B={b} (без баланса). Ctrl+C — выход.")
            while True:
                time.sleep(1)
        elif a.cmd == "aim":
            name = a.args[0] if a.args else "spot"
            fx = rig.fixtures[name]
            pan, tilt = fx.home or (0.0, 0.0)
            extra = {"color_wheel": 0, "gobo": 0, "auto_mode": 0, "control": 0}
            print(f"Наводка {name} на центр сцены. a/d = pan ∓2°, w/s = tilt ±2°, "
                  "A/D/W/S = шаг 10° (можно несколько букв: SSSS), Enter = сохранить, q = выйти без сохранения")
            while True:
                engine.apply({name: dict(extra, dimmer=0.8, color="white", pan=pan, tilt=tilt)}, fade=0.0)
                k = input(f"  pan={pan:g} tilt={tilt:g} > ").strip()
                if k == "q":
                    break
                if not k:
                    _save_home(a.patch or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "patch.yaml"),
                               name, pan, tilt)
                    print(f"Сохранено в patch.yaml: {name} home = [{pan:g}, {tilt:g}]")
                    break
                for ch in k:
                    step = 10 if ch.isupper() else 2
                    ch = ch.lower()
                    pan += {"a": -step, "d": step}.get(ch, 0)
                    tilt += {"w": step, "s": -step}.get(ch, 0)
        elif a.cmd == "sides":
            steps = [
                ("ЛЕВАЯ половина (из зала) — КРАСНЫЙ: cob1, cob2, par4-6, bar2",
                 {"side_left": {"dimmer": 1.0, "color": "red"}}),
                ("ПРАВАЯ половина (из зала) — СИНИЙ: cob3, cob4, par1-3, bar1",
                 {"side_right": {"dimmer": 1.0, "color": "blue"}}),
                ("ОБЕ: левая красная, правая синяя; центр (par3, par4) — ЗЕЛЁНЫЙ, спот — белый",
                 {"side_left": {"dimmer": 1.0, "color": "red"}, "side_right": {"dimmer": 1.0, "color": "blue"},
                  "pars_center": {"dimmer": 1.0, "color": "green"},
                  "spot": {"dimmer": 1.0}}),
            ]
            print("Проверка сторон. Ctrl+C — выход.")
            while True:
                for title, scene in steps:
                    print("→", title)
                    engine.apply(scene, fade=0.5, replace=True)
                    time.sleep(a.step)
        elif a.cmd == "test":
            targets = rig.resolve(a.args[0]) if a.args else sorted(rig.fixtures.values(), key=lambda f: f.address)
            for fx in targets:
                print(f"→ {fx.name}: адрес {fx.address}, {fx.profile['short']}/{fx.mode}")
                engine.apply({fx.name: {"dimmer": 1.0, "color": "white"}}, fade=0.3, replace=True)
                time.sleep(a.step)
            engine.blackout(0.5)
            time.sleep(0.6)
        elif a.cmd == "run":
            mod = _load_show(a.args[0])
            if hasattr(mod, "main"):
                mod.main(engine)
            else:
                CueList(engine, mod.CUES).run_interactive()
    except KeyboardInterrupt:
        print("\nОстановлено.")
    finally:
        engine.stop(blackout=True)


if __name__ == "__main__":
    main()
