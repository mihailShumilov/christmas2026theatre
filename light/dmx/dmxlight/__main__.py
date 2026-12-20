"""Командная строка:
  python -m dmxlight ports                 — найти адаптер
  python -m dmxlight patch                 — таблица адресов
  python -m dmxlight test [имя|группа]     — по очереди зажечь приборы (проверка адресов)
  python -m dmxlight run shows/service_example.py   — запустить сценарий (список кью)
  python -m dmxlight channel 41 255        — выставить один канал (отладка)
  python -m dmxlight rgb bars 200 255 160  — сырые R G B без баланса (подбор белого)
  python -m dmxlight aim [spot]            — навести голову на центр сцены (WASD) и сохранить в patch.yaml
  python -m dmxlight sides [--step 3]      — проверка сторон: левая красная, правая синяя (по кругу)
  python -m dmxlight probe k200            — ручной перебор каналов прибора (узнать, какой канал что делает)
  python -m dmxlight blackout
Общие опции: --port /dev/cu.usbmodemXXXX, --dry-run (без адаптера), --patch other.yaml,
  --sim (симулятор в браузере вместо адаптера; --audio mp3, --video-dir папка клипов, --sim-port 8765)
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
    pat = re.compile(r"^(\s*-\s*\{name:\s*" + re.escape(name) + r"\s*,[^}]*)\}(.*)$")
    for i, line in enumerate(lines):
        m = pat.match(line)
        if m:
            body = re.sub(r",\s*home:\s*\[[^\]]*\]", "", m.group(1))   # старый home — убрать, где бы ни стоял
            lines[i] = f"{body}, home: [{pan:g}, {tilt:g}]}}{m.group(2)}"
            open(patch_path, "w", encoding="utf-8").write("\n".join(lines))
            return
    raise SystemExit(f"Не нашёл строку прибора {name} в {patch_path}")


PROBE_HELP = """Команды:
  5        выбрать канал 5 прибора          =120   выставить выбранному каналу 120
  5=120    сразу канал 5 = 120               + / -  выбранный канал ±10 (++ / -- = ±1)
  s        медленно прогнать выбранный канал 0→255 (Ctrl+C — остановить на текущем)
  d        вернуть всё к значениям профиля (диммер 30 %)      0   все каналы в 0 (темно)
  l        таблица каналов                   ?  эта подсказка        q  выход (с затемнением)"""


def _probe(engine, fx):
    """Сырой перебор каналов одного прибора: для неизвестных раскладок (K200 без инструкции)."""
    base = fx.address - 1
    vals = []
    for ch in fx.channels:
        v = int(ch.get("default", 0))
        if ch["type"] == "dimmer":
            v = 77  # безопасные 30 %
        if ch["type"] in ("pan", "tilt"):
            v = 128  # центр, а не крайнее положение
        if ch["type"] == "shutter" and "open" in (ch.get("ranges") or {}):
            v = sum(ch["ranges"]["open"]) // 2
        vals.append(v)
    defaults = list(vals)

    def push():
        with engine._lock:
            for i, v in enumerate(vals):
                engine._to[base + i] = v
                engine._from[base + i] = v

    def table():
        for i, ch in enumerate(fx.channels):
            mark = " (догадка)" if ch.get("guess") else ""
            sel = "→" if i == cur else " "
            print(f" {sel}{i + 1:2}  DMX {fx.address + i:3}  {vals[i]:3}  {ch['type']}{mark}")

    engine.apply({}, replace=True)
    cur = 0
    push()
    print(f"Перебор каналов {fx.name}: адрес {fx.address}, {fx.footprint} каналов ({fx.profile['name']}).")
    print("Сначала проверьте, что луч горит на 30 %. Если нет — пробуйте другой канал как диммер/затвор.")
    print(PROBE_HELP)
    table()
    while True:
        k = input(f"[кан {cur + 1} = {vals[cur]}] > ").strip()
        if k in ("q", "й"):
            break
        try:
            if k in ("?", "h"):
                print(PROBE_HELP)
            elif k in ("l", "д"):
                table()
            elif k == "0":
                vals = [0] * fx.footprint
            elif k in ("d", "в"):
                vals = list(defaults)
            elif k in ("+", "-", "++", "--"):
                step = {"+": 10, "-": -10, "++": 1, "--": -1}[k]
                vals[cur] = max(0, min(255, vals[cur] + step))
            elif k.startswith("="):
                vals[cur] = max(0, min(255, int(k[1:])))
            elif "=" in k:
                n, v = (int(x) for x in k.split("=", 1))
                if not 1 <= n <= fx.footprint:
                    raise ValueError
                cur = n - 1
                vals[cur] = max(0, min(255, v))
            elif k.isdigit() and 1 <= int(k) <= fx.footprint:
                cur = int(k) - 1
                print(f"  канал {cur + 1}: {fx.channels[cur]['type']} — {fx.channels[cur].get('notes', '')}")
            elif k in ("s", "ы"):
                try:
                    for v in range(0, 256, 3):
                        vals[cur] = v
                        push()
                        print(f"\r  канал {cur + 1} = {v:3}", end="", flush=True)
                        time.sleep(0.2)
                except KeyboardInterrupt:
                    pass
                print()
            else:
                print("  не понял команду, ? — подсказка")
        except (ValueError, IndexError):
            print(f"  канал 1..{fx.footprint}, значение 0..255")
        push()


def main(argv=None):
    ap = argparse.ArgumentParser(prog="dmxlight", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["ports", "patch", "test", "run", "channel", "rgb", "sides", "aim", "probe", "blackout"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--port")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--patch")
    ap.add_argument("--step", type=float, default=2.0, help="секунд на прибор в test")
    ap.add_argument("--sim", action="store_true", help="симулятор: вместо адаптера сцена в браузере")
    ap.add_argument("--sim-port", type=int, default=8765)
    ap.add_argument("--audio", help="mp3 фонограммы для симулятора (можно выбрать и на странице)")
    ap.add_argument("--video-dir", help="папка с клипами для экрана симулятора (по умолчанию video/clips репо)")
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

    if a.sim:
        if a.cmd == "aim":
            raise SystemExit("aim в симуляторе не нужен: он сохраняет home в патч. Наводка — только на месте.")
        from .sim import open_sim
        driver = open_sim(rig, a.patch, a.sim_port, a.audio, a.video_dir)
    else:
        driver = open_driver(a.port, a.dry_run)
    engine = Engine(rig, driver).start()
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
                    sp = -1 if "pan" in fx.aim_invert else 1
                    stt = -1 if "tilt" in fx.aim_invert else 1
                    pan += sp * {"a": -step, "d": step}.get(ch, 0)
                    tilt += stt * {"w": step, "s": -step}.get(ch, 0)
        elif a.cmd == "probe":
            _probe(engine, rig.fixtures[a.args[0] if a.args else "k200"])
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
