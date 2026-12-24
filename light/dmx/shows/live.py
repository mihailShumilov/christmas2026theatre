"""Автосвет под живую музыку: слушает уровень мейна Behringer X32 по сети и сам ведёт свет.

Обычно — командой live в шоу постановки (christmas_tc.py): свет плавно перетекает из текущего и обратно,
шоу не выключается, а LumenStage свет не трогает, пока live не закончен. Можно и отдельно:

    python3 shows/live.py --check        только проверить связь с пультом, без света (можно при работающем шоу)
    python3 shows/live.py                с адаптером (одновременно с шоу постановки нельзя: адаптер один)
    python3 shows/live.py --sim          в браузере, без приборов
    ... --x32 192.168.1.50               адрес пульта, если сам не нашёлся (в шоу: live 192.168.1.50)

Уровни, цвета и чувствительность — shows/live/settings.yaml. Файлы постановки не меняет, на пульт ничего не пишет (кроме r r).

Клавиши (сразу, без Enter; работают и в русской раскладке):
  a  автомат: настроение по музыке (так при запуске)
  0 / 1 / 2 / 3  держать самому: 0 пауза, 1 тихо, 2 играют все, 3 подъём
  c  следующая пара цветов
  ↑ / ↓  весь свет ярче / темнее на 5 %
  + / -  удары сильнее / слабее (- до нуля = без вспышек)
  l  лучи голов выключить / включить
  r r  точнее ловить кахон: включить на анализаторе пульта (RTA) мейн. Звук не меняет, но звукорежиссёр увидит
       на анализаторе мейн; при выходе вернётся как было
  q q  закончить (дважды): в шоу — плавно назад к его свету, отдельно — свет гаснет
Нет связи с пультом: свет не гаснет, а спокойно переливается без вспышек; связь восстановится сама, 0–3 и c работают.
"""
from __future__ import annotations

import math
import os
import sys
import threading
import time
from collections import deque
from types import SimpleNamespace

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for _p in (ROOT, HERE):
    if _p not in sys.path:
        sys.path.append(_p)

from dmxlight.x32 import X32  # noqa: E402
from sermon import Glide, adapter_busy, clamp, read_keys  # noqa: E402

DIR = os.path.join(HERE, "live")
MIXER = os.path.join(DIR, "mixer.yaml")          # последний найденный пульт (местный файл, не в git)
HELP = "Клавиши" + __doc__.split("Клавиши", 1)[1]
MOODS = ("ПАУЗА", "ТИХО", "ИГРАЮТ ВСЕ", "ПОДЪЁМ")
BASS = range(10, 30)                             # полосы RTA ≈ 40–150 Гц: низ кахона


def _db(p):
    return 10 * math.log10(max(p, 1e-9))


