"""Профили приборов, патч и перевод "логического" состояния прибора в DMX-каналы."""
from __future__ import annotations

import copy
import os
from typing import Dict, Iterable, List, Optional

import yaml

from . import colors as C
from .driver import DMX_SIZE

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Логические атрибуты, которые понимает Fixture.render. Всё остальное считается именем
# типа канала (gobo, macro, control, ...) и пишется как есть (0..255).
LOGICAL = {"dimmer", "color", "strobe", "pan", "tilt", "cells", "raw"}


def load_profiles(folder: Optional[str] = None) -> Dict[str, dict]:
    folder = folder or os.path.join(ROOT, "fixtures")
    profiles = {}
    for fn in sorted(os.listdir(folder)):
        if fn.endswith((".yaml", ".yml")):
            with open(os.path.join(folder, fn), encoding="utf-8") as f:
                p = yaml.safe_load(f)
            profiles[p["short"]] = p
    return profiles


def _expand_channels(mode: dict) -> List[dict]:
    if "channels" in mode:
        return [dict(c) for c in mode["channels"]]
    cells = mode["pixel_cells"]
    return [{"type": t, "cell": i + 1} for i in range(cells) for t in mode["channels_per_cell"]]


def empty_state() -> dict:
    return {"dimmer": 0.0, "color": {}, "strobe": None, "pan": None, "tilt": None, "cells": None, "raw": {}}


class Fixture:
    def __init__(self, name: str, profile: dict, mode: str, address: int):
        if mode not in profile["modes"]:
            raise ValueError(f"{name}: у профиля {profile['short']} нет режима {mode}. Есть: {list(profile['modes'])}")
        self.name = name
        self.profile = profile
        self.mode = mode
        self.address = int(address)
        self.channels = _expand_channels(profile["modes"][mode])
        self.footprint = len(self.channels)
        if self.address < 1 or self.address + self.footprint - 1 > DMX_SIZE:
            raise ValueError(f"{name}: адрес {address} + {self.footprint} каналов вне 1..512")
        self.types = {c["type"] for c in self.channels}
        self.cells = sorted({c["cell"] for c in self.channels if "cell" in c})
        self.color_types = self.types & {"red", "green", "blue", "white", "amber", "uv", "cold", "warm"}
        self.has_dimmer = "dimmer" in self.types
        self.pan_range = float(profile.get("pan_range_deg", 540))
        self.tilt_range = float(profile.get("tilt_range_deg", 270))
        # Баланс белого: множители для цветовых каналов (дешёвые RGB-диоды дают "фиолетовый белый")
        self.home = None  # (pan, tilt) "домашняя" точка — центр сцены; берётся, если сцена не задала pan/tilt
        self.balance = {k: float(v) for k, v in (profile.get("white_balance") or {}).items()}
        # Обход перекрытия адресов (patch.yaml): skip — каналы, которые прибор НЕ пишет (их пишет сосед);
        # fixed — канал всегда = число (fixed dimmer: яркость уходит в цветовые каналы); limit — потолок канала.
        self.skip, self.fixed, self.limit = set(), {}, {}
        self.aim_invert = set()

    # --- helpers ---------------------------------------------------------------
    def dmx_channels(self) -> range:
        """Абсолютные номера DMX-каналов прибора (1..512)."""
        return [self.address + i for i, c in enumerate(self.channels) if c["type"] not in self.skip]

    def snap_mask(self) -> List[int]:
        """Индексы (0-based) каналов, которые нельзя плавно фейдить (колёса, макросы)."""
        return [self.address - 1 + i for i, c in enumerate(self.channels) if c.get("snap") or c["type"].endswith("_fine")]

    def range_value(self, ch_type: str, range_name: str) -> int:
        """Середина именованного диапазона из профиля, напр. range_value('shutter','open')."""
        for c in self.channels:
            if c["type"] == ch_type and range_name in (c.get("ranges") or {}):
                lo, hi = c["ranges"][range_name]
                return (lo + hi) // 2
        raise KeyError(f"{self.name}: нет диапазона {ch_type}.{range_name}")

    def __repr__(self):
        return f"<{self.name} {self.profile['short']}/{self.mode} @{self.address}>"

    # --- render ----------------------------------------------------------------
    def render(self, state: dict, frame: bytearray) -> None:
        dim = max(0.0, min(1.0, float(state.get("dimmer") or 0)))
        base = C.adapt(C.resolve(state.get("color")), self.color_types)
        virtual_dim = 1.0 if self.has_dimmer and "dimmer" not in self.fixed else dim
        cell_colors = None
        if state.get("cells") and self.cells:
            cell_colors = [C.adapt(C.resolve(c), self.color_types) for c in state["cells"]]
        raw = dict(state.get("raw") or {})
        pan_deg = state.get("pan") if state.get("pan") is not None else (self.home[0] if self.home else None)
        tilt_deg = state.get("tilt") if state.get("tilt") is not None else (self.home[1] if self.home else None)
        for k, v in state.items():
            if k not in LOGICAL and v is not None:
                raw[k] = v

        for i, ch in enumerate(self.channels):
            t = ch["type"]
            val = int(ch.get("default", 0))
            if t == "dimmer":
                val = round(dim * 255)
            elif t in self.color_types:
                src = base
                if cell_colors is not None and "cell" in ch:
                    src = cell_colors[(ch["cell"] - 1) % len(cell_colors)]
                val = round(src.get(t, 0.0) * self.balance.get(t, 1.0) * virtual_dim * 255)
            elif t in ("strobe",):
                s = state.get("strobe")
                if s:
                    lo, hi = (ch.get("ranges") or {}).get("strobe_slow_to_fast", [10, 255])
                    val = round(lo + (hi - lo) * max(0.0, min(1.0, float(s))))
            elif t == "shutter":
                rngs = ch.get("ranges") or {}
                s = state.get("strobe")
                if dim <= 0 and "closed" in rngs:
                    val = (rngs["closed"][0] + rngs["closed"][1]) // 2
                elif s and "strobe_slow_to_fast" in rngs:
                    lo, hi = rngs["strobe_slow_to_fast"]
                    val = round(lo + (hi - lo) * max(0.0, min(1.0, float(s))))
                elif "open" in rngs:
                    val = (rngs["open"][0] + rngs["open"][1]) // 2
            elif t in ("pan", "pan_fine") and pan_deg is not None:
                v16 = self._deg16(pan_deg, self.pan_range)
                val = (v16 >> 8) if t == "pan" else (v16 & 0xFF)
            elif t in ("tilt", "tilt_fine") and tilt_deg is not None:
                v16 = self._deg16(tilt_deg, self.tilt_range)
                val = (v16 >> 8) if t == "tilt" else (v16 & 0xFF)
            if t in raw:
                rv = raw[t]
                if isinstance(rv, str):
                    rv = self.range_value(t, rv)
                val = int(rv)
            if t in self.skip:
                continue
            if t in self.fixed:
                val = int(self.fixed[t])
            if t in self.limit:
                val = min(val, int(self.limit[t]))
            frame[self.address - 1 + i] = max(0, min(255, val))

    @staticmethod
    def _deg16(deg: float, full_range: float) -> int:
        """Градусы от центра (-range/2..+range/2) -> 16 бит."""
        x = (float(deg) + full_range / 2) / full_range
        return max(0, min(65535, round(x * 65535)))


