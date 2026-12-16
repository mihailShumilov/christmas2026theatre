"""Вывод DMX: DMXking ultraDMX MAX (протокол Enttec DMX USB Pro) и "сухой" режим без адаптера.

ultraDMX MAX совместим с Enttec DMX USB Pro: кадр отправляется пакетом
    0x7E, label=6, len_lsb, len_msb, [start code 0x00 + до 512 байт], 0xE7
На macOS адаптер виден как /dev/cu.usbmodem*** (драйвер не нужен), на Windows — COMx,
на Linux — /dev/ttyACM0.
"""
from __future__ import annotations

import sys
import time
from typing import Optional

DMX_SIZE = 512


class Driver:
    """Базовый интерфейс: send(frame) получает bytes/bytearray длиной 512."""

    def send(self, frame: bytes) -> None:  # pragma: no cover - interface
        raise NotImplementedError

    def close(self) -> None:
        pass


class EnttecProDriver(Driver):
    START = 0x7E
    END = 0xE7
    LABEL_SEND_DMX = 6

    def __init__(self, port: str):
        try:
            import serial  # pyserial
        except ImportError as e:  # pragma: no cover
            raise SystemExit("Не установлен pyserial: pip install pyserial") from e
        # Скорость для USB CDC не важна, но некоторые прошивки её проверяют.
        self.ser = serial.Serial(port, baudrate=115200, timeout=1, write_timeout=1)
        self.port = port

    def send(self, frame: bytes) -> None:
        payload = b"\x00" + bytes(frame[:DMX_SIZE])
        n = len(payload)
        packet = bytes([self.START, self.LABEL_SEND_DMX, n & 0xFF, (n >> 8) & 0xFF]) + payload + bytes([self.END])
        self.ser.write(packet)

    def close(self) -> None:
        try:
            self.ser.close()
        except Exception:
            pass


class DryRunDriver(Driver):
    """Без адаптера: печатает изменившиеся каналы (не чаще, чем раз в interval секунд)."""

    def __init__(self, interval: float = 0.5, stream=None, quiet: bool = False):
        self.interval = interval
        self.last = bytes(DMX_SIZE)
        self.last_print = 0.0
        self.stream = stream or sys.stdout
        self.quiet = quiet
        self.frames = 0
        self.current = bytes(DMX_SIZE)

    def send(self, frame: bytes) -> None:
        self.frames += 1
        self.current = bytes(frame)
        if self.quiet:
            return
        now = time.monotonic()
        if now - self.last_print < self.interval or frame == self.last:
            return
        changed = [f"{i + 1}={frame[i]}" for i in range(DMX_SIZE) if frame[i] != self.last[i]]
        self.last = bytes(frame)
        self.last_print = now
        print(f"[DMX] {len(changed)} изм.: " + " ".join(changed[:40]) + (" …" if len(changed) > 40 else ""),
              file=self.stream)


def list_ports() -> list:
    try:
        from serial.tools import list_ports as lp
    except ImportError:  # pragma: no cover
        return []
    return list(lp.comports())


def find_port() -> Optional[str]:
    """Ищет адаптер DMXking / Enttec среди последовательных портов."""
    candidates = []
    for p in list_ports():
        text = " ".join(str(x) for x in (p.device, p.description, p.manufacturer, p.product) if x).lower()
        score = 0
        if "dmxking" in text or "ultradmx" in text:
            score += 10
        if "dmx" in text or "enttec" in text:
            score += 5
        if "usbmodem" in text or "ttyacm" in text or "usbserial" in text:
            score += 1
        if score:
            candidates.append((score, p.device))
    if not candidates:
        return None
    candidates.sort(reverse=True)
    return candidates[0][1]


def open_driver(port: Optional[str] = None, dry_run: bool = False) -> Driver:
    if dry_run:
        return DryRunDriver()
    port = port or find_port()
    if not port:
        raise SystemExit(
            "Адаптер DMX не найден. Подключите ultraDMX MAX и выполните `python -m dmxlight ports`,\n"
            "затем укажите порт: --port /dev/cu.usbmodemXXXX (или запустите с --dry-run)."
        )
    return EnttecProDriver(port)