class Music:
    """Уровень мейна (дБ, ~20 раз в секунду) → настроение 0..3, энергия 0..1 и удары. Подстраивается под громкость."""

    def __init__(self, cfg):
        self.cfg = cfg
        self.ref = float(cfg["start_ref"])       # привычная громкость «играют все»
        self.fast = self.slow = self.long = 0.0  # мощность: 0,15 с, 2,5 с, 45 с
        self.t = None
        self.mood, self.since = 0, -1e9
        self.cand, self.cand_t = 0, 0.0
        self.peak_end = -1e9
        self.hold = deque()                      # (t, дБ) за 4 с — по размаху узнаём речь
        self.speech = False
        self.prev = deque(maxlen=3)
        self.flux = {"level": [2.0, 1.5], "bass": [2.0, 1.5]}     # среднее и разброс подъёмов
        self.prev_bass = deque(maxlen=3)
        self.last_hit, self.hits, self.hit_k = -1e9, 0, 0.0
        self.songs = 0                           # растёт с началом каждой песни
        self.quiet_since = None

    def _onset(self, kind, t, x, prev):
        """Подъём уровня относительно только что бывшего минимума, с порогом по недавним подъёмам."""
        if len(prev) == prev.maxlen:
            f = max(0.0, x - min(prev))
            mean, dev = self.flux[kind]
            thr = max(2.0, mean + 1.2 * dev)
            if f > thr and x > self.ref - 20 and self.mood and not self.speech and t - self.last_hit >= float(self.cfg["hit_gap"]):
                self.last_hit, self.hits = t, self.hits + 1
                self.hit_k = clamp(0.55 + 0.45 * (f - thr) / max(3.0, thr))
            f = min(f, 15.0)
            self.flux[kind][0] += (f - mean) * 0.02
            self.flux[kind][1] += (abs(f - mean) - dev) * 0.02
        prev.append(x)

    def bands(self, t, bands):
        if len(bands) > BASS[-1]:
            self._onset("bass", t, _db(sum(10 ** (bands[i] / 10) for i in BASS)), self.prev_bass)

    def level(self, t, db):
        if self.t is None or t - self.t > 2:     # начало или обрыв связи: историю уровня — заново
            self.fast = self.slow = self.long = 10 ** (db / 10)
            self.prev.clear()
            self.hold.clear()
            self.t = t
            self.mood = min(self.mood, 2)
            return
        dt = t - self.t
        if dt < 0.02:                            # дубль пакета (две подписки)
            return
        self.t = t
        p = 10 ** (db / 10)
        self.fast += (p - self.fast) * (1 - math.exp(-dt / 0.15))
        self.slow += (p - self.slow) * (1 - math.exp(-dt / 2.5))
        fast, slow = _db(self.fast), _db(self.slow)
        gate = self.ref - float(self.cfg["silence"])
        if fast > gate:
            self.long += (p - self.long) * (1 - math.exp(-dt / 45))
        # привычная громкость: вверх за секунды, вниз медленно (2 дБ в минуту) и только пока играют
        if slow > self.ref:
            self.ref += (slow - self.ref) * (1 - math.exp(-dt / 4))
        elif slow > gate + 6 and self.mood:
            self.ref = max(slow, self.ref - dt * 2 / 60, -50.0)
        self.hold.append((t, db))
        while t - self.hold[0][0] > 4:
            self.hold.popleft()
        # речь: между словами мейн проваливается почти до тишины (размах 22–50 дБ), у музыки — 3–16 дБ
        v = sorted(x for _, x in self.hold)
        spread = v[int(len(v) * 0.9)] - v[int(len(v) * 0.1)]
        self.speech = spread > float(self.cfg["speech"]) - (5 if self.speech else 0)
        self._onset("level", t, db, self.prev)
        self._mood(t, fast, slow, gate)

    def _mood(self, t, fast, slow, gate):
        rel = slow - self.ref
        quiet = float(self.cfg["quiet"])
        if fast < gate or self.speech:
            c = 0
        elif rel < -(quiet if self.mood < 2 else quiet + 2):
            c = 1
        elif self.mood == 3:
            c = 3 if t - self.since < 35 and slow > _db(self.long) - 0.5 else 2
        elif self.mood == 2 and t - self.since > 10 and t - self.peak_end > 20 and slow > _db(self.long) + 1.5 and rel > -2.5:
            c = 3
        else:
            c = 2
        if c != self.cand:
            self.cand, self.cand_t = c, t
        need = {0: 2.5 if fast >= gate else 1.5, 1: 0.4 if self.mood == 0 else 3.0, 2: 2.5, 3: 1.0}[c]
        if c != self.mood and t - self.cand_t >= need:
            if self.mood == 3:
                self.peak_end = t
            if c == 0:
                self.quiet_since = t
            elif self.mood == 0 and (self.quiet_since is None or t - self.quiet_since > 6):
                self.songs += 1
            self.mood, self.since = c, t

    @property
    def energy(self):
        return clamp(1 + (_db(self.fast) - self.ref) / 18)


