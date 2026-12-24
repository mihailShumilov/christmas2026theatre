"""Behringer X32 / Midas M32 по сети: уровень мейна и спектр анализатора (OSC, UDP 10023). Только стандартная библиотека.

Сам звук пульт по сети не отдаёт — только показания индикаторов, раз в 50 мс:
  /meters/2   49 float (little-endian): 16 шин, 6 матриц, MAIN L, MAIN R, MONO, дальше динамика. 1.0 = 0 dBFS.
  /meters/15  анализатор RTA: 100 полос 20 Гц – 18,7 кГц, int16 little-endian / 256 = дБ. Показывает то, что выбрано
              источником RTA на пульте (/-prefs/rta/source, 72 = Main L/R).
Подписка живёт 10 с, обновляем каждые 4 с. Описание протокола неофициальное (P.-G. Maillot), на пульте церкви не проверено.

На пульт ничего не пишем. Единственное исключение — rta_to_main() по явной просьбе оператора: меняет, что показывает
анализатор пульта; звук не трогает, close() возвращает как было.
"""
from __future__ import annotations

import math
import re
import socket
import struct
import subprocess
import threading
import time

PORT = 10023
RTA_SRC = "/-prefs/rta/source"
RTA_MAIN = 72
RENEW = 4.0                     # с, обновление подписки
SEARCH = 3.0                    # с, пауза между попытками найти пульт
SILENT = -90.0


def osc(addr, *args):
    """Сообщение OSC: строки и целые."""
    def s(x):
        b = x.encode() + b"\0"
        return b + b"\0" * (-len(b) % 4)
    out = s(addr)
    if args:
        out += s("," + "".join("s" if isinstance(a, str) else "i" for a in args))
        for a in args:
            out += s(a) if isinstance(a, str) else struct.pack(">i", a)
    return out


def parse(data):
    """→ (адрес, [аргументы])"""
    def s(p):
        e = data.index(b"\0", p)
        return data[p:e].decode("utf-8", "replace"), e + 4 - e % 4
    addr, p = s(0)
    if p >= len(data):
        return addr, []
    tags, p = s(p)
    out = []
    for t in tags[1:]:
        if t == "s":
            v, p = s(p)
        elif t in "if":
            v, p = struct.unpack_from(">" + t, data, p)[0], p + 4
        elif t == "b":
            n = struct.unpack_from(">i", data, p)[0]
            if n < 0 or p + 4 + n > len(data):
                raise ValueError("обрезанный blob")
            v, p = data[p + 4:p + 4 + n], p + 4 + n + (-n % 4)
        else:
            raise ValueError(f"тип {t}")
        out.append(v)
    return addr, out


