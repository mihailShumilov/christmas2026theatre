"""Свет для проповеди: четыре фазы, переключаются вручную (пример с зеркальцем и лучом).

Обычно — командой sermon в шоу постановки (christmas_tc.py): свет плавно перетекает из текущего и обратно,
шоу при этом не выключается, а LumenStage свет не трогает, пока проповедь не закончена. Можно и отдельно, без шоу:

    python3 shows/sermon.py             с адаптером (одновременно с шоу постановки нельзя: адаптер один)
    python3 shows/sermon.py --sim       в браузере, без приборов
    python3 shows/sermon.py --dry-run   без адаптера

Файлы постановки не меняет. Уровни, приборы и время переходов — shows/sermon/settings.yaml, точка луча — shows/sermon/point.yaml.

Клавиши (сразу, без Enter; работают и в русской раскладке):
  1  речь: обычный свет
  2  приглушить: только два COB впереди, 25 %
  3  луч
  4  возврат общего света ВРУЧНУЮ: сам не начинается, ведёте ↑/↓; луч гаснет по мере возврата
  Enter  следующая фаза       b  предыдущая
  ↑ / ↓ (или + / -)  ярче / темнее на 5 %, можно держать. В фазе 1 — общий свет, 2 — подсветка спикера,
         3 — луч, 4 — возврат общего света
  пробел  только в фазе 4: вернуть свет самому за 15 с; ещё раз — остановить на текущем уровне
  l  луч выключить / включить отдельно (фазы 3 и 4)
  n n  наводка луча (дважды, чтобы не нажать случайно)
  q q  закончить (дважды): в шоу — плавно назад к его свету, отдельно — свет гаснет
"""
from __future__ import annotations

import codecs
import math
import os
import re
import subprocess
import sys
import threading
import time

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DIR = os.path.join(HERE, "sermon")
POINT = os.path.join(DIR, "point.yaml")

HELP = "Клавиши" + __doc__.split("Клавиши", 1)[1]
PHASES = {1: "РЕЧЬ", 2: "ПРИГЛУШЕНО", 3: "ЛУЧ", 4: "ВОЗВРАТ"}
# русская/украинская раскладка → латинские клавиши
LAYOUT = dict(zip("йцфывячшщапхътдиії", "qwasdzxiofg[]nlbs]"))
KEYS = re.compile(r"\x1b[\[O]([ABCD])|\x1b\[[0-9;]*[~A-Za-z]|(.)", re.S)
ARROWS = {"A": "up", "B": "down", "C": "right", "D": "left"}
TAU = 0.25          # с, сглаживание: ни один уровень не меняется ступенькой
MANUAL_RATE = 0.4   # предел скорости ручной регулировки, доля в секунду


def clamp(x, lo=0.0, hi=1.0):
    return max(lo, min(hi, x))


def split_keys(text):
    """Введённые символы → клавиши: 'up', 'down', '1', 'enter', …"""
    out = []
    for m in KEYS.finditer(text):
        if m.group(1):
            out.append(ARROWS[m.group(1)])
        elif m.group(2):
            c = m.group(2)
            if c in "\r\n":
                out.append("enter")
            elif c == "\x1b":
                out.append("esc")
            elif c == "\x03":
                out.append("q")                       # Ctrl+C — как q, с подтверждением
            else:
                low = LAYOUT.get(c.lower(), c.lower())
                out.append(low.upper() if c.isupper() else low)
    return out


class Glide:
    """Уровень, который едет к цели с заданной скоростью и сглаживается на концах."""

    def __init__(self, v=0.0):
        self.lin = self.out = self.target = v
        self.rate = 1.0

    def to(self, target, seconds=None, rate=None):
        """seconds — дойти за столько секунд; rate — скорость, доля в секунду."""
        self.target = target
        self.rate = rate if rate is not None else abs(target - self.lin) / max(0.01, seconds or 0)

    def stop(self):
        self.target = self.lin

    def tick(self, dt):
        d = self.rate * dt
        self.lin += clamp(self.target - self.lin, -d, d)
        self.out += (self.lin - self.out) * (1 - math.exp(-dt / TAU))
        if abs(self.lin - self.out) < 0.0005:
            self.out = self.lin
        return self.out