class Live:
    title = "ЖИВАЯ МУЗЫКА"

    def __init__(self, engine, in_show=False, aim=None, pos=None, ip=None, clock=time.monotonic, mixer=True):
        """aim — функция наводки голов из шоу (Runner._wl_aim), pos — точки positions.yaml; без них головы не горят."""
        self.in_show, self.engine, self.clock = in_show, engine, clock
        with open(os.path.join(DIR, "settings.yaml"), encoding="utf-8") as f:
            self.cfg = yaml.safe_load(f)
        rig = engine.rig
        used = [f for k in ("front", "back", "wall") for f in self.cfg[k]["fixtures"]] + list(self.cfg["heads"]["fixtures"])
        gone = sorted(set(used) - set(rig.fixtures))
        if gone:
            raise ValueError(f"в патче нет приборов: {', '.join(gone)} (нужен patch_truss.yaml)")
        self.fade, self.step = self.cfg["fade"], float(self.cfg["step"])
        self.lock = threading.RLock()
        self.music = Music(self.cfg["music"])
        self.manual = None                        # 0..3 — настроение держит оператор
        self.gain, self.pulse_gain = Glide(1.0), 1.0
        self.master = Glide(1.0 if in_show else 0.0)
        self.beams = True
        n0 = 0
        self.lv = {k: Glide(float(v[n0])) for k, v in self._tables().items()}
        self.energy = 0.5
        self.pulse, self.hits, self.flip = [0.0] * len(self.cfg["back"]["fixtures"]), 0, 0
        self.color_i, self.color_t, self.song = 0, clock(), 0
        self.col = {k: list(self.cfg["colors"][0][k]) for k in ("back", "wall")}
        self.phase = 0.0                          # своё время картинки: медленнее в тихом, быстрее в подъёме
        self.aim = aim
        self.aimer = SimpleNamespace(show=SimpleNamespace(pos=pos or {}), _wl_paths={}, _wl_pan={},
                                     _wl_vec=self._vec)   # своя память наводки: шоу не задевает
        self.heads = {f: {"mode": "orbit", "lvl": Glide(), "dark": -1e9, "p0": 0.0} for f in self.cfg["heads"]["fixtures"]}
        self.confirm, self.note, self.note_t = ("", 0.0), "", 0.0
        self.last, self.last_mood = clock(), 0
        self.x32 = None
        if mixer:
            ip = ip or self.cfg["mixer"].get("ip")
            self.x32 = X32(ip=ip, last_ip=self._last_ip(), on_level=self._level, on_rta=self._rta, on_found=self._found)
        if not in_show:
            engine.add_effect("live", self.render)
            self.master.to(1.0, seconds=float(self.fade["enter"]))

    @staticmethod
    def _vec(pan, tilt):
        p, t = math.radians(pan), math.radians(tilt)
        return (math.sin(t) * math.cos(p), math.sin(t) * math.sin(p), math.cos(t))

    def _tables(self):
        c = self.cfg
        return {"front": c["front"]["levels"], "base": c["back"]["base"], "pulse": c["back"]["pulse"],
                "wall": c["wall"]["levels"]}

    # --- пульт (вызывается из его потока) --------------------------------------------
    @staticmethod
    def _last_ip():
        try:
            with open(MIXER, encoding="utf-8") as f:
                return (yaml.safe_load(f) or {}).get("ip")
        except (OSError, yaml.YAMLError, AttributeError):
            return None

    def _found(self, ip):
        try:
            with open(MIXER, "w", encoding="utf-8") as f:
                yaml.safe_dump({"ip": ip}, f)
        except OSError:
            pass

    def _level(self, t, db):
        with self.lock:
            self.music.level(t, db)

    def _rta(self, t, bands, is_main):
        if is_main:
            with self.lock:
                self.music.bands(t, bands)

    @property
    def linked(self):
        return self.x32 is None or self.x32.alive

    # --- картинка ----------------------------------------------------------------------
    def mood(self):
        if self.manual is not None:
            return self.manual
        return self.music.mood if self.linked else 1

    def next_color(self, now):
        self.color_i, self.color_t = (self.color_i + 1) % len(self.cfg["colors"]), now

    def _colors(self, now, mood, dt):
        since = now - self.color_t
        if self.music.songs != self.song:
            if self.song:                        # первая песня начинается с первой пары
                self.next_color(now)
            self.song = self.music.songs
        elif (mood > self.last_mood >= 1 and since > float(self.cfg["color_min"])) or \
                (mood and since > float(self.cfg["color_max"])):
            self.next_color(now)
        self.last_mood = mood
        k = 1 - math.exp(-dt / (float(self.cfg["color_fade"]) / 3))
        pair = self.cfg["colors"][self.color_i]
        for name, cur in self.col.items():
            for i in range(4):
                cur[i] += (pair[name][i] - cur[i]) * k

    @staticmethod
    def _rgbw(v):
        return dict(zip(("red", "green", "blue", "white"), (x / 255 for x in v)))

    def _heads(self, now, mood, dt, master):
        out, cfg = {}, self.cfg["heads"]
        for f, h in cfg["fixtures"].items():
            st, home = self.heads[f], self.engine.rig.fixtures[f].home
            want = "hall" if mood == 3 else "orbit"
            can = self.aim is not None and home is not None
            level = float(cfg["levels"][mood]) if can and self.beams else 0.0
            if want != st["mode"] and st["lvl"].out < 0.004:       # переезд — только в темноте
                st["mode"], st["dark"], st["p0"] = want, now, self.phase     # путь — с начала
                self.aimer._wl_paths.pop(f, None)
                self.aimer._wl_pan.pop(f, None)
            ready = want == st["mode"] and now - st["dark"] > float(cfg["travel"])
            st["lvl"].to(level if ready else 0.0, rate=0.5 if ready else 1.4)
            lvl = st["lvl"].tick(dt)
            d = {k: v for k, v in h.items() if k in ("gobo", "gobo_rotation", "gobo_fixed", "prism", "iris", "zoom",
                                                     "focus", "color_wheel")}
            d["dimmer"] = clamp(lvl * master)
            if can:
                hh = dict(h, mode=h["hall"] if st["mode"] == "hall" else "orbit")
                d["pan"], d["tilt"] = self.aim(self.aimer, f, hh, home, self.phase - st["p0"])
            out[f] = d
        return out

    def render(self, t, rig):
        with self.lock:
            now = self.clock()
            dt, self.last = clamp(now - self.last, 0, 0.2), now
            mood, m, linked = self.mood(), self.music, self.linked
            self._colors(now, mood, dt)
            sec = float(self.fade["mood"])
            for k, table in self._tables().items():
                v = float(table[mood])
                if self.lv[k].target != v:
                    self.lv[k].to(v, seconds=sec)
            lv = {k: g.tick(dt) for k, g in self.lv.items()}
            master = self.gain.tick(dt) * self.master.tick(dt)
            self.phase += dt * (0.6, 0.7, 1.0, 1.25)[mood]
            self.energy += ((m.energy if linked else 0.5) - self.energy) * (1 - math.exp(-dt / 0.5))
            # удары: по очереди чётные / нечётные приборы, в подъёме — все
            dec = math.exp(-dt / float(self.cfg["back"]["decay"]))
            self.pulse = [p * dec for p in self.pulse]
            if m.hits != self.hits:
                self.hits, self.flip = m.hits, 1 - self.flip
                if linked:
                    for j in range(len(self.pulse)):
                        k = 1.0 if j % 2 == self.flip else (0.6 if mood == 3 else 0.2)
                        self.pulse[j] = max(self.pulse[j], k * m.hit_k)
            out = {}
            fr = self.cfg["front"]
            for f in fr["fixtures"]:
                out[f] = {"dimmer": clamp(lv["front"] * master), "color": self._rgbw(fr["rgbw"])}
            bk = self.cfg["back"]
            # без связи вместо ударов — волна поглубже
            depth = 0.35 if linked else 0.6
            for j, f in enumerate(bk["fixtures"]):
                w = math.sin(2 * math.pi * (self.phase / float(bk["wave"]) - j / len(bk["fixtures"])))
                v = lv["base"] * (1 + depth * w) + lv["pulse"] * self.pulse[j] * self.pulse_gain
                out[f] = {"dimmer": clamp(v * master), "color": self._rgbw(self.col["back"])}
            for j, f in enumerate(self.cfg["wall"]["fixtures"]):
                w = 0.08 * math.sin(2 * math.pi * (self.phase / 11 + j / 2))
                out[f] = {"dimmer": clamp(lv["wall"] * (0.75 + 0.4 * self.energy + w) * master),
                          "color": self._rgbw(self.col["wall"])}
            out.update(self._heads(now, mood, dt, master))
            return out

    # --- клавиши ---------------------------------------------------------------------------
    def say(self, text):
        self.note, self.note_t = text, self.clock()

    def twice(self, k, text):
        now = self.clock()
        ok = self.confirm[0] == k and now - self.confirm[1] < 3
        self.confirm = ("", 0.0) if ok else (k, now)
        self.say("" if ok else text)
        return ok

    def press(self, k):
        """Одна клавиша. False — выход."""
        with self.lock:
            low = k.lower()
            if low not in ("q", "r"):
                self.confirm = ("", 0.0)
            if low == "a":
                self.manual = None
                self.say("автомат")
            elif k in ("0", "1", "2", "3"):
                self.manual = int(k)
                self.say("держу; a — снова автомат")
            elif low == "c":
                self.next_color(self.clock())
                self.say("цвета: " + self.cfg["colors"][self.color_i]["name"])
            elif k in ("up", "down"):
                g = clamp(round(self.gain.target + (self.step if k == "up" else -self.step), 3), 0.1, 1.3)
                self.gain.to(g, rate=0.4)
                self.say(f"яркость {g * 100:.0f} %")
            elif k in ("+", "=", "-", "_"):
                self.pulse_gain = clamp(round(self.pulse_gain + (0.2 if k in "+=" else -0.2), 2), 0, 2)
                self.say(f"удары {self.pulse_gain * 100:.0f} %")
            elif low == "l":
                self.beams = not self.beams
                self.say("лучи вкл" if self.beams else "лучи выкл")
            elif low == "r":
                if self.twice("r", "переключить анализатор пульта на мейн? ещё раз r") and self.x32:
                    self.say(self.x32.rta_to_main())
            elif low == "q":
                return not self.twice("q", "вернуться к свету шоу? ещё раз q" if self.in_show
                                      else "выйти и погасить свет? ещё раз q")
            return True

    def status(self):
        with self.lock:
            m, now = self.music, self.clock()
            mood = f"[{MOODS[self.mood()]}{' — вручную' if self.manual is not None else ''}]"
            s = mood
            if self.x32 is not None:
                s += " " + self.x32.status()
                if self.x32.alive:
                    db = self.x32.level
                    bar = int(clamp(1 + (db - m.ref) / 30) * 10)
                    s += f" | мейн {'█' * bar}{'·' * (10 - bar)} {db:.0f} дБ"
                    s += f" | {'● удар' if now - m.last_hit < 0.15 else '○     '}"
                    s += " | RTA: мейн" if self.x32.rta_is_main else ""
            return s + (f" | {self.note}" if self.note and now - self.note_t < 6 else "")

    def close(self):
        if self.x32 is not None:
            self.x32.close()
            self.x32 = None