def floats(blob):
    n = min(struct.unpack_from("<i", blob)[0], (len(blob) - 4) // 4)
    return struct.unpack_from(f"<{n}f", blob, 4)


def rta_bands(blob):
    n = min(struct.unpack_from("<i", blob)[0] * 2, (len(blob) - 4) // 2)
    return [v / 256 for v in struct.unpack_from(f"<{n}h", blob, 4)]


def local_nets():
    """[(свой IP, broadcast)] всех сетей компьютера."""
    nets = {}
    try:
        txt = subprocess.run(["ifconfig"], capture_output=True, text=True, timeout=3).stdout
        for ip, bc in re.findall(r"inet (?:addr:)?(\d+\.\d+\.\d+\.\d+).*?(?:broadcast |Bcast:)(\d+\.\d+\.\d+\.\d+)", txt):
            nets[ip] = bc
    except (OSError, subprocess.SubprocessError):
        pass
    if not nets:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            try:
                s.connect(("10.255.255.255", 1))        # ничего не отправляет, только выбирает сеть
                ip = s.getsockname()[0]
                nets[ip] = ip.rsplit(".", 1)[0] + ".255"
            except OSError:
                pass
    return [(a, b) for a, b in nets.items() if not a.startswith("127.")]


class X32:
    """Свой поток: ищет пульт, держит подписку, сам переподключается. on_level(t, дБ), on_rta(t, полосы, это_мейн)."""

    def __init__(self, ip=None, last_ip=None, on_level=None, on_rta=None, on_found=None, port=PORT):
        self.fixed_ip, self.port = ip, port
        self.guess = [i for i in (ip, last_ip) if i]
        self.on_level, self.on_rta, self.on_found = on_level, on_rta, on_found
        self.ip = None                 # пульт, который ответил
        self.info = ""                 # «имя, модель, прошивка»
        self.level = SILENT            # последний уровень мейна, дБ
        self.last_rx = -1e9            # когда пришёл уровень
        self.last_any = -1e9           # когда пульт вообще отвечал
        self.frames = 0
        self.rta_source = self.rta_old = None
        self.rta_rx = -1e9
        self.error = ""
        self._scan = []                # адреса, которые осталось опросить
        self._long = False             # форма запроса /meters (см. _subscribe)
        self._sub_at = self._search_at = -1e9
        self._sub_since = 0.0
        self._stop = threading.Event()
        self._new_sock()
        self._thread = threading.Thread(target=self._loop, name="x32", daemon=True)
        self._thread.start()

    def _new_sock(self):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        self.sock.bind(("", 0))
        self.sock.settimeout(0.1)

    # --- состояние -------------------------------------------------------------
    @property
    def alive(self):
        """Уровень мейна приходит."""
        return time.monotonic() - self.last_rx < 1.5

    @property
    def rta_is_main(self):
        return self.rta_source == RTA_MAIN and time.monotonic() - self.rta_rx < 1.5

    def status(self):
        if self.alive:
            return f"X32 {self.ip}"
        if self.ip and time.monotonic() - self.last_any < 5:
            return f"X32 {self.ip} отвечает, но уровней не шлёт"
        s = "НЕТ СВЯЗИ с X32, ищу" + (f" {self.fixed_ip}" if self.fixed_ip else "")
        return s + (f" ({self.error})" if self.error else "")

    # --- сеть --------------------------------------------------------------------
    def _send(self, ip, *msg, quiet=False):
        try:
            self.sock.sendto(osc(*msg), socket.MSG_DONTWAIT, (ip, self.port))     # не ждать: сеть не держит приём
        except OSError as e:
            if not quiet:
                self.error = e.strerror or str(e)

    def _search(self):
        """/xinfo — по известным адресам, broadcast и поимённо по своей /24 (broadcast в Wi-Fi часто режут)."""
        self.error, self._scan = "", []
        if self.fixed_ip:
            self._send(self.fixed_ip, "/xinfo")
            return
        for ip in self.guess:
            self._send(ip, "/xinfo")
        for me, bc in local_nets():
            self._send(bc, "/xinfo")
            base = me.rsplit(".", 1)[0]
            self._scan += [f"{base}.{n}" for n in range(1, 255) if f"{base}.{n}" != me]

    def _subscribe(self, now):
        """Два вида запроса: короткий и со всеми параметрами; если за 2 с уровни не пошли, пробуем другой."""
        if now - max(self.last_rx, self._sub_since) > 2:
            self._long, self._sub_since = not self._long, now
        extra = (0, 0, 1) if self._long else ()
        for m in ("/meters/2", "/meters/15"):
            self._send(self.ip, "/meters", m, *extra)
        self._send(self.ip, RTA_SRC)
        self._send(self.ip, "/xinfo")

    def _loop(self):
        while not self._stop.is_set():
            now = time.monotonic()
            try:
                lost = self.ip is None or now - max(self.last_any, self._sub_since) > 5
                if lost and now - self._search_at > SEARCH:
                    self._search_at = now
                    self._search()
                if self.ip and now - self._sub_at > (RENEW if self.alive else 1.0):
                    self._sub_at = now
                    self._subscribe(now)
                if not lost:
                    self._scan = []
                for ip in self._scan[:8]:              # понемногу, между приёмами: вся /24 за секунду
                    self._send(ip, "/xinfo", quiet=True)
                self._scan = self._scan[8:]
                self.sock.settimeout(0.02 if self._scan else 0.1)
                data, (ip, _) = self.sock.recvfrom(8192)
                self._handle(ip, *parse(data))
            except socket.timeout:
                pass
            except (ValueError, struct.error, IndexError):
                pass                                   # чужой или битый пакет
            except OSError as e:                       # сеть пропала / Mac проснулся
                self.error = e.strerror or str(e)
                if self._stop.wait(0.5):
                    break
                try:
                    self.sock.close()
                    self._new_sock()
                except OSError:
                    pass
            except Exception as e:                     # поток связи не должен умирать
                self.error = repr(e)
                self._stop.wait(0.1)

    def _handle(self, ip, addr, args):
        now = time.monotonic()
        if addr == "/xinfo" and len(args) >= 4:
            if self.ip != ip and (self.ip is None or now - self.last_any > 5):
                self.ip, self.info = ip, f"{args[1]}, {args[2]}, прошивка {args[3]}"
                self._sub_at, self._sub_since, self.rta_source = -1e9, now, None
                if self.on_found:
                    self.on_found(ip)
        if ip != self.ip:
            return
        self.last_any = now
        if addr == "/meters/2" and args:
            v = [x for x in floats(args[0])[22:25] if math.isfinite(x)]       # MAIN L, R, MONO
            if v:
                self.level = max(SILENT, 20 * math.log10(max(max(v), 1e-6)))
                self.last_rx = now
                self.frames += 1
                if self.on_level:
                    self.on_level(now, self.level)
        elif addr == "/meters/15" and args:
            self.rta_rx = now
            if self.on_rta:
                self.on_rta(now, rta_bands(args[0]), self.rta_source == RTA_MAIN)
        elif addr == RTA_SRC and args:
            self.rta_source = int(args[0])

    # --- анализатор пульта ---------------------------------------------------------
    def rta_to_main(self):
        """Показать на анализаторе пульта мейн. → текст для оператора."""
        if not self.alive or self.rta_source is None:
            return "пульт не ответил, что показывает анализатор — работаю по уровню"
        if self.rta_source == RTA_MAIN:
            return "анализатор и так на мейне"
        if self.rta_old is None:
            self.rta_old = self.rta_source
        self._send(self.ip, RTA_SRC, RTA_MAIN)
        self._send(self.ip, RTA_SRC)
        return "анализатор пульта → мейн; при выходе верну как было"

    def close(self):
        self._stop.set()
        self._thread.join(timeout=1)
        if self.rta_old is not None and self.ip and self.rta_source == RTA_MAIN:   # звукорежиссёр сам не переключил
            for _ in range(2):
                self._send(self.ip, RTA_SRC, self.rta_old)
        try:
            self.sock.close()
        except OSError:
            pass
