"""Визуальный симулятор света: вместо адаптера ultraDMX кадры DMX рисуются в браузере.

    python -m dmxlight run shows/christmas_tc.py --patch patch_truss.yaml --sim

Открывается страница http://127.0.0.1:8765 — сцена из зала (кімната слева, историческая справа), обе фермы,
лучи Mini Spot и K200 (pan/tilt, зум, ирис, гобо-звезда, призма), дым, экран с видео-клипом.
Шоу работает как обычно (те же команды в терминале), а на странице:
  * mp3 фонограммы (выбрать файл или --audio): Play/пауза/перемотка двигают часы шоу;
  * шкала времени с сигналами и видео-сегментами — клик = перейти;
  * поле команд — то же, что набирать в терминале;
  * «Метка» (клавиша M) — записать текущее время и сигнал, чтобы потом поправить тайминг.

Геометрия (где висит прибор, куда светит) — sim_layout.yaml рядом с патчем. Это примерная картинка для таймингов,
а не точная модель зала: точки луча смотреть на месте (calib).
"""
from __future__ import annotations

import glob
import json
import mimetypes
import os
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote, urlparse

import yaml

from .driver import DMX_SIZE, Driver

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# Цвета колеса головы по имени диапазона в профиле.
WHEEL_NAMES = {
    "white": (1.0, 1.0, 1.0), "red": (1.0, 0.1, 0.05), "orange": (1.0, 0.45, 0.05), "yellow": (1.0, 0.85, 0.1),
    "green": (0.1, 1.0, 0.2), "blue": (0.15, 0.3, 1.0), "cyan": (0.1, 0.9, 1.0), "magenta": (1.0, 0.15, 0.8),
    "pink": (1.0, 0.4, 0.7), "purple": (0.6, 0.15, 1.0),
}
# Колесо K200, если значение не попало в известный диапазон: шаг ~30 (Michael 18.12).
WHEEL_STEPS = [(1.0, 1.0, 1.0), (1.0, 0.1, 0.05), (1.0, 0.45, 0.05), (1.0, 0.85, 0.1), (0.1, 1.0, 0.2),
               (0.15, 0.3, 1.0), (1.0, 0.15, 0.8)]
WHITE = (1.0, 0.96, 0.9)
AMBER = (1.0, 0.55, 0.05)


def _hue(h):
    h = (h % 1.0) * 6
    i, f = int(h), h - int(h)
    return [(1, f, 0), (1 - f, 1, 0), (0, 1, f), (0, 1 - f, 1), (f, 0, 1), (1, 0, 1 - f)][i % 6]


def _in(rng, v):
    return rng[0] <= v <= rng[1]


