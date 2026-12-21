"""Имитатор LumenStage: шлёт /lumenstage/video по OSC/UDP, как настоящий (10 раз в секунду + при изменениях).

Нужен, чтобы проверить режим lumen без второго компьютера:
    python3 tools/lumenstage_sim.py                       # интерактивно, на 127.0.0.1:7778
    python3 tools/lumenstage_sim.py --host 192.168.1.20   # на другой компьютер
    python3 tools/lumenstage_sim.py --demo                # сам прогоняет play/пауза/перемотка/stop

Команды (интерактивно): p — play/пауза, s — stop, 21:05 или 1265 — перемотка, +10 / -10,
x 2 — скорость, n — пропасть на 3 с (имитация обрыва связи), q — выход.
"""
from __future__ import annotations

import argparse
import sys
import threading
import time

from pythonosc.udp_client import SimpleUDPClient


class Sim:
    def __init__(self, host, port, duration=2160.0, name="svyato"):
        self.c = SimpleUDPClient(host, port)
        self.state, self.pos, self.dur, self.speed = "paused", 0.0, duration, 1.0
        self.t_ref = time.monotonic()
        self.jumps, self.seq, self.name = 0, 0, name
        self.mute_until = 0.0
        self.lock = threading.Lock()

    def now_pos(self):
        if self.state == "playing":
            return min(self.dur, self.pos + (time.monotonic() - self.t_ref) * self.speed)
        return self.pos

    def _fix(self):
        self.pos, self.t_ref = self.now_pos(), time.monotonic()

    def send(self):
        with self.lock:
            if time.monotonic() < self.mute_until:
                return
            p = self.now_pos()
            if self.state == "playing" and p >= self.dur:      # конец: держит последний кадр
                self.state, self.pos = "paused", self.dur
            self.seq += 1
            sp = self.speed if self.state == "playing" else 0.0
            pos = 0.0 if self.state == "stopped" else p
            self.c.send_message("/lumenstage/video",
                                [self.state, float(pos), float(self.dur), float(sp), 0, "", self.jumps, self.seq,
                                 self.name])

    def do(self, cmd):
        cmd = cmd.strip().lower()
        with self.lock:
            if cmd == "p":
                self._fix()
                self.state = "paused" if self.state == "playing" else "playing"
            elif cmd == "s":
                self._fix()
                self.state, self.pos = "stopped", 0.0
            elif cmd.startswith("x "):
                self._fix()
                self.speed = float(cmd[2:])
            elif cmd == "n":
                self.mute_until = time.monotonic() + 3
            elif cmd[:1] in "+-" and cmd[1:].replace(".", "", 1).isdigit():
                self._fix()
                self.pos = max(0.0, self.pos + float(cmd))
                self.jumps += 1
            elif cmd:
                try:
                    parts = [float(x) for x in cmd.split(":")]
                    sec = sum(v * 60 ** i for i, v in enumerate(reversed(parts)))
                except ValueError:
                    print("не понял", cmd)
                    return
                self._fix()
                self.pos = sec
                self.jumps += 1
                if self.state == "stopped":
                    self.state = "paused"
        self.send()                     # «сразу при любом изменении»

    def run_sender(self, stop):
        while not stop.is_set():
            self.send()
            time.sleep(1.0 if self.state == "stopped" else 0.1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=7778)
    ap.add_argument("--demo", action="store_true")
    a = ap.parse_args()
    sim = Sim(a.host, a.port)
    stop = threading.Event()
    threading.Thread(target=sim.run_sender, args=(stop,), daemon=True).start()
    print(f"LumenStage-имитатор → {a.host}:{a.port}")
    try:
        if a.demo:
            steps = [(0, "8:45"), (1, "p"), (8, "p"), (3, "p"), (5, "17:40"), (6, "s"), (3, "p"),
                     (5, "n"), (6, "+30"), (5, "p")]
            for wait, cmd in steps:
                time.sleep(wait)
                print(f"[{time.strftime('%H:%M:%S')}] имитатор: {cmd}", flush=True)
                sim.do(cmd)
            time.sleep(3)
        else:
            for line in sys.stdin:
                if line.strip().lower() == "q":
                    break
                sim.do(line)
    finally:
        stop.set()


if __name__ == "__main__":
    main()