class Sermon:
    title = "ПРОПОВЕДЬ"

    def __init__(self, engine, in_show=False):
        """in_show — картинку берёт и показывает шоу постановки (render), переход в неё делает оно же."""
        self.in_show = in_show
        with open(os.path.join(DIR, "settings.yaml"), encoding="utf-8") as f:
            self.cfg = yaml.safe_load(f)
        self.engine, rig = engine, engine.rig
        self.beam_fx = self.cfg["beam"]["fixture"]
        used = [f for p in self.cfg["speech"] for f in p["fixtures"]] + self.cfg["key"]["fixtures"] + [self.beam_fx]
        gone = sorted(set(used) - set(rig.fixtures))
        if gone:
            raise ValueError(f"в патче нет приборов: {', '.join(gone)} (нужен patch_truss.yaml)")
        self.fade, self.step = self.cfg["fade"], float(self.cfg["step"])
        self.lock = threading.RLock()
        self.phase = 0
        self.general = Glide()        # общий свет: 0 — только подсветка спикера, 1 — полный свет речи
        self.master = Glide()         # появление при запуске и уход при выходе
        self.gain = Glide(1.0)        # яркость света речи (↑/↓ в фазе 1), множитель
        self.key = Glide(float(self.cfg["key"]["level"]))
        self.beam = Glide()           # включённость луча
        self.beam_level = Glide(float(self.cfg["beam"]["level"]))
        self.beam_on = True           # l: луч выключен отдельно
        self.aiming = False
        self.point = self.load_point()
        self.head = list(self.point)  # где голова стоит сейчас
        self.confirm = ("", 0.0)
        self.note = ""
        self.last = time.monotonic()
        if in_show:
            self.master.lin = self.master.out = self.master.target = 1.0
        else:
            engine.add_effect("sermon", self.render)

    # --- точка луча ------------------------------------------------------------
    def load_point(self):
        b, home = self.cfg["beam"], self.engine.rig.fixtures[self.beam_fx].home or (0.0, 0.0)
        if os.path.exists(POINT):
            with open(POINT, encoding="utf-8") as f:
                p = (yaml.safe_load(f) or {}).get("point")
            if p and len(p) == 5:
                return list(p)
        return [home[0], home[1], b["zoom"], b["iris"], b["focus"]]

    def save_point(self):
        self.point = list(self.head)
        with open(POINT, "w", encoding="utf-8") as f:
            f.write("# Точка луча для проповеди (наводка n в shows/sermon.py): [pan, tilt, zoom, iris, focus]\n")
            yaml.safe_dump({"point": self.point}, f, default_flow_style=None)

    # --- картинка --------------------------------------------------------------
    def render(self, t, rig):
        with self.lock:
            now = time.monotonic()
            dt, self.last = min(0.2, now - self.last), now
            gen, master, gain = self.general.tick(dt), self.master.tick(dt), self.gain.tick(dt)
            key, lvl = self.key.tick(dt), self.beam_level.tick(dt)
            # в фазе 4 луч уходит по мере возврата общего света
            if self.phase == 4 and not self.aiming:
                self.beam.to((1 - self.general.lin) if self.beam_on else 0.0, rate=1 / self.fade["beam"])
            beam = self.beam.tick(dt)
            if not self.aiming and self.head != self.point and beam < 0.004:
                self.head = list(self.point)          # голова переезжает только в темноте
            out = {}
            for part in self.cfg["speech"]:
                for f in part["fixtures"]:
                    full = float(part["level"]) * gain
                    low = key if f in self.cfg["key"]["fixtures"] else 0.0
                    out[f] = {"dimmer": clamp(low + (full - low) * gen) * master, "raw": dict(part["rgbwa"])}
            pan, tilt, zoom, iris, focus = self.head
            out[self.beam_fx] = {"dimmer": clamp(beam * lvl) * master, "pan": pan, "tilt": tilt, "zoom": zoom,
                                 "iris": iris, "focus": focus, "color_wheel": 0, "gobo": 0, "gobo_fixed": 0, "prism": 0}
            return out

    # --- фазы ------------------------------------------------------------------
    def go(self, n):
        with self.lock:
            prev, self.phase = self.phase, n
            self.beam_on = True
            self.note = ""
            if not prev:
                self.general.lin = self.general.out = 1.0 if n == 1 else 0.0
                if not self.in_show:
                    self.master.to(1.0, seconds=self.fade["speech"])
            if n == 1:
                self.general.to(1.0, seconds=self.fade["speech"])
                self.beam.to(0.0, seconds=self.fade["beam"])
            elif n == 2:
                self.general.to(0.0, seconds=self.fade["dim"])
                self.beam.to(0.0, seconds=self.fade["beam"])
            elif n == 3:
                self.general.to(0.0, seconds=self.fade["dim"])
                self.beam.to(1.0, seconds=self.fade["beam"])
            else:
                self.general.stop()                   # с того уровня, что есть; дальше — рукой
                self.note = "ведите ↑/↓, пробел — само"

    def nudge(self, sign):
        g, lo, hi = {1: (self.gain, 0.2, 1 / 0.85), 2: (self.key, 0.0, 1.0),
                     3: (self.beam_level, 0.05, 1.0), 4: (self.general, 0.0, 1.0)}[self.phase]
        g.to(clamp(round(g.target + sign * self.step, 3), lo, hi), rate=MANUAL_RATE)
        self.note = ""

    def auto(self):
        if self.general.lin < self.general.target and self.note == "возвращается сам":
            self.general.stop()
            self.note = "остановлено"
        elif self.general.lin < 1:
            self.general.to(1.0, rate=1 / self.fade["auto"])
            self.note = "возвращается сам"

    def twice(self, k, text):
        """True на втором нажатии подряд за 3 с."""
        now = time.monotonic()
        ok = self.confirm[0] == k and now - self.confirm[1] < 3
        self.confirm = ("", 0.0) if ok else (k, now)
        self.note = "" if ok else text
        return ok

    def press(self, k):
        """Одна клавиша. False — выход."""
        with self.lock:
            if self.aiming:
                self.aim_key(k)
                return True
            low = k.lower()
            if low not in ("q", "n"):
                self.confirm = ("", 0.0)
            if k in ("1", "2", "3", "4"):
                self.go(int(k))
            elif k == "enter":
                if self.phase < 4:
                    self.go(self.phase + 1)
            elif low == "b":
                if self.phase > 1:
                    self.go(self.phase - 1)
            elif k in ("up", "+", "="):
                self.nudge(+1)
            elif k in ("down", "-", "_"):
                self.nudge(-1)
            elif k == " " and self.phase == 4:
                self.auto()
            elif low == "l" and self.phase in (3, 4):
                self.beam_on = not self.beam_on
                if self.phase == 3:
                    self.beam.to(1.0 if self.beam_on else 0.0, seconds=self.fade["beam"])
            elif low == "n":
                if getattr(self.engine.driver, "simulated", False):
                    self.note = "в симуляторе наводки нет — только на месте"
                elif self.twice("n", "наводка луча? ещё раз n"):
                    self.aim_start()
            elif low == "q":
                return not self.twice("q", "вернуться к свету шоу? ещё раз q" if self.in_show
                                      else "выйти и погасить свет? ещё раз q")
            return True

    # --- наводка ---------------------------------------------------------------
    def aim_start(self):
        self.aiming = True
        self.beam.to(1.0, seconds=0.5)
        print("\r\n\033[KНАВОДКА ЛУЧА: a/d влево-вправо, w/s вверх-вниз (2°, заглавные 10°); точно 0,5°: [ ] и - =\r\n"
              "z/x зум уже/шире, i/o ирис уже/шире, f/g фокус (15, заглавные 60). Enter — сохранить, Esc — отмена\r")

    def aim_key(self, k):
        if k in ("enter", "esc") or k.lower() == "q":
            if k == "enter":
                self.save_point()
            self.aiming = False
            self.note = "точка сохранена" if k == "enter" else "наводка отменена"
            self.beam.to(1.0 if self.phase == 3 and self.beam_on else 0.0, seconds=self.fade["beam"])
            return
        inv = self.engine.rig.fixtures[self.beam_fx].aim_invert
        sp, st = (-1 if "pan" in inv else 1), (-1 if "tilt" in inv else 1)
        big, c, h = k.isupper(), k.lower(), self.head
        c = {"left": "a", "right": "d", "up": "w", "down": "s"}.get(c, c)
        deg, opt = (10, 60) if big else (2, 15)
        h[0] = clamp(h[0] + sp * {"a": -deg, "d": deg, "[": -0.5, "]": 0.5}.get(c, 0), -270, 270)
        h[1] = clamp(h[1] + st * {"w": deg, "s": -deg, "=": 0.5, "-": -0.5}.get(c, 0), -135, 135)
        for i, minus, plus in ((2, "z", "x"), (3, "o", "i"), (4, "f", "g")):
            h[i] = clamp(h[i] + {minus: -opt, plus: opt}.get(c, 0), 0, 255)

    # --- строка состояния --------------------------------------------------------
    def status(self):
        with self.lock:
            if self.aiming:
                p = self.head
                return f"наводка: pan={p[0]:g} tilt={p[1]:g} зум={p[2]:g} ирис={p[3]:g} фокус={p[4]:g}"
            low = self.general.out < 0.999
            s = f"[{self.phase} {PHASES[self.phase]}] общий свет {self.general.out * self.gain.out * 100:.0f} %"
            s += f" | спикер {self.key.out * 100:.0f} %" if low else ""
            s += f" | луч {self.beam.out * self.beam_level.out * 100:.0f} %"
            return s + (f" | {self.note}" if self.note else "")