class Decoder:
    """Кадр DMX → что видно у каждого прибора: цвет, яркость, строб, pan/tilt в градусах, оптика."""

    def __init__(self, rig):
        self.rig = rig

    def fixture(self, fx, frame):
        ch = {}
        rngs = {}
        for i, c in enumerate(fx.channels):
            if "cell" in c:
                continue
            ch[c["type"]] = frame[fx.address - 1 + i]
            if c.get("ranges"):
                rngs[c["type"]] = c["ranges"]
        out = {"n": fx.name}
        if "fog" in ch:
            out["fog"] = round(ch["fog"] / 255, 3)
            return out
        bal = fx.balance
        rgb = [0.0, 0.0, 0.0]
        if fx.cells:   # пиксельный режим бара: среднее по сегментам
            vals = {}
            for i, c in enumerate(fx.channels):
                vals.setdefault(c["type"], []).append(frame[fx.address - 1 + i])
            for k in list(vals):
                ch[k] = sum(vals[k]) / len(vals[k])
        for k, idx in (("red", 0), ("green", 1), ("blue", 2)):
            if k in ch:
                rgb[idx] += ch[k] / 255 / max(0.05, bal.get(k, 1.0))
        for k, col in (("white", WHITE), ("amber", AMBER), ("cold", (0.85, 0.92, 1.0)), ("warm", (1.0, 0.75, 0.45))):
            if k in ch:
                v = ch[k] / 255 / max(0.05, bal.get(k, 1.0))
                rgb = [a + v * b for a, b in zip(rgb, col)]
        if "color_wheel" in ch:
            v = ch["color_wheel"]
            col = None
            for name, r in (rngs.get("color_wheel") or {}).items():
                if name in WHEEL_NAMES and _in(r, v):
                    col = WHEEL_NAMES[name]
            if col is None:
                r = (rngs.get("color_wheel") or {}).get("select")
                if r and _in(r, v):
                    col = _hue((v - r[0]) / max(1, r[1] - r[0]))
                else:
                    col = WHEEL_STEPS[min(len(WHEEL_STEPS) - 1, int((v + 15) // 30))]
            rgb = list(col)
        m = max(rgb)
        if m > 1:
            rgb = [x / m for x in rgb]
        inten = ch["dimmer"] / 255 if "dimmer" in ch else (1.0 if m > 0 else 0.0)
        if "dimmer" not in ch and m > 0:
            rgb = [x / m for x in rgb]
            inten = min(1.0, m)
        strobe = 0.0
        for t in ("strobe", "shutter"):
            if t in ch:
                r = rngs.get(t) or {}
                v = ch[t]
                if "shut" in r and _in(r["shut"], v):
                    inten = 0.0
                elif "strobe_slow_to_fast" in r and _in(r["strobe_slow_to_fast"], v) and not (
                        "open" in r and _in(r["open"], v)):
                    lo, hi = r["strobe_slow_to_fast"]
                    strobe = (v - lo) / max(1, hi - lo)
        out["rgb"] = [round(x, 3) for x in rgb]
        out["i"] = round(inten, 3)
        if strobe:
            out["s"] = round(strobe, 2)
        if "pan" in ch:
            p16 = (ch["pan"] << 8) | ch.get("pan_fine", 0)
            t16 = (ch["tilt"] << 8) | ch.get("tilt_fine", 0)
            out["pan"] = round(p16 / 65535 * fx.pan_range - fx.pan_range / 2, 2)
            out["tilt"] = round(t16 / 65535 * fx.tilt_range - fx.tilt_range / 2, 2)
            for k in ("zoom", "iris", "focus", "prism", "gobo"):
                if k in ch:
                    out[k] = ch[k]
            g = rngs.get("gobo") or {}
            if "gobo" in ch and "star" in g and _in(g["star"], ch["gobo"]):
                out["star"] = 1
            pr = rngs.get("prism") or {}
            if "prism" in ch and not ("out" in pr and _in(pr["out"], ch["prism"])):
                out["prism_on"] = 1
                if "cw_slow_to_fast" in pr and _in(pr["cw_slow_to_fast"], ch["prism"]):
                    out["prism_rot"] = 1
                elif "ccw_fast_to_slow" in pr and _in(pr["ccw_fast_to_slow"], ch["prism"]):
                    out["prism_rot"] = -1
        return out

    def frame(self, frame):
        return [self.fixture(fx, frame) for fx in self.rig.fixtures.values()]


def _find_layout(patch_path):
    cands = []
    if patch_path:
        cands.append(os.path.join(os.path.dirname(os.path.abspath(patch_path)), "sim_layout.yaml"))
    cands.append(os.path.join(ROOT, "sim_layout.yaml"))
    for c in cands:
        if os.path.exists(c):
            with open(c, encoding="utf-8") as f:
                return yaml.safe_load(f) or {}
    return {}


def _default_video_dir():
    for d in (os.path.join(ROOT, "..", "..", "video", "clips"), "~/christmas2026theatre/video/clips"):
        d = os.path.abspath(os.path.expanduser(d))
        if os.path.isdir(d):
            return d
    return None


class SimDriver(Driver):
    """Драйвер-заглушка: хранит последний кадр и отдаёт его странице симулятора."""

    simulated = True

    def __init__(self, rig, patch_path=None, port=8765, audio=None, video_dir=None, open_browser=True):
        self.rig = rig
        self.decoder = Decoder(rig)
        self.current = bytes(DMX_SIZE)
        self.frames = 0
        self.runner = None
        self.layout = _find_layout(patch_path)
        self.audio = os.path.abspath(os.path.expanduser(audio)) if audio else None
        if self.audio and not os.path.exists(self.audio):
            print(f"[SIM] нет файла фонограммы {self.audio} — выберите mp3 на странице")
            self.audio = None
        self.video_dir = os.path.abspath(os.path.expanduser(video_dir)) if video_dir else _default_video_dir()
        self.server = ThreadingHTTPServer(("127.0.0.1", port), self._handler())
        self.server.daemon_threads = True
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}/"
        threading.Thread(target=self.server.serve_forever, name="sim-http", daemon=True).start()
        print(f"[SIM] симулятор света: {self.url}  (видео: {self.video_dir or 'нет папки, --video-dir'})")
        if open_browser:
            try:
                webbrowser.open(self.url)
            except Exception:
                pass

    # --- Driver -----------------------------------------------------------------
    def send(self, frame: bytes) -> None:
        self.current = bytes(frame)
        self.frames += 1

    def close(self) -> None:
        try:
            self.server.shutdown()
        except Exception:
            pass

    def attach(self, runner):
        """Шоу передаёт свой Runner: страница двигает его часы и шлёт команды."""
        self.runner = runner

    # --- данные для страницы ---------------------------------------------------
    def info(self):
        fx = []
        for f in self.rig.fixtures.values():
            kind = ("fog" if "fog" in f.types else "head" if "pan" in f.types else
                    "bar" if f.profile["short"].startswith("wash") else "cob" if "cob" in f.profile["short"] else "par")
            fx.append({"n": f.name, "kind": kind, "profile": f.profile["short"], "address": f.address,
                       "home": list(f.home) if f.home else None})
        d = {"fixtures": fx, "layout": self.layout, "audio": bool(self.audio), "cues": [], "video": []}
        r = self.runner
        if r is not None:
            d["cues"] = [{"id": c["id"], "t": round(c["time"], 2), "note": c.get("note", ""), "scene": c.get("scene", "")}
                         for c in r.show.timed]
            d["video"] = [{"id": s["id"], "clip": s["clip"], "t0": round(s["t0"], 2), "t1": round(s["t1"], 2),
                           "rgb": [s["colors"][0][1].get(k, 0) for k in ("red", "green", "blue")] if s["colors"] else [1, 1, 1],
                           "file": bool(self._clip_path(s["clip"]))}
                          for s in r.show.video.segs]
            d["fog_fixture"] = (r.show.map.get("fog") or {}).get("fixture")
        return d

    def status(self):
        d = {"fx": self.decoder.frame(self.current), "frames": self.frames}
        r = self.runner
        if r is not None:
            with r.lock:
                t = r.last_t
                d.update(mode=r.mode, status=r.status, running=bool(r.clock_t0 is not None) if r.mode == "clock"
                         else r.mode == "man", hold=r.hold, bo=r.blackout, alarm=r.alarm, fx_on=r.fx_on)
                d["t"] = round(r.clock_now(), 3) if r.mode == "clock" else (round(t, 3) if t is not None else None)
        return d

    def _clip_path(self, clip):
        if not clip or not self.video_dir:
            return None
        hits = sorted(glob.glob(os.path.join(self.video_dir, glob.escape(clip) + "*.mp4")))
        return hits[0] if hits else None

    def sync(self, t, playing):
        r = self.runner
        if r is None:
            return
        with r.lock:
            if r.mode != "clock":
                r.mode, r.overlay_cue = "clock", None
            r.last_cue_idx = None if abs(t - (r.last_t or 0)) > 1 else r.last_cue_idx
            r.clock_set(float(t), run=bool(playing), fade=0.3)

    def command(self, cmd):
        r = self.runner
        if r is None:
            return "шоу не подключено к симулятору"
        print(f"> {cmd}   [со страницы]", flush=True)
        r.command(cmd)
        return "ok"

    # --- HTTP --------------------------------------------------------------------
    def _handler(self):
        sim = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def _json(self, obj, code=200):
                b = json.dumps(obj, ensure_ascii=False).encode()
                self.send_response(code)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(b)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(b)

            def _file(self, path, ctype=None):
                size = os.path.getsize(path)
                ctype = ctype or mimetypes.guess_type(path)[0] or "application/octet-stream"
                rng = self.headers.get("Range")
                start, end = 0, size - 1
                if rng and rng.startswith("bytes="):
                    a, _, b = rng[6:].split(",")[0].partition("-")
                    if a:
                        start, end = int(a), (int(b) if b else size - 1)
                    else:
                        start = max(0, size - int(b))
                    end = min(end, size - 1)
                    self.send_response(206)
                    self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
                else:
                    self.send_response(200)
                self.send_header("Content-Type", ctype)
                self.send_header("Accept-Ranges", "bytes")
                self.send_header("Content-Length", str(end - start + 1))
                self.end_headers()
                with open(path, "rb") as f:
                    f.seek(start)
                    left = end - start + 1
                    while left > 0:
                        chunk = f.read(min(1 << 16, left))
                        if not chunk:
                            break
                        self.wfile.write(chunk)
                        left -= len(chunk)

            def do_GET(self):
                path = urlparse(self.path).path
                try:
                    if path in ("/", "/index.html"):
                        self._file(os.path.join(HERE, "sim.html"), "text/html; charset=utf-8")
                    elif path == "/info":
                        self._json(sim.info())
                    elif path == "/state":
                        self._json(sim.status())
                    elif path == "/stream":
                        self.send_response(200)
                        self.send_header("Content-Type", "text/event-stream")
                        self.send_header("Cache-Control", "no-store")
                        self.end_headers()
                        while True:
                            self.wfile.write(b"data: " + json.dumps(sim.status(), ensure_ascii=False).encode() + b"\n\n")
                            self.wfile.flush()
                            time.sleep(1 / 30)
                    elif path == "/audio" and sim.audio:
                        self._file(sim.audio)
                    elif path.startswith("/video/"):
                        p = sim._clip_path(unquote(path[7:]))
                        if p:
                            self._file(p, "video/mp4")
                        else:
                            self.send_error(404)
                    else:
                        self.send_error(404)
                except (BrokenPipeError, ConnectionResetError):
                    pass

            def do_POST(self):
                path = urlparse(self.path).path
                n = int(self.headers.get("Content-Length") or 0)
                try:
                    body = json.loads(self.rfile.read(n) or b"{}")
                except ValueError:
                    body = {}
                try:
                    if path == "/sync":
                        sim.sync(float(body["t"]), bool(body.get("playing")))
                        self._json({"ok": True})
                    elif path == "/cmd":
                        self._json({"ok": True, "msg": sim.command(str(body.get("cmd", "")))})
                    else:
                        self.send_error(404)
                except Exception as e:  # ошибка команды не роняет сервер
                    self._json({"ok": False, "error": repr(e)}, 500)

        return H


def open_sim(rig, patch_path=None, port=8765, audio=None, video_dir=None, open_browser=True) -> SimDriver:
    return SimDriver(rig, patch_path=patch_path, port=port, audio=audio, video_dir=video_dir, open_browser=open_browser)
