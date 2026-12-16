"""Палитра. Цвет задаётся долями 0..1 по "эмиттерам": red, green, blue, white, amber, uv.

Прибор берёт то, что у него есть, а недостающее пересчитывает:
  * нет white  -> white добавляется в R+G+B
  * нет amber  -> amber = red + 0.45*green
  * White-COB (cold/warm) -> берёт white/amber/тёплость, остальное игнорирует
"""
from __future__ import annotations

PALETTE = {
    "off": {},
    "white": {"white": 1.0},
    "warm_white": {"white": 0.7, "amber": 0.6},
    "cool_white": {"white": 1.0, "blue": 0.25},
    "candle": {"amber": 1.0, "red": 0.25},
    "amber": {"amber": 1.0},
    "red": {"red": 1.0},
    "deep_red": {"red": 1.0, "amber": 0.1},
    "orange": {"red": 1.0, "green": 0.35, "amber": 0.6},
    "gold": {"red": 1.0, "green": 0.6, "amber": 0.8, "white": 0.1},
    "yellow": {"red": 1.0, "green": 0.85},
    "green": {"green": 1.0},
    "teal": {"green": 0.8, "blue": 0.6},
    "cyan": {"green": 1.0, "blue": 1.0},
    "sky": {"green": 0.5, "blue": 1.0, "white": 0.3},
    "blue": {"blue": 1.0},
    "royal_blue": {"blue": 1.0, "red": 0.12},
    "lavender": {"red": 0.45, "blue": 1.0, "white": 0.35},
    "purple": {"red": 0.6, "blue": 1.0},
    "magenta": {"red": 1.0, "blue": 1.0},
    "pink": {"red": 1.0, "blue": 0.45, "white": 0.25},
    "uv": {"uv": 1.0, "blue": 0.6, "red": 0.25},
}


def resolve(color) -> dict:
    """color: имя из PALETTE, '#RRGGBB', кортеж (r,g,b) 0..1 или dict эмиттеров."""
    if color is None:
        return {}
    if isinstance(color, dict):
        return dict(color)
    if isinstance(color, str):
        if color.startswith("#") and len(color) == 7:
            r, g, b = (int(color[i:i + 2], 16) / 255 for i in (1, 3, 5))
            return {"red": r, "green": g, "blue": b}
        if color not in PALETTE:
            raise KeyError(f"Неизвестный цвет '{color}'. Есть: {', '.join(sorted(PALETTE))}")
        return dict(PALETTE[color])
    if isinstance(color, (tuple, list)) and len(color) == 3:
        r, g, b = color
        return {"red": r, "green": g, "blue": b}
    raise ValueError(f"Не понимаю цвет: {color!r}")


def adapt(emitters: dict, available: set) -> dict:
    """Перевести набор эмиттеров в то, что умеет прибор. Возвращает доли 0..1."""
    e = {k: float(v) for k, v in emitters.items()}
    out = {}
    if {"cold", "warm"} & available and not ({"red", "green", "blue"} & available):
        # Белый COB с регулировкой температуры
        warmth = e.get("amber", 0) + 0.5 * e.get("red", 0)
        cold = e.get("white", 0) + 0.5 * e.get("blue", 0)
        if not warmth and not cold:
            cold = max(e.get("green", 0), 0)
        out["cold"] = cold
        out["warm"] = warmth
        return {k: min(1.0, v) for k, v in out.items() if k in available}
    r, g, b = e.get("red", 0), e.get("green", 0), e.get("blue", 0)
    w, a, uv = e.get("white", 0), e.get("amber", 0), e.get("uv", 0)
    if "amber" not in available and a:
        r += a
        g += 0.45 * a
        a = 0
    if "white" not in available and w:
        r += w
        g += w
        b += w
        w = 0
    for k, v in (("red", r), ("green", g), ("blue", b), ("white", w), ("amber", a), ("uv", uv)):
        if k in available:
            out[k] = min(1.0, v)
    return out
