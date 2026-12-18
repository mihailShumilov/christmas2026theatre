"""Движок: плавные переходы между сценами, эффекты поверх сцен, список кью для службы."""
from __future__ import annotations

import math
import threading
import time
from typing import Callable, Dict, List, Optional

from .driver import DMX_SIZE, Driver
from .rig import Rig, empty_state, merge_state

# Сцена: {цель: атрибуты}. Цель — имя прибора, группы или список.
# Атрибуты: dimmer 0..1, color (имя/#hex/(r,g,b)/dict), strobe 0..1 или None,
#           pan/tilt (градусы от центра), cells [цвета по сегментам],
#           любые типы каналов из профиля: gobo=…, macro=…, shutter='open', control='motor_reset'.
Scene = Dict[object, dict]

Effect = Callable[[float, Rig], Dict[str, dict]]


class Engine:
    def __init__(self, rig: Rig, driver: Driver, fps: int = 40):
        self.rig = rig
        self.driver = driver
        self.fps = fps
        self.states: Dict[str, dict] = {n: empty_state() for n in rig.fixtures}
        self._from = bytearray(DMX_SIZE)
        self._to = bytearray(DMX_SIZE)
        self._fade_start = 0.0
        self._fade_len = 0.0
        self.effects: Dict[str, Effect] = {}
        self._lock = threading.RLock()
        self._stop = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self.output = bytearray(DMX_SIZE)
        self.t0 = time.monotonic()

    # --- жизненный цикл --------------------------------------------------------
    def start(self):
        self._thread = threading.Thread(target=self._loop, name="dmx-engine", daemon=True)
        self._thread.start()
        return self

    def stop(self, blackout: bool = True):
        if blackout:
            self.blackout(0)
            time.sleep(3.0 / self.fps)
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=2)
        self.driver.close()

    def __enter__(self):
        return self.start()

    def __exit__(self, *exc):
        self.stop()

    # --- сцены -----------------------------------------------------------------
    def apply(self, scene: Scene, fade: float = 0.0, replace: bool = False):
        """Перейти к сцене за fade секунд. replace=True — всё, что не упомянуто, гаснет."""
        with self._lock:
            new_states = {n: (empty_state() if replace else s) for n, s in self.states.items()}
            for target, attrs in scene.items():
                for fx in self.rig.resolve(target):
                    new_states[fx.name] = merge_state(new_states[fx.name], attrs)
            self.states = new_states
            self._from = bytearray(self.output)
            self._to = self.rig.render(self.states)
            self._fade_start = time.monotonic()
            self._fade_len = max(0.0, float(fade))

    def set(self, target, fade: float = 0.0, **attrs):
        self.apply({target: attrs}, fade=fade)

    def blackout(self, fade: float = 1.0):
        self.clear_effects()
        self.apply({}, fade=fade, replace=True)

    def wait_fade(self):
        while True:
            with self._lock:
                left = self._fade_start + self._fade_len - time.monotonic()
            if left <= 0:
                return
            time.sleep(min(left, 0.05))

    # --- эффекты ---------------------------------------------------------------
    def add_effect(self, name: str, effect: Effect):
        with self._lock:
            self.effects[name] = effect

    def remove_effect(self, name: str):
        with self._lock:
            self.effects.pop(name, None)

    def clear_effects(self):
        with self._lock:
            self.effects.clear()

    # --- цикл вывода -----------------------------------------------------------
    def compute_frame(self, now: Optional[float] = None) -> bytearray:
        now = time.monotonic() if now is None else now
        with self._lock:
            if self._fade_len > 0:
                p = max(0.0, min(1.0, (now - self._fade_start) / self._fade_len))
            else:
                p = 1.0
            frame = bytearray(DMX_SIZE)
            for i in range(DMX_SIZE):
                a, b = self._from[i], self._to[i]
                frame[i] = b if (a == b or i in self.rig.snap or p >= 1.0) else round(a + (b - a) * p)
            if self.effects:
                t = now - self.t0
                for eff in list(self.effects.values()):
                    overrides = eff(t, self.rig) or {}
                    for target, attrs in overrides.items():
                        for fx in self.rig.resolve(target):
                            fx.render(merge_state(self.states[fx.name], attrs), frame)
            return frame

    def _loop(self):
        period = 1.0 / self.fps
        while not self._stop.is_set():
            start = time.monotonic()
            self.output = self.compute_frame(start)
            try:
                self.driver.send(self.output)
            except Exception as e:  # не роняем шоу из-за одного кадра
                print(f"[DMX] ошибка отправки: {e}")
            time.sleep(max(0.0, period - (time.monotonic() - start)))


