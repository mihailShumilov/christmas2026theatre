"""Приём времени видео из LumenStage (OSC по UDP), режим `lumen` в шоу christmas_tc.

LumenStage шлёт на порт 7778 (настраивается) адрес /lumenstage/video, аргументы по порядку:
  1 str   "playing" | "paused" | "stopped"
  2 float позиция в видео, с
  3 float длительность, с (0 — пока неизвестна)
  4 float скорость (0 — картинка стоит)
  5 int   номер метки (не нужен)      6 str текст метки (не нужен)
  7 int   счётчик прыжков (растёт при перемотке и повторе по кругу)
  8 int   номер сообщения
  9 str   название видео без расширения ('' — передача выключена)
Лишние аргументы и другие адреса игнорируются. Сообщения — при каждом изменении и каждые 0,1 с.
Мы только слушаем (0.0.0.0), ничего не отвечаем. Нужен пакет: pip install python-osc

LumenClock принимает в своём потоке (не тормозит вывод на свет); snapshot() отдаёт последнее
состояние и позицию, досчитанную по часам компьютера с момента приёма.
"""
from __future__ import annotations

import threading
import time
from typing import Optional

ADDRESS = "/lumenstage/video"


class LumenClock:
    def __init__(self, port: int = 7778, host: str = "0.0.0.0"):
        self.port, self.host = int(port), host
        self.error: Optional[str] = None
        self._lock = threading.Lock()
        self._last: Optional[dict] = None
        self._count = 0
        self._bad = 0
        self._server = None
        self._thread = None
        try:
            from pythonosc.dispatcher import Dispatcher
            from pythonosc.osc_server import BlockingOSCUDPServer
        except Exception as e:  # pragma: no cover
            self.error = f"нет python-osc ({e}); установить: pip3 install python-osc"
            return
        d = Dispatcher()
        d.map(ADDRESS, self._on_msg)
        d.set_default_handler(lambda *a: None)     # другие адреса — молча мимо
        try:
            self._server = BlockingOSCUDPServer((self.host, self.port), d)
        except OSError as e:
            self.error = f"порт {self.port} занят или недоступен: {e}"
            return
        self._thread = threading.Thread(target=self._server.serve_forever, kwargs={"poll_interval": 0.2},
                                        name="lumenstage-osc", daemon=True)
        self._thread.start()

    @property
    def ok(self) -> bool:
        return self._server is not None

    def _on_msg(self, _addr, *args):
        now = time.monotonic()
        try:
            state = str(args[0]).strip().lower()
            if state not in ("playing", "paused", "stopped"):
                raise ValueError(state)
            pos = float(args[1]) if len(args) > 1 else 0.0
            dur = float(args[2]) if len(args) > 2 else 0.0
            speed = float(args[3]) if len(args) > 3 else 0.0
            jumps = int(args[6]) if len(args) > 6 else 0
            seq = int(args[7]) if len(args) > 7 else 0
            name = str(args[8]) if len(args) > 8 else ""
        except Exception:
            with self._lock:
                self._bad += 1
            return
        with self._lock:
            self._count += 1
            self._last = {"state": state, "pos": pos, "dur": dur, "speed": speed, "jumps": jumps,
                          "seq": seq, "name": name, "recv": now}

    def snapshot(self) -> Optional[dict]:
        """Последнее сообщение + age (с с момента приёма) и pos_now (позиция сейчас)."""
        with self._lock:
            m = None if self._last is None else dict(self._last)
            count, bad = self._count, self._bad
        if m is None:
            return None
        now = time.monotonic()
        m["age"] = now - m["recv"]
        p = m["pos"]
        if m["state"] == "playing":
            p += m["speed"] * min(m["age"], 1.0)    # досчёт не дальше 1 с (дальше — «нет связи»)
            if m["dur"] > 0:
                p = min(p, m["dur"])
        m["pos_now"] = p
        m["count"], m["bad"] = count, bad
        return m

    def close(self):
        if self._server is not None:
            try:
                self._server.shutdown()
                self._server.server_close()
            except Exception:
                pass
            self._server = None