def check(ip=None, seconds=None):
    """Проверка связи без света: находит пульт и показывает уровень мейна. Ctrl+C — закончить."""
    with open(os.path.join(DIR, "settings.yaml"), encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    m = Music(cfg["music"])
    x = X32(ip=ip or cfg["mixer"].get("ip"), last_ip=Live._last_ip(), on_level=m.level,
            on_rta=lambda t, b, main: m.bands(t, b) if main else None)
    print("Ищу X32 в сети… (Mac должен быть в одной сети с пультом; Ctrl+C — закончить)")
    t0, shown = time.monotonic(), None
    try:
        while seconds is None or time.monotonic() - t0 < seconds:
            time.sleep(0.1)
            if x.ip and x.ip != shown:
                shown = x.ip
                print(f"\r\033[KНашёл: {x.ip} ({x.info})")
            s = x.status()
            if x.alive:
                bar = int(clamp(1 + (x.level + 6) / 54) * 30)
                s += f" | мейн {'█' * bar}{'·' * (30 - bar)} {x.level:6.1f} дБ | {MOODS[m.mood]:10} | ударов {m.hits}"
            elif not x.ip and time.monotonic() - t0 > 8:
                s += " — задайте адрес: --x32 IP (на пульте: SETUP → network)"
            print("\r\033[K" + s, end="", flush=True)
    except KeyboardInterrupt:
        pass
    print()
    ok = x.frames > 0
    x.close()
    print("Связь есть, уровень мейна приходит: можно запускать live." if ok else "Уровень мейна не пришёл.")
    return ok


def main(engine):
    import christmas_tc as tc                     # наводка голов — та же, что в шоу
    with open(os.path.join(HERE, "christmas_tc", "positions.yaml"), encoding="utf-8") as f:
        pos = yaml.safe_load(f)
    try:
        s = Live(engine, aim=tc.Runner._wl_aim, pos=pos, ip=os.environ.get("LIVE_X32"))
    except ValueError as e:
        raise SystemExit(f"live: {e}. Запускайте так: python3 shows/live.py")
    print(HELP)
    try:
        for k in read_keys():
            if k is not None and not s.press(k):
                break
            print("\r\033[K" + s.status(), end="", flush=True)
    finally:
        s.close()
    print("\nСвет гаснет.")
    with s.lock:
        s.master.to(0.0, seconds=2.0)
    time.sleep(3.0)


if __name__ == "__main__":
    args = sys.argv[1:]
    if "-h" in args or "--help" in args:
        raise SystemExit(__doc__)
    ip = None
    if "--x32" in args:
        i = args.index("--x32")
        if i + 1 >= len(args):
            raise SystemExit("после --x32 нужен адрес пульта, например --x32 192.168.1.50")
        ip = args[i + 1]
        del args[i:i + 2]
    if "--check" in args:
        raise SystemExit(0 if check(ip) else 1)
    from dmxlight.__main__ import main as cli
    if "--sim" not in args and "--dry-run" not in args and adapter_busy():
        raise SystemExit("Адаптер занят: уже работает другая программа света (например, шоу постановки).\n"
                         "В шоу наберите live, или выйдите из него (q) и запустите снова.")
    if ip:
        os.environ["LIVE_X32"] = ip
    if "--patch" not in args:
        args += ["--patch", os.path.join(ROOT, "patch_truss.yaml")]
    cli(["run", os.path.abspath(__file__)] + args)