# --- готовые эффекты ------------------------------------------------------------

def breathe(target, period: float = 6.0, low: float = 0.3, high: float = 1.0) -> Effect:
    """Медленное "дыхание" яркости (для молитвы/фона)."""
    def eff(t, rig):
        x = (math.sin(2 * math.pi * t / period) + 1) / 2
        return {target: {"dimmer": low + (high - low) * x}}
    return eff


def chase(targets: List[str], colors: List[object], step: float = 1.0, dimmer: float = 1.0) -> Effect:
    """Бегущие цвета по списку приборов: на каждом шаге цвета сдвигаются на один прибор."""
    def eff(t, rig):
        k = int(t / step)
        out = {}
        for i, name in enumerate(targets):
            out[name] = {"color": colors[(i + k) % len(colors)], "dimmer": dimmer}
        return out
    return eff


def rainbow(targets: List[str], period: float = 20.0, dimmer: float = 1.0, spread: float = 0.15) -> Effect:
    """Плавная радуга (HSV) с фазовым сдвигом между приборами."""
    import colorsys

    def eff(t, rig):
        out = {}
        for i, name in enumerate(targets):
            h = (t / period + i * spread) % 1.0
            out[name] = {"color": colorsys.hsv_to_rgb(h, 1.0, 1.0), "dimmer": dimmer}
        return out
    return eff


def pixel_wave(target: str, colors: List[object], cells: int = 8, period: float = 4.0) -> Effect:
    """Для WASH 243 в 24ch: волна по 8 сегментам."""
    def eff(t, rig):
        shift = int((t / period) * cells) % cells
        seq = [colors[(i + shift) % len(colors)] for i in range(cells)]
        return {target: {"cells": seq}}
    return eff


# --- список кью ------------------------------------------------------------------

class Cue:
    def __init__(self, name: str, scene: Scene, fade: float = 2.0, effects: Optional[Dict[str, Effect]] = None,
                 replace: bool = True, follow: Optional[float] = None, note: str = ""):
        self.name, self.scene, self.fade, self.replace = name, scene, fade, replace
        self.effects = effects or {}
        self.follow = follow  # через сколько секунд автоматически перейти к следующей (None = ждать GO)
        self.note = note


class CueList:
    """Оператор жмёт Enter (GO) — свет переходит к следующей кью. 'b' — назад, 'q' — выход."""

    def __init__(self, engine: Engine, cues: List[Cue]):
        self.engine, self.cues, self.index = engine, cues, -1

    def go(self, index: Optional[int] = None):
        self.index = self.index + 1 if index is None else index
        if self.index >= len(self.cues):
            print("— конец списка —")
            self.index = len(self.cues) - 1
            return
        cue = self.cues[self.index]
        self.engine.clear_effects()
        self.engine.apply(cue.scene, fade=cue.fade, replace=cue.replace)
        for n, e in cue.effects.items():
            self.engine.add_effect(n, e)
        print(f"▶ [{self.index + 1}/{len(self.cues)}] {cue.name}  (fade {cue.fade}s) {cue.note}")

    def run_interactive(self):
        print("Enter = GO, b = назад, номер = перейти к кью, q = выход (с плавным затемнением)")
        for i, c in enumerate(self.cues, 1):
            print(f"  {i:2}. {c.name}" + (f" — {c.note}" if c.note else ""))
        while True:
            nxt = self.index + 1
            if 0 <= self.index < len(self.cues) and self.cues[self.index].follow is not None and nxt < len(self.cues):
                time.sleep(self.cues[self.index].follow)
                self.go()
                continue
            cmd = input("GO> ").strip().lower()
            if cmd == "q":
                break
            if cmd == "b":
                self.go(max(0, self.index - 1))
            elif cmd.isdigit():
                self.go(int(cmd) - 1)
            else:
                self.go()