def adapter_busy():
    """Работает ли сейчас на адаптере другая программа света (две сразу = мигание)."""
    try:
        ps = subprocess.run(["ps", "-axo", "pid=,command="], capture_output=True, text=True, timeout=5).stdout
    except (OSError, subprocess.SubprocessError):
        return False
    for line in ps.splitlines():
        pid, _, c = line.strip().partition(" ")
        light = "python" in c.lower() and (re.search(r"-m dmxlight (?!ports|patch)", c) or re.search(r"(sermon|live)\.py", c))
        if light and int(pid) != os.getpid() and "--sim" not in c and "--dry-run" not in c and "--check" not in c:
            return True
    return False


def read_keys():
    """Клавиши без Enter; если терминала нет (ввод из файла) — построчно."""
    if not sys.stdin.isatty():
        for line in sys.stdin:
            yield from split_keys(line.rstrip("\n") or "\n")
        return
    import select
    import termios
    import tty
    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    dec = codecs.getincrementaldecoder("utf-8")("ignore")
    try:
        tty.setcbreak(fd)
        raw = termios.tcgetattr(fd)
        raw[3] &= ~termios.ISIG                       # Ctrl+C — обычная клавиша, шоу не обрывает
        termios.tcsetattr(fd, termios.TCSADRAIN, raw)
        while True:
            if select.select([fd], [], [], 0.2)[0]:
                data = os.read(fd, 64)
                if not data:
                    return
                yield from split_keys(dec.decode(data))
            else:
                yield None                            # обновить строку состояния
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)


def main(engine):
    try:
        s = Sermon(engine)
    except ValueError as e:
        raise SystemExit(f"Проповедь: {e}. Запускайте так: python3 shows/sermon.py")
    print(HELP)
    s.go(1)
    for k in read_keys():
        if k is not None and not s.press(k):
            break
        print("\r\033[K" + s.status(), end="", flush=True)
    print("\nСвет гаснет.")
    with s.lock:
        s.master.to(0.0, seconds=2.0)
    time.sleep(3.0)


if __name__ == "__main__":
    sys.path.insert(0, ROOT)
    from dmxlight.__main__ import main as cli
    args = sys.argv[1:]
    if "-h" in args or "--help" in args:
        raise SystemExit(__doc__)
    if "--sim" not in args and "--dry-run" not in args and adapter_busy():
        raise SystemExit("Адаптер занят: уже работает другая программа света (например, шоу постановки).\nВыйдите из неё (q) и запустите проповедь снова.")
    if "--patch" not in args:
        args += ["--patch", os.path.join(ROOT, "patch_truss.yaml")]
    cli(["run", os.path.abspath(__file__)] + args)