class Rig:
    """Все приборы из patch.yaml + группы."""

    def __init__(self, patch_path: Optional[str] = None, profiles: Optional[dict] = None):
        patch_path = patch_path or os.path.join(ROOT, "patch.yaml")
        with open(patch_path, encoding="utf-8") as f:
            patch = yaml.safe_load(f)
        profiles = profiles or load_profiles()
        self.fixtures: Dict[str, Fixture] = {}
        for item in patch["fixtures"]:
            if item["profile"] not in profiles:
                raise ValueError(f"Нет профиля '{item['profile']}' (есть: {list(profiles)})")
            fx = Fixture(item["name"], profiles[item["profile"]], str(item["mode"]), item["address"])
            fx.skip = set(item.get("skip") or [])
            fx.fixed = dict(item.get("fixed") or {})
            fx.limit = dict(item.get("limit") or {})
            fx.aim_invert = set(item.get("aim_invert") or [])   # [pan] / [tilt]: в aim клавиши наоборот
            if item.get("home"):
                fx.home = (float(item["home"][0]), float(item["home"][1]))
            self.fixtures[fx.name] = fx
        self.groups: Dict[str, List[str]] = {k: list(v) for k, v in (patch.get("groups") or {}).items()}
        self._check_overlaps()
        self.snap = set()
        for fx in self.fixtures.values():
            self.snap.update(fx.snap_mask())

    def _check_overlaps(self):
        used = {}
        for fx in self.fixtures.values():
            for ch in fx.dmx_channels():
                if ch in used:
                    raise ValueError(f"Пересечение адресов: канал {ch} у {used[ch]} и {fx.name}")
                used[ch] = fx.name

    def resolve(self, target) -> List[Fixture]:
        """'par1' | 'pars' (группа) | список имён -> список приборов."""
        if isinstance(target, (list, tuple)):
            out = []
            for t in target:
                out.extend(self.resolve(t))
            return out
        if target in self.fixtures:
            return [self.fixtures[target]]
        if target in self.groups:
            return self.resolve(self.groups[target])
        raise KeyError(f"Нет прибора/группы '{target}'. Приборы: {list(self.fixtures)}; группы: {list(self.groups)}")

    def render(self, states: Dict[str, dict]) -> bytearray:
        frame = bytearray(DMX_SIZE)
        for name, fx in self.fixtures.items():
            fx.render(states.get(name) or empty_state(), frame)
        return frame

    def table(self) -> str:
        lines = [f"{'Прибор':8} {'Профиль':10} {'Режим':10} {'Адрес':>5}  Каналы"]
        for fx in sorted(self.fixtures.values(), key=lambda f: f.address):
            lines.append(f"{fx.name:8} {fx.profile['short']:10} {fx.mode:10} {fx.address:5}  "
                         f"{fx.address}-{fx.address + fx.footprint - 1}")
        return "\n".join(lines)


def merge_state(state: dict, attrs: dict) -> dict:
    s = copy.deepcopy(state)
    for k, v in attrs.items():
        if k == "raw":
            s.setdefault("raw", {}).update(v)
        else:
            s[k] = v
    return s
