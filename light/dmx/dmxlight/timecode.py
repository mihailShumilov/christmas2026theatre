"""Приём MIDI Time Code (MTC) из Logic через IAC Driver.

Logic: Файл → Настройки проекта → Синхронизация → MIDI → передавать MTC на IAC Driver.
Нужны пакеты: pip install mido python-rtmidi

MtcClock.now() -> (секунды таймкода | None, бежит ли таймкод).
  * quarter-frame: 8 частей собираются в полный таймкод (+2 кадра на передачу);
    между ними время досчитывается по часам компьютера, но не дальше lost_after;
  * full-frame SysEx (F0 7F 7F 01 01 hh mm ss ff F7) — Logic шлёт при перемотке/остановке;
  * таймкода нет дольше lost_after → running=False (шоу держит свет, не гасит).
"""
from __future__ import annotations

import threading
import time
from typing import Optional, Tuple

RATES = {0: 24.0, 1: 25.0, 2: 29.97, 3: 30.0}


def tc_to_seconds(h: int, m: int, s: int, f: int, fps: float) -> float:
    return h * 3600 + m * 60 + s + f / fps


def parse_tc(text: str, fps: float = 25.0) -> float:
    """'01:00:00:00' -> секунды."""
    h, m, s, f = (int(x) for x in str(text).split()[0].split(":"))
    return tc_to_seconds(h, m, s, f, fps)


class MtcClock:
    def __init__(self, port_hint: str = "IAC", lost_after: float = 0.3):
        self.lost_after = lost_after
        self._lock = threading.Lock()
        self._parts = [0] * 8
        self._got = 0
        self._anchor: Optional[Tuple[float, float]] = None   # (секунды TC, monotonic)
        self._last_qf = 0.0
        self.fps = 25.0
        self.port_name = None
        self.error = None
        self._port = None
        try:
            import mido  # noqa
        except Exception as e:  # pragma: no cover
            self.error = f"нет mido/python-rtmidi ({e}); pip install mido python-rtmidi"
            return
        try:
            names = mido.get_input_names()
            match = [n for n in names if port_hint.lower() in n.lower()]
            if not match:
                self.error = f"MIDI-вход с '{port_hint}' не найден. Есть: {names}"
                return
            self.port_name = match[0]
            self._port = mido.open_input(self.port_name, callback=self._on_msg)
        except Exception as e:  # pragma: no cover
            self.error = f"MIDI: {e}"

    def close(self):
        if self._port is not None:
            try:
                self._port.close()
            except Exception:
                pass

    # --- приём ---------------------------------------------------------------
    def _on_msg(self, msg):
        now = time.monotonic()
        if msg.type == "quarter_frame":
            self.feed_quarter(msg.frame_type, msg.frame_value, now)
        elif msg.type == "sysex":
            self.feed_sysex(tuple(msg.data), now)

    def feed_quarter(self, ftype: int, fval: int, now: Optional[float] = None):
        now = time.monotonic() if now is None else now
        with self._lock:
            self._parts[ftype] = fval
            self._got |= 1 << ftype
            self._last_qf = now
            if ftype == 7 and self._got == 0xFF:
                p = self._parts
                f = p[0] | (p[1] << 4)
                s = p[2] | (p[3] << 4)
                m = p[4] | (p[5] << 4)
                h = p[6] | ((p[7] & 1) << 4)
                self.fps = RATES.get((p[7] >> 1) & 3, 25.0)
                sec = tc_to_seconds(h, m, s, f, self.fps) + 2.0 / self.fps
                self._anchor = (sec, now)
                self._got = 0

    def feed_sysex(self, data: tuple, now: Optional[float] = None):
        # 7F <dev> 01 01 hh mm ss ff
        if len(data) >= 8 and data[0] == 0x7F and data[2] == 0x01 and data[3] == 0x01:
            now = time.monotonic() if now is None else now
            hh, mm, ss, ff = data[4:8]
            with self._lock:
                self.fps = RATES.get((hh >> 5) & 3, 25.0)
                self._anchor = (tc_to_seconds(hh & 0x1F, mm, ss, ff, self.fps), now)
                self._got = 0

    # --- чтение --------------------------------------------------------------
    def now(self) -> Tuple[Optional[float], bool]:
        t = time.monotonic()
        with self._lock:
            if self._anchor is None:
                return None, False
            sec, at = self._anchor
            running = (t - self._last_qf) <= self.lost_after
            if running:
                return sec + min(t - at, self.lost_after), True
            return sec, False
