"""Рождественская постановка 2026 — свет по часам фонограммы (по ТЗ звукового проекта).

Фонограмма идёт mp3 с другого устройства, поэтому у программы свои часы «времени спектакля».
Оператор запускает их одновременно с mp3 (start), по ходу может подстроить (+0.5, =Q18).
Время сигналов — из таймлайна звукового проекта (t=0 = начало mp3, см. mp3_offset в rig_map.yaml).

Список сигналов: light/cues.draft.yaml репозитория постановки (ТЗ v2, без правок) — путь в rig_map.yaml → files.
Видео-слой: light/video-pulses.yaml: пока идёт клип, контровой (PAR у стены)
    светит в цвете видео и пульсирует на ударных словах.
Концы реплик «по реальному звуку»: shows/christmas_tc/data/line_ends.csv (пересчёт: python shows/christmas_tc.py build).
Как группы ТЗ ложатся на наши приборы: shows/christmas_tc/rig_map.yaml.
Позиции луча: shows/christmas_tc/positions.yaml (наводятся командой aim).

Запуск спектакля:
    python -m dmxlight run shows/christmas_tc.py            (с адаптером)
    python -m dmxlight run shows/christmas_tc.py --dry-run  (без адаптера)
Проверка и печать без света:
    python shows/christmas_tc.py check        — привязки → время, предупреждения
    python shows/christmas_tc.py sheet        — карточка сигналов (docs/christmas_tc_sheet.md)
    python shows/christmas_tc.py at 21:05     — что горит в этот момент
    python shows/christmas_tc.py build        — пересчитать концы реплик и громкость голоса (эквалайзер) по stems/lines

Команды в шоу (набрать и Enter):
  Часы фонограммы (основной режим):
    start        часы пошли с начала — одновременно с Play на mp3
    start 3      отсчёт 3-2-1, на «ПУСК» нажать Play на mp3
    p            пауза / продолжить (если mp3 поставили на паузу) — свет держится
    +0.5 / -1    подвинуть часы вперёд / назад на столько секунд
    =Q18 или Q18 «сигнал Q18 ровно сейчас»: часы встают на время Q18 (подстройка по слуху)
    =21:05       ПЕРЕЙТИ К ВРЕМЕНИ mp3 (мм:сс, мм:сс.с, ч:мм:сс; можно без «=»: 21:05).
                 Свет сразу встаёт как в этой точке (все сигналы до неё, видео, эффекты) и идёт дальше.
                 Работает из любого режима (из ручного — переходит на часы). Часы стояли — p пустить.
    t 21:05      то же; t 1265.5 — в секундах от начала mp3
    Enter        показать: время, текущий и следующий сигнал
  Запасной ручной режим:
    man          ручной режим: Enter = GO (следующий сигнал), b = назад, Q18 = перейти
    clock        вернуться к часам (с текущего сигнала)
    tc           таймкод MTC из Logic (если когда-нибудь понадобится)
  Синхронизация с LumenStage (видео на другом компьютере, OSC по UDP, порт в rig_map.yaml → lumenstage):
    lumen        свет идёт за временем видео LumenStage: play — идёт, пауза/перемотка — то же самое,
                 stop или нет связи — текущий свет держится. Вернуться к своим часам: clock
    +0.1 / -0.1  в режиме lumen — подвинуть свет относительно видео (подстройка на слух), lumen 0 — сброс
    lw           строка состояния LumenStage раз в секунду выкл/вкл (связь, состояние, время, расхождение, что горит)
  Наводка/проверка поверх шоу:
    full cob3    прибор (или группа: cobs, fpars, pars, bars, heads) на 100 % белым поверх шоу; ещё раз full cob3 — как было;
                 full — список; full off — снять все. Головы остаются там, куда смотрят. BLACKOUT гасит и их.
  Всегда:
    h            HOLD: заморозить свет (ещё раз — отпустить, переход 2 с)
    pre / bows / gifts   ручные сигналы (предпоказ, поклон, подарки)
    song         ПЕСНИ под плейбек: song — список; song praise / song earth — свет песни с этого момента
                 (song praise 1:20 — с 1:20; song off — стоп). В режиме lumen песня включается сама по имени файла
    general      ОБЩАЯ сцена: ровный свет под камеру поверх всего (ещё раз / general off — назад; general 90 — яркость)
    welcome      ВСТРЕЧА: свет и лучи по залу, пока зал заполняется; сама уходит в начало по start / play в LumenStage
                 (welcome off; welcome 80 — яркость 80 %; welcome x1.5 — лучи быстрее;
                 welcome gobo — следующее гобо K200 / welcome gobo 60; welcome rot 90 — вращение гобо, 0 — стоп)
    sermon       ПРОПОВЕДЬ: из текущего света плавно в свет для речи, дальше клавиши без Enter: 1 речь, 2 приглушить,
                 3 луч, 4 возврат света вручную ↑/↓ (все клавиши покажет сама); q q — плавно назад к свету шоу.
                 Пока идёт проповедь, часы шоу и LumenStage свет не меняют
    live         ЖИВАЯ МУЗЫКА: свет сам идёт за мейном Behringer X32 (по сети, пульт ищет сам; live 192.168.1.50 — адрес
                 вручную). Из текущего света плавно; клавиши без Enter: a автомат, 0–3 настроение самому, c цвета,
                 q q — плавно назад к свету шоу. Часы шоу и LumenStage в это время свет не меняют
    kgobo        гобо K200 для переезда «окон»: kgobo — следующее (на K_NARR поверх шоу), kgobo 60 — точно,
                 kgobo f — следующее фиксированное, kgobo f60 — точно, kgobo focus 160 / kgobo zoom 200, kgobo rot 200 — вращение, kgobo prism — призма вкл/выкл, kgobo off — выкл (→ local.yaml)
    glide        «окна» сц.2 и сц.9: луч K200 переезжает горящим от человека к человеку (вкл/выкл); glide 80 — яркость в дороге
    nwheel       цвет луча Mini Spot на Оповідаче: nwheel — следующий цвет колеса, nwheel 56 — точно,
                 nwheel off — выкл проверки (значение сохраняется в shows/christmas_tc/local.yaml)
    alarm        ТРЕВОГА: всё белое, игнорировать таймкод (ещё раз — отмена)
    bo           BLACKOUT (ещё раз — вернуть)
    m 80         grand master 80 %
    fx           эффекты (мерцание, волны, вспышки) выкл/вкл — shows/christmas_tc/effects.yaml
    pulse        пульсы видео-слоя выкл/вкл (выкл — контровой держит base)
    pg 120       сила пульсов 0–150 %
    s            уровни групп сейчас
    aim SOURCE   навести луч (позиции из positions.yaml), сохранить; aim P_IRYNA — голова в зал (когда будет)
                 aim STAR.7 — точка только для сцены 7 (без номера — общая для всех сцен)
    fog          дым выкл/вкл;  fog 3 — дым вручную на 3 с; fog 5 100 — 5 с на уровне DMX 100 (расписание — rig_map.yaml → fog)
    calib        пройти ВСЕ точки по порядку спектакля (свет как в сцене, Enter — сохранить, b — назад, n — пропуск,
                 q — стоп); calib P_ — только люди в зале. У K200 ещё z/x зум, i/o ирис, f/g фокус
    list         список сигналов
    q            выход
"""
from __future__ import annotations

import bisect
import csv
import datetime as _dt
import json
import math
import os
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(HERE, "christmas_tc")
sys.path.insert(0, os.path.dirname(HERE))

import yaml  # noqa: E402

from dmxlight.timecode import MtcClock, parse_tc  # noqa: E402
from dmxlight.lumenstage import LumenClock  # noqa: E402
from dmxlight.rig import empty_state, merge_state  # noqa: E402

OPTICS = ("zoom", "iris", "focus")      # K200: сохраняются в точке вместе с pan/tilt (calib)
OPTICS_DEFAULT = {"zoom": 128, "iris": 0, "focus": 128}
SPOT_POSITIONS = ["P_IRYNA", "P_VERONIKA", "P_MAKSYM", "P_ROMAN", "P_VITA", "P_OLIA", "P_SERHIY", "P_NAZAR"]


def _load(name):
    with open(os.path.join(DIR, name), encoding="utf-8") as f:
        return yaml.safe_load(f)


def _save_local(section, values):
    """Подобранное на месте (nwheel, kgobo) → shows/christmas_tc/local.yaml, с сохранением остального."""
    lp = os.path.join(DIR, "local.yaml")
    loc = {}
    if os.path.exists(lp):
        with open(lp, encoding="utf-8") as f:
            loc = yaml.safe_load(f) or {}
    loc.setdefault(section, {}).update(values)
    with open(lp, "w", encoding="utf-8") as f:
        f.write("# подобрано на месте (команды nwheel, kgobo); перекрывает rig_map.yaml\n")
        yaml.safe_dump(loc, f, allow_unicode=True)


def _pick(spec, default):
    """Путь из rig_map files: строка или список — берётся первый существующий файл.
    Так один rig_map работает и в репо (light/*.yaml), и в отдельной папке (копии рядом)."""
    cands = spec if isinstance(spec, list) else [spec or default]
    for c in cands:
        if os.path.exists(os.path.join(DIR, c)):
            return c
    return cands[-1]


def scurve(x: float) -> float:
    x = 0.0 if x <= 0 else 1.0 if x >= 1 else x
    return x * x * (3 - 2 * x)


def fmt(t):
    if t is None:
        return "  —  "
    sign = "-" if t < 0 else ""
    t = abs(t)
    return f"{sign}{int(t // 60):02d}:{t % 60:04.1f}"


def parse_time(s: str) -> float:
    """'21:05' | '21:05.5' | '1:02:03' | '1265.5' → секунды."""
    parts = [float(x) for x in s.strip().replace(",", ".").split(":")]
    t = 0.0
    for x in parts:
        t = t * 60 + x
    return t


# =============================== ДАННЫЕ =======================================

class Show:
    def __init__(self):
        self.map = _load("rig_map.yaml")
        lp = os.path.join(DIR, "local.yaml")      # 24.12: подобрано на месте командой nwheel (beam_slots)
        if os.path.exists(lp):
            loc = _load("local.yaml") or {}
            self.map.setdefault("beam_slots", {}).update(loc.get("beam_slots") or {})
            self.map.setdefault("glide", {}).update(loc.get("glide") or {})
        self.pos = _load("positions.yaml")
        raw = _load(_pick(self.map.get("files", {}).get("cues"), "cues.yaml"))
        self.cues_raw = self._rename(raw["cues"]) + [dict(c) for c in (self.map.get("extra_cues") or [])]
        # 24.12: перепривязка сигнала ТЗ к звуку (файл ТЗ не правим): set_at: {Q51: {end: 180, off: -1.1, fade: 0.4}}
        for cid, ov in (self.map.get("set_at") or {}).items():
            hit = [c for c in self.cues_raw if str(c.get("id")) == str(cid)]
            if not hit:
                self.errors_pre = getattr(self, "errors_pre", []) + [f"set_at: нет сигнала {cid}"]
            for c in hit:
                ov = dict(ov)
                if "fade" in ov:
                    c["fade"] = ov.pop("fade")
                c["at"] = ov
        self.pos = {sec: {self._rename(k): v for k, v in (d or {}).items()} for sec, d in (self.pos or {}).items()}
        self.zero = parse_tc(self.map["data"].get("timeline_zero", "01:00:00:00"), self.map["data"].get("fps", 25))
        self.palettes = {k: {"red": v[0] / 255, "green": v[1] / 255, "blue": v[2] / 255, "white": v[3] / 255}
                         for k, v in self.map["palettes"].items()}
        self.warnings, self.errors = [], list(getattr(self, "errors_pre", []))
        self.source = self._load_timeline()
        self.cues = self._resolve()
        self.manual = {c["id"]: c for c in self.cues if c["time"] is None}
        self.timed = [c for c in self.cues if c["time"] is not None]
        # дым: [сигнал, сдвиг, длительность, (уровень DMX), (разгон с)] → (t0, t1, сигнал, уровень, разгон)
        # 22.12 (Michael): у машины плавный старт — с fog.start (80) уровень растёт до пика за «разгон» секунд
        self.fog_spans = []
        byid = {c["id"]: c["time"] for c in self.timed}
        fcfg = self.map.get("fog") or {}
        for b in fcfg.get("bursts") or []:
            cid, off, dur = b[0], b[1], b[2]
            if isinstance(cid, dict):               # 24.12: привязка к реплике {end: 148} / {start: 150}
                try:
                    base = self.anchor_time(cid)
                except KeyError as e:
                    self.errors.append(f"fog: привязка {cid}: {e}")
                    continue
                cid = "L" + str(cid.get("end", cid.get("start", "?"))) + (".end" if "end" in cid else "")
            elif str(cid) not in byid:
                self.errors.append(f"fog: нет сигнала {cid}")
                continue
            else:
                base = byid[str(cid)]
            peak = int(b[3]) if len(b) > 3 else int(fcfg.get("value", 255))
            ramp = float(b[4]) if len(b) > 4 else float(fcfg.get("ramp", 1.5))
            t0 = base + float(off)
            self.fog_spans.append((t0, t0 + float(dur), str(cid), peak, ramp))
        self.times = [c["time"] for c in self.timed]
        # диапазоны по сигналам: [от, до) — до = время сигнала «до» (или конец спектакля)
        def _rng(a, b):
            ta = byid.get(str(a))
            tb = byid.get(str(b), 1e9) if b is not None else 1e9
            if ta is None:
                self.errors.append(f"rig_map: нет сигнала {a}")
                return None
            return ta, tb
        self._nd_skip = [r for r in (_rng(*x) for x in (self.map.get("narr_dim") or {}).get("skip") or []) if r]
        self.glides = []          # 26.12: «окна» подряд — K200 переезжает горящим облаком кружков (rig_map glide)
        self._vscale = []
        split = self.map.get("split", {})
        for item in (self.map.get("video_scale") or []):
            a, b, d = item[:3]
            r = _rng(a, b)
            if r:
                dd = {}
                for g, v in d.items():
                    for gg in split.get(g, [g]):
                        dd[gg] = v
                self._vscale.append((r[0], r[1], dd, float(item[3]) if len(item) > 3 else 0.0))
        self.pulse_gain, self.pulses_on = float(self.map.get("video", {}).get("gain", 1.0)), True
        self._compile()
        self.glides = build_glides(self)
        self.video = Video(self)
        self.effects = Effects(self)

    def _rename(self, x):
        """Имена из актуального сценария/фонограммы поверх ТЗ (rig_map rename): точки P_SOFIA → P_VERONIKA,
        в заметках «Софію» → «Вероніку». Файл ТЗ не правим."""
        import re
        rn = self.map.get("rename") or {}
        if isinstance(x, dict):
            return {k: self._rename(v) for k, v in x.items()}
        if isinstance(x, list):
            return [self._rename(v) for v in x]
        if isinstance(x, str):
            for a, b in (rn.get("points") or {}).items():
                x = re.sub(rf"\b{a}\b", b, x)
            for a, b in (rn.get("words") or {}).items():
                x = re.sub(rf"(?<![\w']){a}(?![\w'])", b, x)
        return x

    # --- таймлайн звукового проекта -----------------------------------------
    def _load_timeline(self):
        self.lines, self.fx = {}, {}
        tl_paths = [os.path.expanduser(self.map["data"]["timeline"]), os.path.join(DIR, "data", "timeline.csv")]
        fx_paths = [os.path.expanduser(self.map["data"]["fx"]), os.path.join(DIR, "data", "fx2.json")]
        src = None
        for p in tl_paths:
            if os.path.exists(p):
                with open(p, encoding="utf-8") as f:
                    for row in csv.DictReader(f):
                        n = int(row["n"])
                        st, sl = float(row["start"]), float(row["slot"])
                        self.lines[n] = {"start": st, "end": st + sl, "speaker": row["speaker"].strip()}
                src = p
                break
        for p in fx_paths:
            if os.path.exists(p):
                with open(p, encoding="utf-8") as f:
                    for item in json.load(f)["sfx"]:
                        self.fx[item["id"]] = item["t"]
                break
        self.music = {}
        for p in [os.path.expanduser(self.map["data"].get("music", "")), os.path.join(DIR, "data", "fx.json")]:
            if p and os.path.isfile(p):
                with open(p, encoding="utf-8") as f:
                    for item in json.load(f).get("music", []):
                        self.music[item["id"]] = item["t"]
                break
        if src is None:
            self.warnings.append("timeline.csv не найден — время берётся из approx_time в cues.yaml")
        else:
            self._load_line_ends()
        return src

    def _load_line_ends(self):
        """ТЗ v2: «конец реплики» = конец реального звука (файл stems/lines, хвост тише −45 dBFS).
        Посчитано заранее в data/line_ends.csv (build). Если строка не от этого таймлайна — конец по slot."""
        for ln in self.lines.values():
            ln["slot_end"] = ln["end"]
        path = os.path.join(DIR, "data", "line_ends.csv")
        if not os.path.exists(path):
            self.warnings.append("нет data/line_ends.csv — концы реплик по slot (неточно); python shows/christmas_tc.py build")
            return
        stale = []
        with open(path, encoding="utf-8") as f:
            for row in csv.DictReader(f):
                n = int(row["n"])
                if n not in self.lines:
                    continue
                if abs(float(row["start"]) - self.lines[n]["start"]) > 0.01:
                    stale.append(n)
                    continue
                self.lines[n]["end"] = float(row["end_real"])
        if stale:
            self.warnings.append(f"line_ends.csv от другого таймлайна для реплик {stale[:8]}… — концы по slot; "
                                 "запустите: python shows/christmas_tc.py build")

    def _ref_time(self, t):
        if isinstance(t, dict):
            if "before" in t:
                return self.lines[t["before"]]["start"] + t.get("off", 0)
            return self.lines[t["after"]]["end"] + t.get("off", 0)
        return float(t)

    def anchor_time(self, at):
        """Привязка {t|start|end|sfx|music, off} → секунды (KeyError, если не найдена)."""
        off = float(at.get("off", 0) or 0)
        if "t" in at:
            return float(at["t"])
        if not self.lines:
            raise KeyError("нет таймлайна")
        if "start" in at:
            return self.lines[int(at["start"])]["start"] + off
        if "end" in at:
            return self.lines[int(at["end"])]["end"] + off
        if "sfx" in at:
            return self._fx_time(at["sfx"]) + off
        if "music" in at:
            return self._ref_time(self.music[at["music"]]) + off
        raise KeyError(f"непонятная привязка {at}")

    def _fx_time(self, sid):
        return self._ref_time(self.fx[sid])

    def _resolve(self):
        out = []
        for c in self.cues_raw:
            at, t = c["at"], None
            if at != "manual":
                try:
                    if not self.lines and "t" not in at:
                        raise KeyError("нет таймлайна")
                    t = self.anchor_time(at)
                except KeyError as e:
                    if c.get("approx_time") is None:
                        self.errors.append(f"{c['id']}: не могу найти время ({e})")
                        continue
                    t = float(c["approx_time"])
                    if self.lines:
                        self.warnings.append(f"{c['id']}: привязка {at} не найдена ({e}), беру approx_time")
                if c.get("approx_time") is not None and abs(t - float(c["approx_time"])) > 0.25:
                    self.warnings.append(f"{c['id']}: время {fmt(t)} ≠ черновику {fmt(c['approx_time'])} "
                                         "(таймлайн изменился?)")
            state = dict(c.get("state") or {})
            for g, v in ((self.map.get("add_state") or {}).get(str(c["id"])) or {}).items():
                state.setdefault(g, v)          # добавки из rig_map (ТЗ-файл не правим)
            for g, v in ((self.map.get("set_state") or {}).get(str(c["id"])) or {}).items():
                if v is None:                   # правки по прогону (rig_map set_state): null — убрать группу
                    state.pop(g, None)
                else:
                    state[g] = v
            out.append({"id": str(c["id"]), "scene": str(c.get("scene", "")), "time": t,
                        "fade": float(c.get("fade") or 0), "state": state,
                        "note": c.get("note", ""), "at": at})
        self.scene_of = {c["id"]: c["scene"] for c in out}
        timed = sorted([c for c in out if c["time"] is not None], key=lambda c: c["time"])
        for a, b in zip(timed, timed[1:]):
            if b["time"] - a["time"] < 0.5:
                self.warnings.append(f"{a['id']} и {b['id']} ближе 0,5 с ({fmt(a['time'])})")
        return timed + [c for c in out if c["time"] is None]

    def head_narr_windows(self):
        """Окна, когда K200 — второй луч на Оповідача: голова в зал свободна (SPOT = 0) за 2,5 с до и после реплики.
        Michael 19.12: «на оповідача можно давать два луча (если они не заняты)»."""
        if getattr(self, "_hnw", None) is None:
            self._hnw = []
            if (self.map.get("narr_follow") or {}).get("head", True):
                allw = ([(a, b, ns, False) for a, b, ns in getattr(self, "narr_windows", [])]
                        + [(a, b, ns, True) for a, b, ns in getattr(self, "narr_head_only", [])])
                for a, b, ns, only in sorted(allw):
                    ts = [a - 2.5 + k * 0.25 for k in range(int((b - a + 5.0) / 0.25) + 1)]
                    if all(self.state(t).get("SPOT", (0.0,))[0] <= 0.001 for t in ts):
                        self._hnw.append((a, b, ns, only))
        return self._hnw

    # --- позиции по сценам -----------------------------------------------------
    def _scene_pos(self, cid, name):
        """Точка луча/головы с номером сцены: STAR в сцене 7 → 'STAR.7'. Своя точка для сцены
        (aim/calib сохраняют STAR.7) важнее общей STAR; нет своей — берётся общая."""
        sc = getattr(self, "scene_of", {}).get(str(cid), "")
        return f"{name}.{sc}" if sc else name

    def P(self, sect, key, default=None):
        """[pan, tilt] точки: сначала своя для сцены (STAR.7), потом общая (STAR)."""
        v = self._pos_raw(sect, key)
        return list(v[:2]) if v is not None else default

    def _pos_raw(self, sect, key):
        d = self.pos.get(sect, {}) or {}
        if d.get(key) is not None:
            return d[key]
        base = str(key).split(".")[0]
        return d.get(base)

    def optics(self, sect, key):
        """Зум/ирис/фокус головы для точки: [pan, tilt, zoom, iris, focus] → {zoom, iris, focus}; нет — {}."""
        v = self._pos_raw(sect, key)
        return dict(zip(OPTICS, v[2:5])) if v is not None and len(v) >= 5 else {}

    def aim_points(self):
        """Все точки луча и головы в порядке спектакля: (раздел, точка, первый сигнал)."""
        seen, out = set(), []
        for c in self.timed:
            for g, v in c["state"].items():
                if g in ("BEAM", "SPOT") and "@" in str(v):
                    key = self._scene_pos(c["id"], str(v).split("@")[1].split()[0])
                    if key not in seen:
                        seen.add(key)
                        out.append(("spot" if g == "SPOT" else "beam", key, c))
        out.insert(0, ("spot", "K_NARR", None))     # Оповідач стоит на одном месте — по одной точке на голову
        out.insert(0, ("beam", "NARR", None))
        return out

    # --- разбор значений ------------------------------------------------------
    def parse_value(self, cid, group, v):
        """'75 WARM @ANGEL_L' | '0' | 'BUMP 40 hold 1.5 out 1.5' | 'ON' -> dict"""
        s = str(v).strip()
        if s.lower() in ("on", "off"):
            return {"level": 1.0 if s.lower() == "on" else 0.0, "switch": True}
        toks = s.split()
        if toks[0].upper() == "BUMP":
            d = {"bump": float(toks[1]) / 100, "hold": 1.5, "out": 1.5}
            rest = []
            for tok in toks[2:]:
                if tok.startswith("@"):
                    d["pos"] = self._scene_pos(cid, tok[1:])
                else:
                    rest.append(tok)
            for k, val in zip(rest[0::2], rest[1::2]):
                d[k] = float(val)
            return d
        d = {"level": float(toks[0]) / 100}
        for tok in toks[1:]:
            if tok.startswith("@"):
                if (tok[1:] not in self.pos["beam"] and tok[1:] not in self.pos.get("spot", {})
                        and not tok[1:].startswith("K_")):
                    self.errors.append(f"{cid}: нет позиции {tok} (positions.yaml)")
                d["pos"] = self._scene_pos(cid, tok[1:])
            else:
                if tok not in self.palettes:
                    self.errors.append(f"{cid} {group}: нет палитры {tok}")
                d["color"] = tok
        return d

    # --- компиляция в дорожки ------------------------------------------------
    def _cut_faint(self):
        """20.12 (Michael): «тускло работают приборы, которые не должны подсвечивать эту часть». Если одна сторона
        играет (фронт ≥ sides.min), а другая еле светится (< min) — та гасится в 0 тем же сигналом."""
        sides = self.map.get("sides") or {}
        if not sides.get("cut_faint"):
            return
        mn, hist = float(sides.get("min", 0.25)), sides.get("hist", [])
        tgt = {}
        for c in self.timed:
            for g, v in c["state"].items():
                if g in ["ROOM"] + hist:
                    d = self.parse_value(c["id"], g, v)
                    if "level" in d:
                        tgt[g] = d["level"]
            h = max([tgt.get(g, 0.0) for g in hist] or [0.0])
            r = tgt.get("ROOM", 0.0)
            if h >= mn and 0 < r < mn:
                c["state"]["ROOM"] = "0"
                tgt["ROOM"] = 0.0
            if r >= mn and 0 < h < mn:
                for g in hist:
                    if tgt.get(g, 0.0) > 0:
                        c["state"][g] = "0"
                        tgt[g] = 0.0

    def _compile(self):
        """Каждая группа -> список событий (t, level, color, fade). Плюс BUMP, луч, NARR_FOLLOW."""
        self._cut_faint()
        split = self.map.get("split", {})
        ro = self.map.get("room_only")
        known = (set(self.map["groups"]) | set(self.map["no_fixture"]) | set(split)
                 | {"BEAM", "SPOT", "NARR_FOLLOW"})
        self.tracks, self.bumps, self.beam_ev, self.follow_ev, self.hints = {}, [], [], [], []
        self.spot_ev = []
        self.room_only_cues = []
        tgt, split_base = {}, {}
        sides = self.map.get("sides") or {}
        side_min = float(sides.get("min", 0.0))
        hist_groups = sides.get("hist", [])
        for c in self.timed:
            for g, v in c["state"].items():
                if g in known and g != "NARR_FOLLOW":
                    d = self.parse_value(c["id"], g, v)
                    if "level" in d:
                        tgt[g] = d["level"]
            room_only = bool(ro) and tgt.get("ROOM", 0) >= ro["room_min"] and all(
                tgt.get(x, 0) <= ro["stage_max"] for x in ro["stage"])
            if room_only:
                self.room_only_cues.append(c["id"])
                # то, что сигнал не упомянул, на остальной сцене тоже гасим
                for g, (room_g, rest_g) in split.items():
                    if g not in c["state"] and self.tracks.get(rest_g) and self.tracks[rest_g][-1][1] > 0:
                        self.tracks[rest_g].append([c["time"], 0.0, None, c["fade"], c["id"]])
            # BACK/WALL: на стороне кімнати не ярче самой кімнати; на другой стороне — 0, если играет только кімната
            # 20.12 (Michael): контровой и бар горят только на той стороне, где играют. Сторона «играет»,
            # если её фронт ≥ sides.min; уровень не выше фронта этой стороны.
            hist = max([tgt.get(x, 0.0) for x in hist_groups] or [1.0])
            hist_cap = hist if hist >= side_min else 0.0
            room_cap = tgt.get("ROOM", 0.0) if tgt.get("ROOM", 0.0) >= side_min else 0.0
            for g, (room_g, rest_g) in split.items():
                d = None
                if g in c["state"]:
                    d = self.parse_value(c["id"], g, c["state"][g])
                    if "bump" in d:
                        d = None
                if d is not None:
                    split_base[g] = d["level"]
                if d is not None or any(x in c["state"] for x in hist_groups):
                    lvl = 0.0 if room_only else min(split_base.get(g, 0.0), hist_cap)
                    rest_tr = self.tracks.setdefault(rest_g, [])
                    if d is not None or not rest_tr or abs(rest_tr[-1][1] - lvl) > 0.001:
                        rest_tr.append([c["time"], lvl, d.get("color") if d else None, c["fade"], c["id"]])
                if d is not None or "ROOM" in c["state"]:
                    lvl = min(split_base.get(g, 0.0), room_cap)
                    room_tr = self.tracks.setdefault(room_g, [])
                    if d is not None or not room_tr or abs(room_tr[-1][1] - lvl) > 0.001:
                        room_tr.append([c["time"], lvl, d.get("color") if d else None, c["fade"], c["id"]])
            for g, v in c["state"].items():
                if g in split:
                    continue
                if g not in known:
                    self.errors.append(f"{c['id']}: неизвестная группа {g}")
                    continue
                if g == "NARR_FOLLOW":
                    self.follow_ev.append((c["time"], str(v).lower() == "on"))
                    continue
                d = self.parse_value(c["id"], g, v)
                if "bump" in d:
                    self.bumps.append((g, c["time"], c["fade"], d))
                    if g == "SPOT":
                        self.spot_ev.append((c["time"], d["bump"], c["fade"], d.get("pos"), c["id"], d))
                    continue
                if g == "SPOT":
                    self.spot_ev.append((c["time"], d["level"], c["fade"], d.get("pos"), c["id"], None))
                    d.setdefault("color", self.map["spot_head"]["color"])
                if g == "BEAM":
                    self.beam_ev.append((c["time"], d, c["fade"], c["id"]))
                    continue
                if g in self.map["no_fixture"]:
                    self.hints.append((c["time"], g, d["level"], c["id"]))
                    continue
                lvl, col = d["level"], d.get("color")
                if g == "NARR":   # Оповідач: свой уровень и цвет из rig_map (narr_follow.base / color)
                    nf = self.map["narr_follow"]
                    lvl = min(lvl, nf.get("base", lvl))
                    col = nf.get("color", col)
                self.tracks.setdefault(g, []).append([c["time"], lvl, col, c["fade"], c["id"]])
        self._narr_beam()
        self._beam_dark_moves()
        # готовим дорожки: стартовые значения, цвет «как был», проверка наложения фейдов
        self.prepared = {}
        for g, evs in self.tracks.items():
            evs.sort(key=lambda e: e[0])
            prev_color = self.map["cross_color"] if g == "CROSS" else "WARM"
            if g == "SPOT":
                prev_color = self.map["spot_head"]["color"]
            lst, lvl0, col0 = [], 0.0, self.palettes[prev_color]
            for i, (t, lvl, color, fade, cid) in enumerate(evs):
                if lst:
                    lvl0, col0 = self._eval_ev(lst[-1], t)
                    pt, pf = lst[-1]["t"], lst[-1]["fade"]
                    if pt + pf > t + 0.05:
                        self.warnings.append(f"{cid} {g}: фейд предыдущего сигнала ({lst[-1]['id']}) не успел закончиться")
                if g == "CROSS":
                    color = self.map["cross_color"]
                col1 = self.palettes[color] if color else (lst[-1]["c1"] if lst else col0)
                lst.append({"t": t, "fade": fade, "l0": lvl0, "l1": lvl, "c0": col0, "c1": col1, "id": cid})
            self.prepared[g] = lst
        self.follow_ev.sort()
        self._spot_plan()
        self.narr_lines = [(ln["start"], ln["end"]) for n, ln in sorted(self.lines.items())
                           if ln["speaker"] == self.map["narr_follow"]["speaker"]]
        # моменты, когда сигнал выключает следование (и его фейд) — для мягкого ухода из narr_dim
        self._follow_off, prev = [], False
        for ft, on in self.follow_ev:
            if prev and not on:
                fade = next((float(c.get("fade") or 0) for c in self.timed if abs(c["time"] - ft) < 1e-6), 0.0)
                self._follow_off.append((ft, max(fade, 0.5)))
            prev = on

    def _spot_plan(self):
        """Голова в зал (SPOT): когда горит и где стоит. Переезд — только в темноте, сразу после того,
        как луч погас (предустановка). check: хватает ли темноты на переезд (угол / скорость + 0,3 с)."""
        cfg = self.map["spot_head"]
        lit, cur = [], None            # [начало, конец, позиция, сигнал]
        for t, lvl, fade, pos, cid, bump in sorted(self.spot_ev, key=lambda e: e[0]):
            if bump is not None:
                lit.append([t, t + fade + bump["hold"] + bump["out"], pos or (lit[-1][2] if lit else None), cid])
                continue
            if lvl > 0:
                if cur is not None and pos and pos != cur[2]:
                    self.warnings.append(f"{cid}: SPOT переезжает горящим ({cur[2]} → {pos})")
                if cur is None:
                    cur = [t, None, pos or (lit[-1][2] if lit else None), cid]
            elif cur is not None:
                cur[1] = t + fade
                lit.append(cur)
                cur = None
        if cur is not None:
            cur[1] = 1e9
            lit.append(cur)
        lit.sort(key=lambda x: x[0])
        self.spot_lit = lit
        self.spot_pos = []             # (t, позиция)
        self.spot_moves = []           # (сигнал, темнота с, нужно с)
        prev_end, prev_pos = -1e9, None
        for a, b, pos, cid in lit:
            if pos is None:
                self.errors.append(f"{cid}: SPOT без позиции (@P_…)")
                continue
            if pos != prev_pos:
                self.spot_pos.append((prev_end, pos))
                if prev_pos is not None:
                    p0 = self.P("spot", prev_pos, [0, 0])
                    p1 = self.P("spot", pos, [0, 0])
                    need = max(abs(p1[0] - p0[0]), abs(p1[1] - p0[1])) / float(cfg.get("speed", 120)) + 0.3
                    gap = a - prev_end
                    self.spot_moves.append((cid, gap, need, prev_pos, pos))
                    if gap < max(need, float(cfg.get("warn_below", 1.5))):
                        self.warnings.append(f"{cid}: голова в зал едет {prev_pos} → {pos} за {gap:.2f} с темноты "
                                             f"(нужно ≈{need:.2f} с по заглушкам позиций) — ПРОВЕРИТЬ НА МЕСТЕ")
            prev_end, prev_pos = max(prev_end, b), pos
        self.spot_pos_times = [p[0] for p in self.spot_pos]

    def _narr_beam(self):
        """Оповідач — луч спота (позиция NARR), пока он говорит. Реплики подряд (пауза < merge с) — одним лучом.
        Michael 16.12 (репетиция): луч на Оповідаче на КАЖДОЙ его реплике — и под видео, и когда спот
        занят сценой (звезда, финал): тогда сценический луч гаснет, спот в темноте едет к Оповідачу,
        после реплики возвращается к сцене. narr_follow.priority: scene — по-старому (сцена важнее)."""
        nf = self.map["narr_follow"]
        if not nf.get("beam"):
            return
        narr_first = nf.get("priority", "narrator") == "narrator"
        head_only = nf.get("priority") == "scene_head"   # 20.12: луч занят сценой → Оповідач только головой K200
        self.narr_head_only = []
        self.follow_ev.sort()
        scene = sorted(self.beam_ev, key=lambda e: e[0])
        busy, start = [], None          # когда луч занят сценой
        for t, d, fade, cid in scene:
            if d["level"] > 0 and start is None:
                start = (t, cid)
            elif d["level"] <= 0 and start is not None:
                busy.append((start[0], t + fade, start[1]))
                start = None
        if start is not None:
            busy.append((start[0], 1e9, start[1]))
        lines = [(ln["start"], ln["end"], n) for n, ln in sorted(self.lines.items()) if ln["speaker"] == nf["speaker"]]
        spans = []
        for a, b, n in lines:
            a0, b1 = a - nf["before"], b + nf["after"]
            if spans and a0 - spans[-1][1] < nf.get("merge", 4.0):
                spans[-1][1], spans[-1][3] = b1, spans[-1][3] + [n]
            else:
                spans.append([a0, b1, n, [n]])
        self.narr_conflicts, self.narr_taken, added = [], [], 0
        self.narr_windows = []          # (луч зажигается, гаснет) — для второго луча (K200), если голова свободна
        out = list(scene)
        for a0, b1, n, ns in spans:
            clash = [c for c in busy if c[0] - 2.5 < b1 + nf["down"] and c[1] + 2.0 > a0]
            if clash and head_only:
                self.narr_head_only.append((a0, b1, ns))
                continue
            if clash and not narr_first:
                self.narr_conflicts.append((a0, ns, clash[0][2]))
                continue
            d_on = {"level": nf["beam_level"], "color": nf.get("beam_color", "WHITE"), "pos": "NARR"}
            if not clash:
                out.append((a0, d_on, nf["up"], f"Оповідач L{n}"))
                out.append((b1, {"level": 0.0}, nf["down"], f"Оповідач L{ns[-1]}"))
                self.narr_windows.append((a0, b1, ns))
                added += 1
                continue
            # спот занят сценой: на время реплики он у Оповідача, сценические события переносятся на после
            lit_before = any(c[0] <= a0 < c[1] for c in busy)
            t_on = a0 - 2.0 if lit_before else a0          # закрыть и переехать в темноте до начала реплики
            prev = [e for e in out if e[0] <= t_on and not str(e[3]).startswith("Оповідач")]
            speech_end = b1 - nf["after"]
            # сценический луч ЗАЖИГАЕТСЯ в самом конце реплики (Гавриил Q18) — он важнее: Оповідач гаснет раньше
            late = [e for e in out if speech_end - 1.0 <= e[0] < b1 and e[1]["level"] > 0
                    and not str(e[3]).startswith("Оповідач")]
            if late:
                b1 = late[0][0] - 2.1
                if b1 - t_on < 3.0:
                    self.narr_conflicts.append((a0, ns, late[0][3]))
                    continue
                out.append((t_on, d_on, nf["up"], f"Оповідач L{n}"))
                out.append((b1, {"level": 0.0}, 0.4, f"Оповідач L{ns[-1]}"))
                self.narr_windows.append((t_on, b1, ns))
                self.narr_taken.append((a0, ns, f"{late[0][3]}: Оповідач гаснет за 2 с до него"))
                added += 1
                continue
            inside = [e for e in out if t_on < e[0] < b1 and not str(e[3]).startswith("Оповідач")]
            out = [e for e in out if e not in inside]
            last = (inside or prev or [None])[-1]
            out.append((t_on, d_on, nf["up"], f"Оповідач L{n}"))
            if last is not None and last[1]["level"] > 0:
                restore = dict(last[1])
                restore.setdefault("pos", next((e[1]["pos"] for e in reversed(prev + inside) if e[1].get("pos")), None))
                out.append((b1, restore, 1.5, f"{str(last[3]).replace(' (после Оповідача)', '')} (после Оповідача)"))
            else:
                out.append((b1, {"level": 0.0}, nf["down"], f"Оповідач L{ns[-1]}"))
            self.narr_windows.append((t_on, b1, ns))
            self.narr_taken.append((a0, ns, clash[0][2]))
            added += 1
        self.beam_ev = sorted(out, key=lambda e: e[0])
        self.narr_spans = added

    def _beam_dark_moves(self):
        """Правило луча: никогда не ехать с открытым лучом.
        Луч горит и нужна другая позиция: закрыть 0,5 с → переезд 1,5 с → открыть с фейдом сигнала.
        Луч не горит: переезд заранее, как только он погас."""
        evs = sorted(self.beam_ev, key=lambda e: e[0])
        track, pos_ev = [], []
        cur_pos, lit_level, dark_since = "SOURCE", 0.0, -999.0
        for t, d, fade, cid in evs:
            lvl, color, pos = d["level"], d.get("color"), d.get("pos", cur_pos)
            if lvl > 0 and pos != cur_pos:
                # колесо цвета и гобо меняются вместе с переездом, в темноте
                if lit_level > 0:
                    track.append([t, 0.0, None, 0.5, cid])
                    pos_ev.append((t + 0.5, pos, color))
                    track.append([t + 2.0, lvl, color, fade, cid])
                    if not str(cid).startswith("Оповідач") and "после Оповідача" not in str(cid):
                        self.warnings.append(f"{cid}: луч переезжает горящим → гаснет, едет, загорается (+2 с)")
                elif t - dark_since >= 1.6:
                    pos_ev.append((dark_since + 0.1, pos, color))
                    track.append([t, lvl, color, fade, cid])
                else:
                    pos_ev.append((t, pos, color))
                    track.append([t + 1.5, lvl, color, fade, cid])
                    self.warnings.append(f"{cid}: луч не успевает переехать в темноте → загорится на 1,5 с позже")
                cur_pos = pos
            else:
                if color and lvl > 0:
                    pos_ev.append((t, cur_pos, color))
                track.append([t, lvl, color, fade, cid])
            if lvl <= 0 and lit_level > 0:
                dark_since = t + fade
            lit_level = lvl
        self.tracks["BEAM"] = track
        self.beam_pos = sorted(pos_ev)
        self.beam_pos_times = [p[0] for p in self.beam_pos]

    @staticmethod
    def _eval_ev(ev, t):
        p = 1.0 if ev["fade"] <= 0 else scurve((t - ev["t"]) / ev["fade"])
        lvl = ev["l0"] + (ev["l1"] - ev["l0"]) * p
        col = {k: ev["c0"].get(k, 0) + (ev["c1"].get(k, 0) - ev["c0"].get(k, 0)) * p
               for k in set(ev["c0"]) | set(ev["c1"])}
        return lvl, col

    # --- состояние в момент t --------------------------------------------------
    def _nd_k(self, t: float, since: float = -1e9) -> float:
        """Множитель narr_dim в момент t (1 — без приглушения), без учёта следования и skip.
        since — когда включилось следование: реплики, начавшиеся раньше, не приглушают (21.12, Q15)."""
        nd, nf = self.map.get("narr_dim"), self.map["narr_follow"]
        boost = 0.0
        for a, b in self.narr_lines:
            a0, b1 = a - nf["before"], b + nf["after"]
            if a0 - nd["up"] < since:
                continue
            if a0 - nd["up"] <= t <= b1 + nd["down"]:
                if t < a0:
                    boost = max(boost, scurve((t - a0 + nd["up"]) / nd["up"]))
                elif t <= b1:
                    boost = 1.0
                else:
                    boost = max(boost, 1 - scurve((t - b1) / nd["down"]))
        return 1 - (1 - float(nd["level"])) * boost

    def state(self, t: float) -> dict:
        """Логическое состояние {группа: (уровень 0..1, цвет)} + луч. Функция только от времени."""
        st = {}
        for g, lst in self.prepared.items():
            i = bisect.bisect_right([e["t"] for e in lst], t) - 1
            if i < 0:
                st[g] = (0.0, lst[0]["c0"])
            else:
                st[g] = self._eval_ev(lst[i], t)
        for g, t0, fade, d in self.bumps:
            if t0 <= t <= t0 + fade + d["hold"] + d["out"]:
                x = t - t0
                if x < fade:
                    env = scurve(x / fade) if fade > 0 else 1
                elif x < fade + d["hold"]:
                    env = 1.0
                else:
                    env = 1 - scurve((x - fade - d["hold"]) / d["out"])
                base, col = st.get(g, (0.0, self.palettes[self.map["spot_head"]["color"]]))
                st[g] = (max(base, d["bump"] * env), col)
        # авто-следование за Оповідачем
        follow, follow_on = False, -1e9
        for ft, on in self.follow_ev:
            if ft <= t:
                if on and not follow:
                    follow_on = ft
                follow = on
        if follow and "NARR" in st:
            nf = self.map["narr_follow"]
            boost = 0.0
            for a, b in self.narr_lines:
                if a - nf["before"] - 0.01 <= t <= b + nf["after"] + nf["down"]:
                    if t < a - nf["before"] + nf["up"]:
                        boost = max(boost, scurve((t - (a - nf["before"])) / nf["up"]))
                    elif t <= b + nf["after"]:
                        boost = 1.0
                    else:
                        boost = max(boost, 1 - scurve((t - b - nf["after"]) / nf["down"]))
            lvl, col = st["NARR"]
            st["NARR"] = (max(lvl, nf["level"] * boost), col)
        # 20.12 (Michael): пока говорит Оповідач — сцена темнеет, остаётся луч на нём (rig_map narr_dim)
        nd = self.map.get("narr_dim")
        if follow and nd and not any(a <= t < b for a, b in self._nd_skip):
            k = self._nd_k(t, follow_on)
            if k < 1:
                for g in nd["groups"]:
                    if g in st:
                        st[g] = (st[g][0] * k, st[g][1])
                st["_narr_dim"] = k
        elif nd and not follow:
            # 21.12 (Michael): сигнал выключает следование, пока сцена приглушена под Оповідача, —
            # уход начинается с приглушённого уровня, а не «отскоком» к полному (Q13, Q16, Q27, Q54.5).
            off = next(((ft, c) for ft, c in self._follow_off if ft <= t <= ft + c), None)
            if off and not any(a <= off[0] - 1e-3 < b for a, b in self._nd_skip):
                t_off, fade = off
                t_on = max((ft for ft, on in self.follow_ev if on and ft < t_off), default=-1e9)
                k0 = self._nd_k(t_off - 1e-3, t_on)
                if k0 < 1:
                    s = scurve((t - t_off) / fade) if fade > 0 else 1.0
                    for g in nd["groups"]:
                        if g in st and g in self.prepared:
                            lst = self.prepared[g]
                            i = bisect.bisect_right([e["t"] for e in lst], t_off - 1e-3) - 1
                            l0 = self._eval_ev(lst[i], t_off - 1e-3)[0] if i >= 0 else 0.0
                            st[g] = (max(0.0, st[g][0] - l0 * (1 - k0) * (1 - s)), st[g][1])
                    st["_narr_dim"] = k0 + (1 - k0) * s
        i = bisect.bisect_right(self.beam_pos_times, t) - 1
        st["_beam_pos"] = self.beam_pos[i][1] if i >= 0 else "SOURCE"
        cols = [p[2] for p in self.beam_pos[:i + 1] if p[2]]
        st["_beam_color"] = cols[-1] if cols else "WHITE"
        j = bisect.bisect_right(self.spot_pos_times, t) - 1
        st["_spot_pos"] = self.spot_pos[j][1] if j >= 0 else (self.spot_pos[0][1] if self.spot_pos else None)
        # видео-слой: пока идёт клип, контровой (video.owns) принадлежит ему
        v = self.video.at(t, self.pulse_gain if self.pulses_on else 0.0) if hasattr(self, "video") else None
        if v:
            seg, env, lvl, col = v
            def vsc(tt):
                return next(((a, d, r) for a, b, d, r in self._vscale if a <= tt < b), (None, {}, 0.0))
            a_, sc, ramp = vsc(t)
            prev_sc, p = {}, 1.0
            if ramp and t < a_ + ramp:          # плавный переход от предыдущего диапазона
                prev_sc, p = vsc(a_ - 0.001)[1], scurve((t - a_) / ramp)
            for g in self.map["video"]["owns"]:
                l0, c0 = st.get(g, (0.0, col))
                def lv_of(d):           # число — доля от клипа; "7%" — ровный уровень без пульсов
                    v = d.get(g, 1.0)
                    return float(str(v).rstrip("%")) / 100 if str(v).endswith("%") else lvl * float(v)
                v0, v1 = lv_of(prev_sc), lv_of(sc)
                lv = v0 + (v1 - v0) * p
                st[g] = (l0 + (lv - l0) * env, _mixc(c0, col, env))
            st["_video"] = (seg["id"], lvl, env)
        return st

    def overlay(self, base: dict, cue: dict, progress: float) -> dict:
        """Ручной сигнал (PRE/BOWS/GIFTS/ALARM) поверх состояния — трекинг."""
        st = dict(base)
        split = self.map.get("split", {})
        for g0, v in cue["state"].items():
            if g0 == "NARR_FOLLOW":
                continue
            d = self.parse_value(cue["id"], g0, v)
            for g in split.get(g0, [g0]):
                if g in self.map["groups"] or g in ("BEAM", "SPOT"):
                    l0, c0 = st.get(g, (0.0, self.palettes["WARM"]))
                    c1 = self.palettes.get(d.get("color"), c0)
                    p = scurve(progress)
                    st[g] = (l0 + (d.get("level", 0) - l0) * p,
                             {k: c0.get(k, 0) + (c1.get(k, 0) - c0.get(k, 0)) * p for k in set(c0) | set(c1)})
        return st

    def hint_at(self, t):
        """Подсказки оператору (зал, гирлянда) — последнее значение к моменту t."""
        out = {}
        for ht, g, lvl, cid in self.hints:
            if ht <= t:
                out[g] = (lvl, cid)
        return out

    def cue_index(self, t):
        return bisect.bisect_right(self.times, t) - 1


# =========================== ЛОГИКА → ПРИБОРЫ ================================

def blend(a: dict, b: dict, p: float) -> dict:
    """Плавный переход между двумя логическими состояниями (прыжок, HOLD, смена режима)."""
    if p >= 1:
        return b
    out = dict(b)
    for g, v in b.items():
        if g.startswith("_") or g not in a:
            continue
        (l0, c0), (l1, c1) = a[g], v
        out[g] = (l0 + (l1 - l0) * p, {k: c0.get(k, 0) + (c1.get(k, 0) - c0.get(k, 0)) * p for k in set(c0) | set(c1)})
    return out


def face_light(face, lvl, col, white):
    """Michael 16.12 (репетиция): в кімнаті плохо видно лица. Когда актёры играют (уровень ≥ from),
    фронт поднимается: lvl + (1 − lvl) × lift, и цвет чуть белее. Ниже from − 0,1 — как в сигналах."""
    a = float(face.get("from", 0.3))
    k = max(0.0, min(1.0, (lvl - (a - 0.1)) / 0.1))
    lvl2 = lvl + (1 - lvl) * float(face.get("lift", 0.6)) * k
    w = float(face.get("white", 0.25)) * k
    return lvl2, {c: col.get(c, 0) + (white.get(c, 0) - col.get(c, 0)) * w for c in set(col) | set(white)}


def to_scene(show: Show, st: dict, master: float = 1.0) -> dict:
    """Логическое состояние → сцена dmxlight (HTP по приборам)."""
    contrib = {}
    face = show.map.get("face") or {}
    for g, fixtures in show.map["groups"].items():
        if g not in st:
            continue
        lvl, col = st[g]
        if g in face.get("groups", []):
            lvl, col = face_light(face, lvl, col, show.palettes["WHITE"])
        for fx, w in fixtures.items():
            contrib.setdefault(fx, []).append((lvl * w, col))
    scene = {}
    for fx, items in contrib.items():
        top = max(x[0] for x in items)
        tot = sum(x[0] for x in items)
        if tot > 0:
            col = {}
            for lv, c in items:
                for k, v in c.items():
                    col[k] = col.get(k, 0) + v * lv / tot
        else:
            col = items[0][1]
        scene[fx] = {"dimmer": min(1.0, top) * master, "color": col}
    # луч
    bl, _ = st.get("BEAM", (0.0, {}))
    # точка не наведена (null) → pan/tilt = None → прибор берёт home из патча
    home = getattr(show, "homes", {})
    pan, tilt = show.P("beam", st["_beam_pos"], show.P("beam", "SOURCE", home.get(show.map["beam"]) or (0, 0)))
    scene[show.map["beam"]] = {
        "dimmer": bl * master, "pan": pan, "tilt": tilt,
        "color_wheel": show.map["beam_slots"].get(st["_beam_color"], 0),
        "gobo": show.map.get("beam_gobo", {}).get(str(st["_beam_pos"]).split(".")[0], 0),
        "auto_mode": 0, "control": 0, "ring": 0}
    # голова в зал (K200), когда будет в патче
    hfx = show.map["spot_head"].get("fixture")
    if hfx and st.get("_spot_pos"):
        lvl, col = st.get("SPOT", (0.0, show.palettes[show.map["spot_head"]["color"]]))
        pan, tilt = show.P("spot", st["_spot_pos"], home.get(hfx) or (0, 0))
        scene[hfx] = {"dimmer": lvl * master, "pan": pan, "tilt": tilt, "color": col,
                      "color_wheel": show.map["spot_head"].get("wheel", 0)}     # 20.12: лучи в зал тёплые
        scene[hfx].update(show.optics("spot", st["_spot_pos"]))
    return scene


# ============================== ВИДЕО-СЛОЙ ===================================
# ТЗ v2, 7.4: пока на экране клип, контровой светит в цвете видео и пульсирует на ударных словах.
# У нас контровой = 6 PAR у стены сцены (светят в зал); группы — rig_map.yaml video.owns.

def _mixc(a: dict, b: dict, p: float) -> dict:
    return {k: a.get(k, 0) + (b.get(k, 0) - a.get(k, 0)) * p for k in set(a) | set(b)}


def _rgb(v):
    return {"red": v[0] / 255, "green": v[1] / 255, "blue": v[2] / 255, "white": 0.0}


class Video:
    def __init__(self, show):
        self.show = show
        self.cfg = show.map.get("video", {})
        self.segs = []
        path = os.path.join(DIR, _pick(show.map.get("files", {}).get("video"), self.cfg.get("file", "video_pulses.yaml")))
        if not os.path.exists(path):
            show.warnings.append("нет video_pulses.yaml — видео-слой выключен")
            return
        with open(path, encoding="utf-8") as f:
            raw = yaml.safe_load(f) or {}
        lead = float(self.cfg.get("lead", 0.04))
        for sg in raw.get("segments", []):
            ref0, ref1 = float(sg["start"]), float(sg["end"])
            try:
                t0 = show.anchor_time(sg["at"])
            except KeyError as e:
                show.warnings.append(f"{sg['id']}: привязка {sg['at']} не найдена ({e}), беру start из файла")
                t0 = ref0
            if abs(t0 - ref0) > 0.25:
                show.warnings.append(f"{sg['id']}: начало {fmt(t0)} ≠ файлу {fmt(ref0)} (таймлайн изменился? "
                                     "пульсы сдвинуты вместе с привязкой)")
            shift = t0 - ref0
            colors = sorted((float(c.get("from", 0)), _rgb(c["rgb"])) for c in sg.get("colors", [{"rgb": [255, 255, 255]}]))
            acc = sorted((float(a["t"]) + shift - lead, float(a.get("strength", 1.0))) for a in sg.get("accents", []))
            self.segs.append({"id": sg["id"], "clip": sg.get("clip", ""), "t0": t0, "t1": t0 + (ref1 - ref0),
                              "colors": colors, "base": float(sg.get("base", 20)) / 100,
                              "peak": float(sg.get("peak", 60)) / 100, "acc": acc, "acc_t": [a[0] for a in acc]})
        # 23.12 (Michael): в «окнах» больше перепадов — base/peak сегментов поверх файла ТЗ (rig_map video.seg_override)
        import fnmatch as _fn
        for pat, ov in (self.cfg.get("seg_override") or {}).items():
            for sg in self.segs:
                if _fn.fnmatch(sg["id"], pat):
                    for k in ("base", "peak"):
                        if k in ov:
                            sg[k] = float(ov[k]) / 100
        self.segs.sort(key=lambda x: x["t0"])
        self._load_eq(raw)
        self._load_luma()
        for a, b in zip(self.segs, self.segs[1:]):
            if b["t0"] < a["t1"] - 0.05:
                show.warnings.append(f"{a['id']} и {b['id']}: видео-сегменты накладываются — {a['id']} обрезан")
                a["t1"] = b["t0"]

    def _load_eq(self, raw):
        """«Эквалайзер» (Michael 16.12): уровень контрового идёт за громкостью голоса (и музыки в сц. 3).
        data/voice_env.json — dB по кадрам 40 мс (build). Здесь: нормировка по сегменту, сглаживание."""
        eqc = self.cfg.get("eq") or {}
        path = os.path.join(DIR, "data", "voice_env.json")
        if not eqc or not os.path.exists(path):
            if eqc:
                self.show.warnings.append("нет data/voice_env.json — эквалайзер выключен (python shows/christmas_tc.py build)")
            return
        with open(path, encoding="utf-8") as f:
            env = json.load(f)
        fps = float(env.get("fps", 25))
        refs = {sg["id"]: float(sg["start"]) for sg in raw.get("segments", [])}
        dt = 1 / fps
        ka = 1 - math.exp(-dt / float(eqc.get("attack", 0.05)))
        kr = 1 - math.exp(-dt / float(eqc.get("release", 0.25)))

        def norm(db):
            voiced = sorted(x for x in db if x > -60)
            if len(voiced) < 5:
                return [0.0] * len(db)
            lo = voiced[int(len(voiced) * float(eqc.get("floor_pct", 15)) / 100)]
            hi = voiced[min(len(voiced) - 1, int(len(voiced) * float(eqc.get("ceil_pct", 97)) / 100))]
            g = float(eqc.get("gamma", 1.3))
            return [0.0 if x <= -60 else max(0.0, min(1.0, (x - lo) / max(1.0, hi - lo))) ** g for x in db]
        for sg in self.segs:
            e = env.get("segments", {}).get(sg["id"])
            if not e:
                continue
            v = norm(e["db"])
            if "db_music" in e:
                mw = float(eqc.get("music", 0.8))
                v = [max(a, mw * b) for a, b in zip(v, norm(e["db_music"]))]
            sm, y = [], 0.0
            for x in v:
                y += (x - y) * (ka if x > y else kr)
                sm.append(y)
            shift = sg["t0"] - refs.get(sg["id"], sg["t0"])
            sg["eq"] = {"t0": float(e["t0"]) + shift - float(self.cfg.get("lead", 0.04)), "fps": fps, "v": sm}

    def _load_luma(self):
        """23.12 (Michael): «в окнах контровой должен гаснуть вместе с видео» — уровень умножается на яркость
        кадра ролика (data/video_luma.json, tools/video_luma.py): тёмный кадр — контровой гаснет."""
        lc = self.cfg.get("luma") or {}
        path = os.path.join(DIR, "data", "video_luma.json")
        if not lc or not os.path.exists(path):
            if lc:
                self.show.warnings.append("нет data/video_luma.json — контровой в окнах не следит за яркостью видео")
            return
        with open(path, encoding="utf-8") as f:
            clips = (json.load(f) or {}).get("clips", {})
        import fnmatch as _fn
        black = float(lc.get("black", 0.03))
        for sg in self.segs:
            c = clips.get(sg["clip"])
            if not c or not any(_fn.fnmatch(sg["id"], p) for p in lc.get("segments", ["*"])):
                continue
            v = sorted(c["v"])
            ref = max(black + 0.03, v[min(len(v) - 1, int(len(v) * float(lc.get("ref_pct", 75)) / 100))])
            sg["luma"] = {"fps": float(c["fps"]),
                          "k": [max(0.0, min(1.0, (y - black) / (ref - black))) ** float(lc.get("gamma", 1.0)) for y in c["v"]]}

    def luma_k(self, sg, t):
        lu = sg.get("luma")
        if not lu:
            return 1.0
        f = (t - sg["t0"]) * lu["fps"]
        i = int(math.floor(f))
        k = lu["k"]
        if i < 0:
            return k[0]
        if i + 1 >= len(k):
            return k[-1]
        return k[i] + (k[i + 1] - k[i]) * (f - i)

    def eq_level(self, sg, t):
        e = sg.get("eq")
        if not e:
            return None
        f = (t - e["t0"]) * e["fps"]
        i = int(math.floor(f))
        if i < 0 or i + 1 >= len(e["v"]):
            return 0.0
        return e["v"][i] + (e["v"][i + 1] - e["v"][i]) * (f - i)

    def color(self, sg, x):
        """Цвет на x секунд от начала клипа; смена — плавно за color_fade."""
        cf = float(self.cfg.get("color_fade", 1.5))
        col = sg["colors"][0][1]
        for frm, c in sg["colors"][1:]:
            if x >= frm:
                col = _mixc(col, c, min(1.0, (x - frm) / cf))
        return col

    def pulse(self, sg, t):
        att, dec = float(self.cfg.get("attack", 0.08)), float(self.cfg.get("decay", 0.45))
        i = bisect.bisect_right(sg["acc_t"], t)
        best = 0.0
        for ta, strength in sg["acc"][max(0, i - 8):i]:
            x = t - ta
            if x < 0 or x > att + 6 * dec:
                continue
            shape = x / att if x < att else math.exp(-(x - att) / dec)
            best = max(best, strength * shape)    # наложение — максимум, не сумма
        return best

    def at(self, t, gain=1.0):
        """→ (сегмент, доля владения 0..1, уровень, цвет) или None."""
        fi, fo = float(self.cfg.get("fade_in", 1.0)), float(self.cfg.get("fade_out", 1.0))
        for k, sg in enumerate(self.segs):
            prev = self.segs[k - 1] if k else None
            nxt = self.segs[k + 1] if k + 1 < len(self.segs) else None
            if sg["t0"] <= t < sg["t1"] or (sg["t1"] <= t < sg["t1"] + fo and not (nxt and nxt["t0"] <= t)):
                x = t - sg["t0"]
                chained = prev is not None and sg["t0"] - prev["t1"] < 0.3
                env = 1.0 if chained or x >= fi else scurve(x / fi)
                if t >= sg["t1"]:
                    env = 1 - scurve((t - sg["t1"]) / fo)
                col = self.color(sg, x)
                if chained and x < float(self.cfg.get("color_fade", 1.5)):
                    col = _mixc(self.color(prev, prev["t1"] - prev["t0"]), col, x / float(self.cfg.get("color_fade", 1.5)))
                eqv = self.eq_level(sg, t)
                if eqv is None:
                    mix = self.pulse(sg, t)
                else:            # эквалайзер: громкость + ударные слова сверху
                    eqc = self.cfg["eq"]
                    mix = min(1.0, float(eqc.get("eq", 0.75)) * eqv + float(eqc.get("accent", 0.5)) * self.pulse(sg, t))
                lvl = sg["base"] + (sg["peak"] - sg["base"]) * mix * gain
                if sg.get("luma"):
                    lvl *= self.luma_k(sg, min(t, sg["t1"] - 0.01))
                return sg, env, min(1.0, max(0.0, lvl)), col
            if sg["t0"] > t:
                break
        return None

    def active(self, t):
        return next((sg for sg in self.segs if sg["t0"] <= t < sg["t1"]), None)


# =============================== ЭФФЕКТЫ =====================================
# Живые эффекты поверх сигналов (shows/christmas_tc/effects.yaml). Окно эффекта задаётся временем спектакля,
# а анимация (мерцание, волны) идёт по реальным часам — на паузе огонь продолжает гореть.

import re as _re

_ANCHOR = _re.compile(r"^(Q[\d.]+?|L\d+(?:\.end)?|sfx:[\w]+|\d+(?:\.\d+)?)([+-]\d+(?:\.\d+)?)?$")


def _hash01(*xs) -> float:
    h = 2166136261
    for x in xs:
        for ch in str(x):
            h = ((h ^ ord(ch)) * 16777619) & 0xFFFFFFFF
    return (h % 10007) / 10007.0


def noise(seed, x: float) -> float:
    """Гладкий шум 0..1."""
    i = math.floor(x)
    f = x - i
    a, b = _hash01(seed, i), _hash01(seed, i + 1)
    u = (1 - math.cos(f * math.pi)) / 2
    return a + (b - a) * u


class Effects:
    def __init__(self, show):
        self.show = show
        path = os.path.join(DIR, "effects.yaml")
        self.items = []
        if not os.path.exists(path):
            return
        with open(path, encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
        self.order = data.get("order", {})
        # группы патча (cobs, pars, heads…): ферма 19.12 — patch_truss.yaml; в шоу заменяются группами рига (_fit_to_rig)
        pp = next((os.path.join(os.path.dirname(HERE), n) for n in ("patch_truss.yaml", "patch.yaml")
                   if os.path.exists(os.path.join(os.path.dirname(HERE), n))), None)
        self.patch_groups = {}
        if pp:
            with open(pp, encoding="utf-8") as f:
                self.patch_groups = (yaml.safe_load(f) or {}).get("groups", {})
        for i, e in enumerate(data.get("effects", [])):
            try:
                t0 = self.anchor(e["from"])
                t1 = t0 + float(e["dur"]) if "dur" in e else self.anchor(e["to"])
                if t1 <= t0:
                    raise ValueError(f"конец раньше начала ({fmt(t0)} → {fmt(t1)})")
                e = dict(e, t0=t0, t1=t1, i=i, fixtures=self.fixtures(e.get("target")))
                self.items.append(e)
            except Exception as ex:
                show.errors.append(f"эффект «{e.get('name', i)}»: {ex}")
        self.items.sort(key=lambda e: e["t0"])

    def anchor(self, s) -> float:
        if isinstance(s, (int, float)):
            return float(s)
        m = _ANCHOR.match(str(s).strip())
        if not m:
            raise ValueError(f"не понимаю время '{s}'")
        base, off = m.group(1), float(m.group(2) or 0)
        sh = self.show
        if base.startswith("Q"):
            q = next((c for c in sh.timed if c["id"] == base), None)
            if q is None:
                raise ValueError(f"нет сигнала {base}")
            return q["time"] + off
        if base.startswith("L"):
            n = int(base[1:].split(".")[0])
            ln = sh.lines[n]
            return (ln["end"] if base.endswith(".end") else ln["start"]) + off
        if base.startswith("sfx:"):
            return sh._fx_time(base[4:]) + off
        return float(base) + off

    def fixtures(self, target):
        if target is None:
            return []
        targets = target if isinstance(target, list) else [target]
        out = []
        m = self.show.map
        for t in targets:
            if t in self.order:
                names = list(self.order[t])
            elif t in m["groups"]:
                names = list(m["groups"][t])
            elif t in m.get("split", {}):
                names = [fx for g in m["split"][t] for fx in m["groups"][g]]
            elif t in self.patch_groups:
                names = list(self.patch_groups[t])
            elif t == "BEAM":
                names = [m["beam"]]
            else:
                names = [t]
            for n in names:
                if n not in out:
                    out.append(n)
        return out

    @staticmethod
    def env(e, t):
        a = 1.0 if e.get("in", 1) <= 0 else min(1.0, (t - e["t0"]) / e.get("in", 1))
        b = 1.0 if e.get("out", 1) <= 0 else min(1.0, (e["t1"] - t) / e.get("out", 1))
        return max(0.0, min(a, b))

    def active(self, t):
        return [e for e in self.items if e["t0"] <= t < e["t1"]]

    def apply(self, scene: dict, t: float, anim: float):
        pal = self.show.palettes
        beam = self.show.map["beam"]
        for e in self.active(t):
            k = self.env(e, t)
            if k <= 0:
                continue
            typ = e["type"]
            fxs = [f for f in e["fixtures"] if f in scene]
            if typ == "flicker":
                for j, f in enumerate(fxs):
                    n = noise((e["i"], f), anim * e.get("rate", 4))
                    s = scene[f]
                    s["dimmer"] *= 1 - e.get("depth", 0.3) * k * n
                    w = e.get("warm", 0) * k * n
                    if w and s.get("color"):
                        c = dict(s["color"])
                        c["green"] = c.get("green", 0) * (1 - 0.5 * w)
                        c["blue"] = c.get("blue", 0) * (1 - w)
                        c["white"] = c.get("white", 0) * (1 - 0.6 * w)
                        s["color"] = c
            elif typ == "breathe":
                x = (math.sin(2 * math.pi * anim / e.get("period", 6)) + 1) / 2
                for f in fxs:
                    scene[f]["dimmer"] *= 1 - e.get("depth", 0.2) * k * x
            elif typ == "shimmer":
                for f in fxs:
                    n = noise((e["i"], f, "s"), anim * e.get("rate", 1))
                    scene[f]["dimmer"] *= 1 - e.get("depth", 0.3) * k * n
            elif typ == "wave":
                order = fxs
                cols = e.get("colors")
                per = e.get("period", 4)
                for j, f in enumerate(order):
                    ph = anim / per - j / max(1, len(order))
                    x = (math.sin(2 * math.pi * ph) + 1) / 2
                    scene[f]["dimmer"] *= 1 - e.get("depth", 0.3) * k * (1 - x)
                    if cols:
                        pos = (anim / (per * 2) + j / max(1, len(order))) % 1 * len(cols)
                        a, b = cols[int(pos) % len(cols)], cols[(int(pos) + 1) % len(cols)]
                        fr = pos - int(pos)
                        tgt = {kk: pal[a].get(kk, 0) * (1 - fr) + pal[b].get(kk, 0) * fr
                               for kk in set(pal[a]) | set(pal[b])}
                        scene[f]["color"] = _mix(scene[f].get("color") or {}, tgt, k)
            elif typ == "tint":
                tgt = pal[e["color"]]
                for f in fxs:
                    scene[f]["color"] = _mix(scene[f].get("color") or {}, tgt, e.get("amount", 0.5) * k)
            elif typ == "swell":
                for f in fxs:
                    d = scene[f]["dimmer"]
                    if d > 0:
                        scene[f]["dimmer"] = min(1.0, d * (1 + e.get("amount", 0.3) * k))
            elif typ == "sweep":
                # 20.12 (Michael): «плавный переезд по приборам слева направо» — светлое пятно бежит по списку
                # приборов (target — по порядку слева направо), может зажигать погашенные. width — ширина пятна
                # в приборах, level — яркость, colors — цвет от начала к концу пути.
                fl = e["fixtures"]
                n, w = len(fl), float(e.get("width", 2.0))
                span = e.get("travel", e["t1"] - e["t0"] - e.get("out", 1))
                p = min(1.0, max(0.0, (t - e["t0"]) / span))
                pos = -w + p * (n - 1 + w)          # от «до первого» до последнего прибора
                cols = e.get("colors") or ["WARM"]
                for j, f in enumerate(fl):
                    v = math.exp(-((j - pos) / w) ** 2) * e.get("level", 0.6) * k
                    if j >= n - int(e.get("hold", 4)) and pos >= j:   # дошло до приборов следующей сцены — держатся до out
                        v = e.get("level", 0.6) * k
                    if v <= 0.005:
                        continue
                    s = scene.setdefault(f, {"dimmer": 0.0})
                    x = j / max(1, n - 1) * (len(cols) - 1)
                    a, b = cols[int(x)], cols[min(len(cols) - 1, int(x) + 1)]
                    col = _mix(pal[a], pal[b], x - int(x))
                    if v > s.get("dimmer", 0.0):
                        s["dimmer"], s["color"] = v, col
            elif typ == "flash" and e.get("blind"):
                continue                     # «ослепление» — в самом конце final_scene (blind_flash)
            elif typ == "flash":
                x = t - e["t0"]
                ln, gap = e.get("len", 0.1), e.get("gap", 0.12)
                on = any(p * (ln + gap) <= x < p * (ln + gap) + ln for p in range(min(3, e.get("pulses", 1))))
                if on:
                    col = pal[e.get("color", "WHITE")]
                    for f in fxs:
                        scene[f]["dimmer"] = max(scene[f]["dimmer"], e.get("level", 1.0))
                        scene[f]["color"] = col
            elif typ == "beam_breathe" and beam in scene:
                x = (math.sin(2 * math.pi * anim / e.get("period", 4)) + 1) / 2
                scene[beam]["dimmer"] *= 1 - e.get("depth", 0.25) * k * x
            elif typ == "beam_glide" and beam in scene:
                p = scurve((t - e["t0"]) / (e["t1"] - e["t0"]))
                scene[beam]["pan"] += e.get("pan_from", 0) + (e.get("pan_to", 0) - e.get("pan_from", 0)) * p
                scene[beam]["tilt"] += e.get("tilt_from", 0) + (e.get("tilt_to", 0) - e.get("tilt_from", 0)) * p
            elif typ == "beam_sway" and beam in scene:
                ph = 2 * math.pi * anim / e.get("period", 8)
                scene[beam]["pan"] += e.get("pan", 6) * k * math.sin(ph)
                scene[beam]["tilt"] += e.get("tilt", 2) * k * math.sin(2 * ph)
            elif typ == "gobo" and beam in scene:
                scene[beam]["gobo"] = int(e["value"])
        return scene


def blind_flash(show, scene: dict, t: float):
    """20.12 (Michael): появление ангела — строб ВСЕМИ приборами на полную, белым, «ослепить» зал.
    Поверх всего (Оповідач, видео, стороны); головы остаются, куда смотрят (развернуться за 0,6 с не успевают)."""
    pal = show.palettes
    for e in show.effects.active(t):
        if e["type"] != "flash" or not e.get("blind"):
            continue
        x = t - e["t0"]
        ln, gap = e.get("len", 0.1), e.get("gap", 0.12)
        on = any(p * (ln + gap) <= x < p * (ln + gap) + ln for p in range(min(3, e.get("pulses", 1))))
        for f in e["fixtures"]:
            if f == show.map.get("fog", {}).get("fixture", "fog"):
                continue
            s = scene.setdefault(f, {"dimmer": 0.0})
            if on:
                s.update({"dimmer": 1.0, "color": pal["WHITE"], "color_wheel": 0, "gobo": 0, "prism": 0, "iris": 0})
            elif f in (show.map["beam"], show.map["spot_head"].get("fixture")):
                s["dimmer"] = s.get("dimmer", 0.0)   # между вспышками головы как были
            else:
                s["dimmer"] = s.get("dimmer", 0.0)


# ============================== ПЕРЕЕЗД ЛУЧА ПО «ОКНАМ» (26.12) ==============================
# Michael 26.12: в «окнах» внимание уходило на видео. Луч K200 не гаснет между людьми: от Оповідача уходит в зал,
# по дороге рассыпается на медленно кружащиеся кружки (гобо + призма), на подходе стягивается зумом и ирисом
# в точку, рывок гобо/призмы спрятан в почти закрытом ирисе, и луч раскрывается на человеке перед его словами.
# После последнего — так же плавно назад на сцену (к Оповідачу, левый угол) и гаснет.
def _glide_rep(a, b, lim_p=270.0, lim_t=135.0):
    """Представление точки b (pan, tilt), ближайшее к a: (p+360k, t) или (p+180+360k, −t) в пределах мотора."""
    best = None
    for pp, tt in ((b[0], b[1]), (b[0] + 180, -b[1])):
        for k in (-2, -1, 0, 1, 2):
            q = pp + 360 * k
            if abs(q) > lim_p or abs(tt) > lim_t:
                continue
            d = max(abs(q - a[0]), abs(tt - a[1]))
            if best is None or d < best[0]:
                best = (d, (q, tt))
    return best[1] if best else (b[0], b[1])


def _ease_trap(x, a=0.25):
    """0..1 → 0..1: разгон a, ровная скорость, торможение a (пик скорости ≈ 1/(1−a) от средней)."""
    x = 0.0 if x <= 0 else 1.0 if x >= 1 else x
    v = 1.0 / (1.0 - a)
    if x < a:
        return v * x * x / (2 * a)
    if x > 1 - a:
        return 1.0 - v * (1 - x) ** 2 / (2 * a)
    return v * (x - a / 2)


def build_glides(show):
    cfg = show.map.get("glide") or {}
    out = []
    if not cfg.get("enabled", True):
        return out
    byid = {c["id"]: c for c in show.timed}
    hfx = show.map["spot_head"].get("fixture")
    home = getattr(show, "homes", {}).get(hfx) or (0, 0)
    hnw = show.head_narr_windows()
    for blk in cfg.get("blocks") or []:
        stops = []
        for cid in blk["cues"]:
            c, off = byid.get(cid), byid.get(cid + ".9")
            if c is None or off is None:
                show.errors.append(f"glide: нет сигнала {cid} или {cid}.9")
                stops = []
                break
            sp = str((c.get("state") or {}).get("SPOT", ""))
            pt = sp.split("@")[1].strip() if "@" in sp else None
            lvl = float(sp.split()[0]) / 100 if sp[:1].isdigit() else 0.7
            key = f"{pt}.{c.get('scene')}" if pt and show._pos_raw("spot", f"{pt}.{c.get('scene')}") else pt
            raw = show._pos_raw("spot", key)
            if raw is None:
                show.warnings.append(f"glide {cid}: точка {key} не наведена — блок без переезда")
                stops = []
                break
            late = float(cfg.get("arrive_late", 0.4))   # сигнал ТЗ стоит за ≈0,8 с до слов — приходим за ≈0,4 с
            stops.append({"id": cid, "on": c["time"] + late, "off": off["time"], "lvl": lvl, "raw": list(raw), "key": key})
        if not stops:
            continue
        frm = blk.get("from", "K_NARR")
        fr = show._pos_raw("spot", frm) or list(home)
        # уходим, когда Оповідач договорил (второй луч K200 гаснет), но не раньше чем за max_travel до первого
        first = stops[0]["on"]
        wins = [b for a, b, *_ in hnw if b <= first and first - b < 20]
        leave0 = max(wins) if wins else first - 3.0
        leave0 = max(leave0, first - float(cfg.get("max_travel", 14)))
        start = {"id": frm, "on": leave0 - 0.5, "off": leave0, "lvl": float(show.map["narr_follow"].get("beam_level", 0.7)),
                 "raw": list(fr), "key": frm, "narr": True}
        seq = [start] + stops
        # представления pan/tilt по цепочке — без скачков между соседями
        seq[0]["pt"] = (float(fr[0]), float(fr[1]))
        for i in range(1, len(seq)):
            seq[i]["pt"] = _glide_rep(seq[i - 1]["pt"], (float(seq[i]["raw"][0]), float(seq[i]["raw"][1])))
        back = blk.get("back", frm)
        braw = show._pos_raw("spot", back) or list(home)
        bpt = _glide_rep(seq[-1]["pt"], (float(braw[0]), float(braw[1])))
        bt = float(cfg.get("back_time", 3.5))
        end = seq[-1]["off"] + bt
        out.append({"seq": seq, "t0": leave0, "t1": end, "back": {"pt": bpt, "raw": list(braw), "t": bt},
                    "name": blk.get("name", stops[0]["id"])})
    return out


def glide_scene(show, t, master, cur=None):
    """K200 на время блока «окон» → dict прибора или None (вне блока)."""
    cfg = show.map.get("glide") or {}
    for g in show.glides:
        if not (g["t0"] <= t <= g["t1"]):
            continue
        seq = g["seq"]
        hfx = show.map["spot_head"].get("fixture")
        wheel = show.map["spot_head"].get("wheel", 0)
        lt = float(cfg.get("level_travel", 0.6))
        br = cfg.get("breath") or {}
        b_lvl, b_dur = float(br.get("level", 0.85)), float(br.get("dur", 1.0))
        gobo, grot, prism = int(cfg.get("gobo", 30)), int(cfg.get("gobo_rotation", 90)), int(cfg.get("prism", 210))
        gfix = int(cfg.get("gobo_fixed", 0))      # если «кружки по окружности» окажутся на колесе фиксированных гобо
        if str(cfg.get("style", "cloud")) == "beam":   # 26.12 (режиссёр): без гобо — узкий яркий луч, на человеке — его параметры
            gobo = prism = gfix = 0
        zs, ipt = int(cfg.get("spread_zoom", 128)), int(cfg.get("iris_point", 235))
        beam = str(cfg.get("style", "cloud")) == "beam"
        if beam:
            zs, ipt = int(cfg.get("beam_zoom", 0)), 0      # нечего прятать: ирис не закрываем, луч сужается зумом
        def opt(st):
            r = st["raw"]
            return {"zoom": int(r[2]), "iris": int(r[3]), "focus": int(r[4])} if len(r) >= 5 else {"zoom": 128, "iris": 0, "focus": 128}
        base = {"color": show.palettes.get("WHITE"), "color_wheel": wheel, "gobo_rotation": 0, "gobo_fixed": 0}
        # где мы: на человеке (on..off) или в дороге (off_i..on_{i+1}), или возврат
        for i, st in enumerate(seq):
            nxt = seq[i + 1] if i + 1 < len(seq) else None
            if not st.get("narr") and st["on"] <= t < st["off"]:          # держим на человеке
                o = opt(st)
                x = t - st["on"]
                lvl = st["lvl"]
                if x < 0.4:                                              # раскрытие после сведения
                    p = scurve(x / 0.4)
                    if not beam:
                        o["iris"] = round(ipt + (o["iris"] - ipt) * p)
                    lvl = lt + (b_lvl - lt) * p
                elif x < 0.4 + b_dur:
                    lvl = b_lvl
                elif x < 0.9 + b_dur:
                    lvl = b_lvl + (st["lvl"] - b_lvl) * scurve((x - 0.4 - b_dur) / 0.5)
                return {**base, "dimmer": lvl * master, "pan": st["pt"][0], "tilt": st["pt"][1], "gobo": 0, "prism": 0, **o}
            a_t = st["off"]
            b_t = nxt["on"] if nxt else st["off"] + g["back"]["t"]
            if a_t <= t <= b_t or (st.get("narr") and t < a_t):
                if st.get("narr") and t < a_t:
                    t = a_t
                D = max(0.3, b_t - a_t)
                sc = min(float(cfg.get("scatter", 0.35)), 0.2 * D)
                cv = min(float(cfg.get("converge", 1.2)), 0.45 * D) if nxt else 0.0
                x = t - a_t
                pa, pb = st["pt"], (nxt["pt"] if nxt else g["back"]["pt"])
                oa = opt(st) if not st.get("narr") else (dict(zip(OPTICS, st["raw"][2:5])) if len(st["raw"]) >= 5 else {"zoom": 128, "iris": 0, "focus": 128})
                ob = opt(nxt) if nxt else oa
                mv = _ease_trap(x / max(0.1, D - 0.15))
                pan = pa[0] + (pb[0] - pa[0]) * mv
                tilt = pa[1] + (pb[1] - pa[1]) * mv
                d = {**base, "pan": pan, "tilt": tilt}
                if x < sc:                                               # сжаться в точку на месте, потом вставить гобо/призму
                    p = scurve(x / sc)
                    l0 = st["lvl"] * master
                    if st.get("narr") and cur and cur.get("dimmer") is not None:
                        l0 = float(cur["dimmer"])                      # с Оповідача — с того уровня, что сейчас
                    d.update(dimmer=l0 + (lt * master - l0) * p, gobo=0, prism=0,
                             iris=oa.get("iris", 0) if beam else round(oa.get("iris", 0) + (ipt - oa.get("iris", 0)) * p),
                             zoom=oa.get("zoom", 128), focus=oa.get("focus", 128))
                    return d
                lvl = lt
                if not nxt:                                              # возврат на сцену: гаснем во второй половине
                    lvl = lt * (1 - scurve((x - D / 2) / (D / 2)))
                d.update(dimmer=lvl * master, gobo_rotation=grot)
                pin = x >= D - 0.15 and nxt is not None                  # в почти точке — гобо/призма выходят
                d.update(gobo=0 if pin else gobo, prism=0 if pin else prism, gobo_fixed=0 if pin else gfix)
                if nxt is None or x < D - cv:                            # облако: ирис открыт, зум — разлёт
                    p = scurve((x - sc) / 0.5)
                    d.update(iris=round(ipt * (1 - p)), zoom=round(oa.get("zoom", 128) + (zs - oa.get("zoom", 128)) * p),
                             focus=round(oa.get("focus", 128) + ((ob.get("focus", 128) if str(cfg.get("style", "cloud")) == "beam"
                                                                  else int(cfg.get("cloud_focus", 128))) - oa.get("focus", 128)) * p))
                else:                                                    # сведение: зум к точке, ирис почти в точку
                    p = scurve((x - (D - cv)) / max(0.1, cv - 0.15))
                    d.update(iris=round(ipt * p), zoom=round(zs + (ob.get("zoom", 128) - zs) * p),
                             focus=ob.get("focus", 128))
                if beam:                                                 # ирис плавно от точки к точке, без раскрытий
                    d["iris"] = round(oa.get("iris", 0) + (ob.get("iris", 0) - oa.get("iris", 0)) * mv)
                return d
        return None
    return None


def _mix(a: dict, b: dict, p: float) -> dict:
    p = max(0.0, min(1.0, p))
    return {k: a.get(k, 0) * (1 - p) + b.get(k, 0) * p for k in set(a) | set(b)}


def final_scene(show, st, t, anim, master=1.0):
    """Логика → приборы → эффекты → master."""
    scene = to_scene(show, st)
    base = {k: dict(v) for k, v in scene.items()}
    if t is not None:
        show.effects.apply(scene, t, anim)
    # эффекты головы по сигналам (rig_map head_fx): призма, гобо, ирис «распахивается» и т. п.
    hfx = show.map["spot_head"].get("fixture")
    if t is not None and hfx in scene and scene[hfx].get("dimmer", 0) > 0:
        i = show.cue_index(t)
        hf = (show.map.get("head_fx") or {}).get(show.timed[i]["id"]) if i >= 0 else None
        for k, v in (hf or {}).items():
            if k == "flicker":            # огонь: диммер дрожит на долю v (шум ~3 Гц)
                scene[hfx]["dimmer"] *= 1 - float(v) * noise("fire", t * 3.0)
                continue
            if k == "iris_open":          # ирис из точки (255) в наведённый в calib (или открытый 0) за v секунд
                p = min(1.0, max(0.0, (t - show.timed[i]["time"]) / float(v)))
                to = scene[hfx].get("iris", 0)
                scene[hfx]["iris"] = round(to + (255 - to) * (1 - p))
            else:
                scene[hfx][k] = v
    # второй луч на Оповідача — K200, если голова свободна (окно с запасом: заранее встать в темноте)
    if t is not None and hfx in scene:
        nf = show.map["narr_follow"]
        for a, b, _, only in show.head_narr_windows():
            if a - 2.5 <= t <= b + float(nf.get("down", 1.0)) + 0.1:
                if only:                  # луч Mini Spot занят сценой (звезда) — Оповідач только головой
                    if t < a:
                        e = 0.0
                    elif t < a + nf["up"]:
                        e = scurve((t - a) / nf["up"])
                    elif t <= b:
                        e = 1.0
                    else:
                        e = 1 - scurve(min(1.0, (t - b) / nf["down"]))
                    dim = float(nf["beam_level"]) * e * master
                else:
                    bm = scene.get(show.map["beam"], {})
                    dim = bm.get("dimmer", 0.0) if st.get("_beam_pos") == "NARR" and a <= t else 0.0
                pan, tilt = show.P("spot", "K_NARR", getattr(show, "homes", {}).get(hfx) or (0, 0))
                scene[hfx] = {"dimmer": dim, "pan": pan, "tilt": tilt, "color": show.palettes.get("WHITE"),
                              "color_wheel": show.map["spot_head"].get("wheel", 0), **show.optics("spot", "K_NARR")}
                break
    if t is not None and hfx and getattr(show, "glides", None):
        gd = glide_scene(show, t, master, scene.get(hfx))
        if gd is not None:
            scene[hfx] = gd
    if st.get("_video") and st["_video"][2] > 0:
        # контровой во время клипа — только видео-слой (эффекты его не трогают);
        # на тех же приборах остаётся HTP с другими группами (крест на bar1 в сцене 8)
        for fx in {f for g in show.map["video"]["owns"] for f in show.map["groups"][g]}:
            if fx in base:
                scene[fx] = base[fx]
    if t is not None:
        blind_flash(show, scene, t)
    if master != 1.0:
        for s in scene.values():
            s["dimmer"] = s["dimmer"] * master
    return scene


# ================================ ПУЛЬТ =======================================

class Runner:
    def __init__(self, engine, show: Show):
        self.engine, self.show = engine, show
        self.mode = "clock"       # clock | man | tc | lumen
        self.clock_base = -1.0    # время спектакля, когда часы стоят / в момент запуска
        self.clock_t0 = None      # monotonic запуска; None = часы стоят
        self.hold = False
        self.alarm = False
        self.blackout = False
        self.master = 1.0
        self.fx_on = True
        self.fog_on, self.fog_until = True, 0.0
        self.fog_manual = None    # (уровень DMX, разгон с) для ручного «fog N [уровень]»
        self.welcome_t0 = None    # 22.12 (Michael): режим «встреча» — пока зал заполняется (mono-время включения)
        self.welcome_out = None   # (mono начала, последняя картинка встречи, длительность) — мягкий уход в шоу
        self.welcome_last = None
        self.welcome_gain, self.welcome_speed = 1.0, 1.0   # «welcome 80» — яркость %, «welcome x1.5» — скорость
        self._wl_paths, self._wl_pan = {}, {}
        self.welcome_over = {}    # подбор на месте: {k200: {gobo, gobo_rotation}}
        self.song = None          # 24.12 (Michael): песня под плейбек — (id, mono старта, с какой секунды) вручную
        self.song_lumen = None    # песня, которую сейчас играет LumenStage (по имени файла), и её время
        self._songs = None
        self.general = None       # 23.12 (Michael): ОБЩАЯ сцена — (вкл?, mono начала перехода); rig_map general
        self.general_gain = 1.0
        self._fog_on_mono = 0.0
        self.overlay_cue = None   # (cue, mono start)
        self.man_index = -1
        self.man_start = time.monotonic()
        self.last_state = None
        self.blend_from, self.blend_t0, self.blend_len = None, 0.0, 0.0
        self.last_t = None
        self.last_cue_idx = None
        self.last_hints = {}
        self.status = "старт"
        self._stop = threading.Event()
        self.lock = threading.RLock()
        mc = show.map["midi"]
        self.mtc = MtcClock(mc.get("port", "IAC"), mc.get("lost_after", 0.3)) if mc.get("enabled") else None
        # LumenStage (режим lumen): приёмник OSC создаётся командой lumen; свои «часы», подтянутые к видео
        self.lumen = None
        self.ls_base, self.ls_t0, self.ls_rate = None, None, 1.0
        self.ls_jumps, self.ls_state, self.ls_link = None, None, None
        self.ls_playing, self.ls_diff, self.ls_nudge = False, 0.0, 0.0
        self.ls_other = None      # имя чужого (не постановка, не песня) файла LumenStage
        self.ls_watch, self.ls_watch_t = False, 0.0
        self.last_scene = {}
        self.full = []            # приборы на 100 % поверх шоу (команда full)
        self.sermon = None        # 24.12 (Michael): проповедь (shows/sermon.py) или живая музыка (shows/live.py) вместо света шоу; None — выкл
        self.sermon_mix = None    # переход в проповедь / из неё: (кадр DMX, из которого едем, mono начала, секунды)
        self.sermon_from = None   # кадр DMX до проповеди: к нему возвращаемся, если шоу само света не даёт (HOLD)
        self.nwheel_test = False
        self.kgobo_test = None    # 26.12: kgobo — K200 с гобо переезда поверх шоу  # 24.12: nwheel — Mini Spot на Оповідача поверх шоу, подбор цвета
        os.makedirs(os.path.join(DIR, "logs"), exist_ok=True)
        self.log = open(os.path.join(DIR, "logs", _dt.datetime.now().strftime("%Y-%m-%d_%H%M%S.log")), "a",
                        encoding="utf-8")
        self._log(f"старт; таймлайн: {show.source}; MTC: {(self.mtc.port_name or self.mtc.error) if self.mtc else 'выкл'}")

    def _log(self, msg):
        line = f"{_dt.datetime.now():%H:%M:%S} {msg}"
        try:
            self.log.write(line + "\n")
            self.log.flush()
        except Exception:
            pass

    def say(self, msg):
        print("\n" + msg, flush=True)
        self._log(msg)

    def smooth(self, seconds):
        with self.lock:
            if self.last_state is not None:
                self.blend_from, self.blend_t0, self.blend_len = self.last_state, time.monotonic(), seconds

    # --- время ---------------------------------------------------------------
    def clock_now(self):
        if self.clock_t0 is None:
            return self.clock_base
        return self.clock_base + (time.monotonic() - self.clock_t0)

    def clock_set(self, t, run=None, fade=None):
        """Поставить часы на t (run: None = как было, True/False; fade — переход при прыжке, с)."""
        with self.lock:
            running = (self.clock_t0 is not None) if run is None else run
            old = self.clock_now()
            if abs(t - old) > self.show.map["midi"]["jump"]:
                self.smooth(self.show.map["midi"]["jump_fade"] if fade is None else fade)
            self.clock_base = t
            self.clock_t0 = time.monotonic() if running else None
            if self.mode != "clock":
                self.mode, self.overlay_cue = "clock", None

    def current_t(self):
        if self.mode == "clock":
            self.status = "ЧАСЫ идут" if self.clock_t0 is not None else (
                "ЧАСЫ стоят (start)" if self.clock_base < 0 else "ЧАСЫ на паузе (p)")
            t = self.clock_now()
            if self.clock_t0 is not None and self.overlay_cue and self.overlay_cue[0]["id"] == "PRE":
                self.overlay_cue = None       # спектакль пошёл — предпоказ снимается
                self.smooth(1.0)
            return t
        if self.mode == "man":
            self.status = "РУЧНОЙ (Enter = GO)"
            if self.man_index < 0:
                return -1.0
            c = self.show.timed[self.man_index]
            t = c["time"] + (time.monotonic() - self.man_start)
            nxt = self.show.timed[self.man_index + 1]["time"] - 0.01 if self.man_index + 1 < len(self.show.timed) else t
            return min(t, nxt)
        if self.mode == "lumen":
            return self._lumen_t()
        if self.mtc is None:
            self.status = "нет таймкода (midi.enabled: false) — clock или man"
            return None
        tc, running = self.mtc.now()
        if tc is None:
            return None
        t = tc - self.show.zero
        if not running:
            # Logic стоит: держим свет; если перемотали в стопе — показываем новую точку
            if self.last_t is not None and abs(t - self.last_t) < 0.5:
                self.status = "HOLD — Logic стоит / нет таймкода"
                return None
        if self.last_t is not None and abs(t - self.last_t) > self.show.map["midi"]["jump"]:
            self.smooth(self.show.map["midi"]["jump_fade"])
            self.say(f"↷ прыжок таймкода {fmt(self.last_t)} → {fmt(t)}")
        self.status = "TC" if running else "TC (перемотка в стопе)"
        return t

    # --- LumenStage -----------------------------------------------------------
    def _ls_local(self):
        if self.ls_base is None:
            return None
        if self.ls_t0 is None:
            return self.ls_base
        return self.ls_base + (time.monotonic() - self.ls_t0) * self.ls_rate

    def _ls_offset(self, name):
        cfg = self.show.map.get("lumenstage") or {}
        vids = cfg.get("videos") or {}
        return float(vids.get(name, cfg.get("offset", 0.0))) + self.ls_nudge

    def _lumen_t(self):
        """Время спектакля из LumenStage. None/последнее время — свет держится (stop, нет связи)."""
        cfg = self.show.map.get("lumenstage") or {}
        lost, jump = float(cfg.get("lost_after", 1.0)), float(cfg.get("jump", 0.5))
        fade = float(cfg.get("jump_fade", 0.5))
        m = self.lumen.snapshot() if self.lumen else None
        if m is None:
            self.status = f"LumenStage: ждём сообщений на порт {cfg.get('port', 7778)} — свет держится"
            self.ls_playing = False
            return self.last_t
        link = m["age"] < lost
        if link != self.ls_link:
            if self.ls_link is not None or not link:
                self.say("LumenStage: связь есть" if link else
                         f"LumenStage: НЕТ СВЯЗИ ({m['age']:.1f} с без сообщений) — свет держится")
            self.ls_link = link
        if not link:
            self.status = "LumenStage: НЕТ СВЯЗИ — свет держится"
            self.ls_playing = False
            return self.last_t
        pats = cfg.get("show_files") or []
        if pats and m["name"]:
            import fnmatch as _fn
            if not any(_fn.fnmatch(self._norm_name(m["name"]), self._norm_name(p)) for p in pats):
                # 24.12 (Michael): постановка — только файлы spektakl_proektor_*; чужой файл свет не двигает
                if self.ls_other != m["name"]:
                    self.ls_other = m["name"]
                    self.say(f"LumenStage: файл «{m['name']}» — не постановка, свет держится")
                self.status = f"LumenStage: «{m['name']}» — не постановка, свет держится"
                self.ls_playing = False
                self.ls_t0 = None
                return self.last_t
        self.ls_other = None
        st = m["state"]
        if st != self.ls_state:
            self.ls_state = st
            self._log(f"LumenStage: {st} {fmt(m['pos'])} «{m['name']}»")
            if st != "playing" or not self.ls_playing:
                self.say({"playing": "LumenStage: ▶ PLAY", "paused": "LumenStage: ⏸ ПАУЗА — свет держится",
                          "stopped": "LumenStage: ■ STOP — текущий свет держится"}[st]
                         + f"  ({fmt(m['pos'])}" + (f", «{m['name']}»" if m["name"] else "") + ")")
        jumped = self.ls_jumps is not None and m["jumps"] != self.ls_jumps
        self.ls_jumps = m["jumps"]
        if st == "stopped":
            self.status = "LumenStage: STOP — текущий свет держится"
            self.ls_playing = False
            self.ls_t0 = None
            return self.last_t
        target = m["pos_now"] + self._ls_offset(m["name"])
        local = self._ls_local()
        if local is not None and (jumped or abs(target - local) > jump):
            if abs(target - local) > jump:
                self.smooth(fade)
                self.say(f"↷ LumenStage: перемотка {fmt(local)} → {fmt(target)}")
            local = None
        if st == "paused":
            if local is not None and abs(target - local) > 0.001:
                self.smooth(min(fade, 0.3))
            self.ls_base, self.ls_t0, self.ls_diff = target, None, 0.0
            self.ls_playing = False
            self.status = "LumenStage: ПАУЗА"
            return target
        # playing: свои часы идут со скоростью видео и мягко подтягиваются к нему (без дрожания)
        self.ls_rate = m["speed"] if m["speed"] > 0 else 1.0
        now = time.monotonic()
        if local is None:
            self.ls_base, self.ls_t0, self.ls_diff = target, now, 0.0
        else:
            self.ls_diff = target - local
            self.ls_base, self.ls_t0 = local + self.ls_diff * 0.1, now
        self.ls_playing = True
        if self.overlay_cue and self.overlay_cue[0]["id"] == "PRE":
            self.overlay_cue = None           # спектакль пошёл — предпоказ снимается
            self.smooth(1.0)
        self.status = "LumenStage: PLAY"
        return self._ls_local()

    def lumen_status(self) -> str:
        if self.lumen is None:
            return "LumenStage: выкл (команда lumen)"
        if not self.lumen.ok:
            return f"LumenStage: ОШИБКА {self.lumen.error}"
        m = self.lumen.snapshot()
        cfg = self.show.map.get("lumenstage") or {}
        if m is None:
            return f"LumenStage: порт {cfg.get('port', 7778)}, сообщений нет"
        link = f"связь ок ({m['age'] * 1000:.0f} мс)" if m["age"] < float(cfg.get("lost_after", 1.0)) \
            else f"НЕТ СВЯЗИ ({m['age']:.1f} с)"
        lit = ", ".join(f"{k} {int(round(v.get('dimmer', 0) * 100))}" for k, v in sorted(self.last_scene.items())
                        if v.get("dimmer", 0) > 0.01 and k != "fog")
        i = self.show.cue_index(self.last_t) if self.last_t is not None else -1
        dur = f" / {fmt(m['dur'])}" if m["dur"] > 0 else ""
        return (f"LumenStage: {link} | {m['state']}" + (f" «{m['name']}»" if m["name"] else "")
                + f" | видео {fmt(m['pos_now'])}{dur} | свет {fmt(self.last_t)}"
                + (f" | расхождение {self.ls_diff * 1000:+.0f} мс" if self.mode == "lumen" and self.ls_playing else "")
                + (f" | сдвиг {self.ls_nudge:+.2f} с" if self.ls_nudge else "")
                + (f" | {self.show.timed[i]['id']}" if i >= 0 else "")
                + (f" | горит: {lit}" if lit else " | всё погашено")
                + ("" if self.mode == "lumen" else f"  [режим {self.mode}: свет НЕ за видео]"))

    # --- кадр ----------------------------------------------------------------
    def frame(self):
        with self.lock:
            if self.sermon is not None and not self.alarm:
                self._sermon_frame()
                return
            if self.hold and not self.alarm:
                self.status = "HOLD (оператор)"
                if self.sermon_mix is not None:
                    self._out(None)
                return
            if self.alarm:
                # тревога: вся сцена белая 100 % (шире, чем ALARM в черновике — для эвакуации), луч закрыт
                white = self.show.palettes["WHITE"]
                st = dict(self.last_state or self.show.state(-1))
                st.update({g: (1.0, white) for g in self.show.map["groups"] if g != "CROSS"})
                st["BEAM"] = (0.0, white)
                self.status = "ТРЕВОГА"
            else:
                sg = self._song_now()
                if sg is not None:
                    scene = self._song_scene(*sg)
                    if self.welcome_out is not None:
                        scene = self._welcome_mix(scene, time.monotonic())
                    scene = self._general_apply(scene)
                    self.last_scene = scene
                    self._out(scene)
                    return
                t = self.current_t()
                if self.welcome_t0 is not None:
                    running = (self.mode == "clock" and self.clock_t0 is not None) or \
                              (self.mode == "lumen" and self.ls_playing) or \
                              (self.mode == "man" and self.man_index >= 0) or self.mode == "tc"
                    if not running:
                        self.status = "ВСТРЕЧА (зал заполняется)" + (" — " + self.status if self.mode == "lumen" else "")
                        scene = self._welcome_scene(time.monotonic())
                        self._fog(scene)
                        scene = self._general_apply(scene)
                        self.last_scene = scene
                        self._out(scene)
                        return
                    self._welcome_stop("спектакль пошёл — встреча мягко уходит в начало постановки")
                if t is None:
                    if self.sermon_mix is not None:
                        self._out(None)
                    return
                st = self.show.state(t)
                if self.overlay_cue:
                    cue, t0 = self.overlay_cue
                    p = 1.0 if cue["fade"] <= 0 else (time.monotonic() - t0) / cue["fade"]
                    st = self.show.overlay(st, cue, min(1.0, p))
                self.last_t = t
                self._announce(t)
            if self.blend_from is not None:
                p = (time.monotonic() - self.blend_t0) / self.blend_len if self.blend_len > 0 else 1
                if p >= 1:
                    self.blend_from = None
                else:
                    st = blend(self.blend_from, st, scurve(p))
            self.last_state = st
            scene = final_scene(self.show, st, self.last_t if (self.fx_on and not self.alarm) else None,
                                time.monotonic(),
                                0.0 if self.blackout else self.master)
            if self.welcome_out is not None and not self.alarm:
                scene = self._welcome_mix(scene, time.monotonic())
            self._fog(scene)
            if not self.alarm:
                scene = self._general_apply(scene)
            if self.full and not self.blackout:
                for name in self.full:          # 21.12 (Michael): full — прибор на максимум поверх шоу
                    d = dict(scene.get(name) or {})
                    d.update(dimmer=1.0, color={"red": 1.0, "green": 1.0, "blue": 1.0, "white": 1.0, "amber": 1.0})
                    if name in self.show.map.get("heads_open", ("spot", "k200")):
                        d.update(color_wheel=0, gobo=0)
                    scene[name] = d
            if self.nwheel_test and not self.blackout:
                sh = self.show
                bfx = sh.map["beam"]
                nf = sh.map.get("narr_follow") or {}
                pan, tilt = sh.P("beam", "NARR", getattr(sh, "homes", {}).get(bfx) or (0, 0))
                scene[bfx] = {"dimmer": float(nf.get("beam_level", 0.7)), "pan": pan, "tilt": tilt, "gobo": 0,
                              "color_wheel": sh.map["beam_slots"].get(nf.get("beam_color", "WHITE"), 0),
                              "auto_mode": 0, "control": 0, "ring": 0}
            if self.kgobo_test is not None and not self.blackout:
                sh = self.show
                hfx = sh.map["spot_head"].get("fixture")
                g = sh.map.get("glide") or {}
                pan, tilt = sh.P("spot", "K_NARR", getattr(sh, "homes", {}).get(hfx) or (0, 0))
                scene[hfx] = {"dimmer": float(g.get("level_travel", 0.6)), "pan": pan, "tilt": tilt,
                              "color": sh.palettes.get("WHITE"), "color_wheel": sh.map["spot_head"].get("wheel", 0),
                              "gobo": int(g.get("gobo", 30)), "gobo_rotation": int(g.get("gobo_rotation", 90)),
                              "gobo_fixed": int(g.get("gobo_fixed", 0)),
                              "prism": int(g.get("prism", 210)), "iris": 0, "zoom": int(g.get("spread_zoom", 128)),
                              "focus": int(g.get("cloud_focus", 128))}      # как во встрече: зум и фокус 128
            self.last_scene = scene
        self._out(scene)

    # --- проповедь (24.12) ---------------------------------------------------------
    def _out(self, scene):
        """Отдать картинку шоу приборам. Обычно — как есть; сразу после проповеди — с переходом из её света."""
        with self.lock:
            if self.sermon_mix is not None:
                if self.alarm:
                    self.sermon_mix = None
                else:
                    try:
                        scene = self._sermon_blend(scene)
                    except Exception as e:       # сбой перехода не должен мешать свету шоу
                        self.sermon_mix = None
                        self._log(f"переход из проповеди: {e!r}")
            if scene is not None:
                self.engine.apply(scene, fade=0, replace=True)

    def _sermon_frame(self):
        self.status = self.sermon.title
        self._fog_was = False          # после проповеди дым, если нужен, стартует плавно с минимума
        try:
            scene = self.sermon.render(0.0, self.engine.rig)
            if self.sermon_mix is not None:
                scene = self._sermon_blend(scene)
            self.engine.apply(scene, fade=0, replace=True)
        except Exception as e:
            s = self.sermon
            self.sermon, self.sermon_mix = None, (bytes(self.engine.output), time.monotonic(), 4.0)
            self._sermon_close(s)
            self.say(f"!!! ошибка ({s.title}): {e!r} — плавно назад к свету шоу")

    def _sermon_blend(self, scene):
        """Переход по каналам DMX: из того, что реально горело, в scene (None — в кадр до проповеди). Яркость и цвет
        перетекают, без темноты; головы гаснут на месте, переезжают в темноте и загораются в новой точке."""
        frm, t0, ln = self.sermon_mix
        p = (time.monotonic() - t0) / ln if ln > 0 else 1.0
        rig = self.engine.rig
        if scene is None:
            to = self.sermon_from
        else:
            states = {n: empty_state() for n in rig.fixtures}
            for target, attrs in scene.items():
                for fx in rig.resolve(target):
                    states[fx.name] = merge_state(states[fx.name], attrs)
            to = rig.render(states)
        if p >= 1:
            self.sermon_mix = None
            if scene is not None:
                return scene
        q = scurve(max(0.0, min(1.0, p)))
        out = {}
        for n, fx in rig.fixtures.items():
            a = {c["type"]: frm[fx.address - 1 + i] for i, c in enumerate(fx.channels)}
            b = {c["type"]: to[fx.address - 1 + i] for i, c in enumerate(fx.channels)}
            if p >= 1 or "dimmer" not in fx.types:
                raw = b
            elif "pan" in fx.types:
                raw = (dict(a, dimmer=round(a["dimmer"] * (1 - scurve(p / 0.35)))) if p < 0.35
                       else dict(b, dimmer=round(b["dimmer"] * scurve(max(0.0, (p - 0.65) / 0.35)))))
            else:
                raw = dict(b, dimmer=round(a["dimmer"] + (b["dimmer"] - a["dimmer"]) * q))
                for c in fx.color_types:       # тёмный прибор берёт цвет второго сразу: красить нечего
                    ca = a[c] if a["dimmer"] else b[c]
                    cb = b[c] if b["dimmer"] else a[c]
                    raw[c] = round(ca + (cb - ca) * q)
            out[n] = {"raw": raw}
        return out

    def sermon_start(self):
        try:
            from sermon import HELP, Sermon      # только по команде: сбой здесь не мешает самому шоу
            s = Sermon(self.engine, in_show=True)
            s.go(1)
            s.render(0.0, self.engine.rig)
            enter = float(s.fade.get("enter", 4))
        except Exception as e:
            self.say(f"проповедь не включилась: {e!r}. Свет шоу не изменился.")
            return
        self._sermon_enter(s, enter)
        print(HELP)

    def live_start(self, ip=None):
        """Живая музыка (24.12, Michael): свет по мейну X32. Вход, выход и клавиши — те же, что у проповеди."""
        s = None
        try:
            from live import HELP, Live          # только по команде: сбой здесь не мешает самому шоу
            s = Live(self.engine, in_show=True, aim=type(self)._wl_aim, pos=self.show.pos, ip=ip)
            s.render(0.0, self.engine.rig)
            enter = float(s.fade.get("enter", 4))
        except Exception as e:
            self._sermon_close(s)
            self.say(f"live не включился: {e!r}. Свет шоу не изменился.")
            return
        self._sermon_enter(s, enter)
        print(HELP)

    def _sermon_enter(self, s, enter):
        with self.lock:
            now_frame = bytes(self.engine.output)
            if self.sermon_mix is None:
                self.sermon_from = now_frame
            self.sermon_mix = (now_frame, time.monotonic(), enter)
            self.sermon = s
        self.say(f"{s.title}: плавно из текущего света за {enter:g} с. Часы шоу и LumenStage свет сейчас не меняют.")

    @staticmethod
    def _sermon_close(s):
        """Отпустить пульт X32 (у проповеди закрывать нечего). В своём потоке — кадры света не ждут сеть."""
        if hasattr(s, "close"):
            threading.Thread(target=s.close).start()

    def sermon_press(self, k):
        """Клавиша проповеди. False — проповедь закончена, свет плавно идёт назад к шоу."""
        s = self.sermon
        if s is None:
            return False
        if s.press(k):
            return True
        ln = float(s.fade.get("exit", 4))
        with self.lock:
            self.sermon_mix = (bytes(self.engine.output), time.monotonic(), ln)
            self.sermon = None
        self._sermon_close(s)
        self.say(f"{s.title}: закончено — за {ln:g} с назад к свету шоу")
        return False

    def sermon_status(self):
        s = self.sermon
        if s is None:
            return ""
        m = self.lumen.snapshot() if self.mode == "lumen" and self.lumen else None
        return s.status() + (" | LumenStage играет" if m and m["state"] == "playing" and m["age"] < 1 else "")

    def sermon_keys(self):
        """Терминал: клавиши проповеди сразу, без Enter, пока она не закончена."""
        from sermon import read_keys
        keys = read_keys()
        try:
            for k in keys:
                if self.sermon is None or (k is not None and not self.sermon_press(k)):
                    break
                print("\r\033[K" + self.sermon_status(), end="", flush=True)
        finally:
            keys.close()                         # вернуть терминал в обычный режим

    # --- песни под плейбек (24.12) -----------------------------------------------
    def songs(self):
        """rig_map songs + data/songs.json (tools/song_analyze.py): громкость, низы, доли, части."""
        if self._songs is None:
            self._songs = {}
            path = os.path.join(DIR, "data", "songs.json")
            data = json.load(open(path, encoding="utf-8")).get("songs", {}) if os.path.exists(path) else {}
            for sid, cfg in (self.show.map.get("songs") or {}).items():
                if sid in data:
                    d = dict(data[sid])
                    d["cfg"] = cfg
                    self._songs[sid] = d
        return self._songs

    @staticmethod
    def _norm_name(x):
        import unicodedata
        return unicodedata.normalize("NFC", str(x)).casefold()

    def _song_for_file(self, name):
        import fnmatch as _fn
        n = self._norm_name(name)
        for sid, d in self.songs().items():
            if any(_fn.fnmatch(n, self._norm_name(p)) for p in d["cfg"].get("lumen", [])):
                return sid
        return None

    def _song_now(self):
        """→ (id, время песни) или None. LumenStage (режим lumen) — по имени файла: песня не запускает свет
        постановки и наоборот. Вручную (song …) — свои часы от команды; в конце песня сама уходит в шоу."""
        now = time.monotonic()
        if self.mode == "lumen" and self.lumen is not None:
            m = self.lumen.snapshot()
            cfg = self.show.map.get("lumenstage") or {}
            sid = self._song_for_file(m["name"]) if m and m.get("name") else None
            if sid:
                if self.song_lumen is None or self.song_lumen[0] != sid:
                    self.say(f"LumenStage: файл «{m['name']}» — свет песни {sid}")
                    if self.last_scene:
                        self.welcome_out = (now, self.last_scene, 2.0)
                    self.song = None
                live = m["age"] < float(cfg.get("lost_after", 1.0))
                if live and m["state"] == "playing":
                    st = m["pos_now"] + float(self.songs()[sid]["cfg"].get("offset", 0.0)) + self.ls_nudge
                elif self.song_lumen and self.song_lumen[0] == sid:
                    st = self.song_lumen[1]                 # пауза / stop / нет связи — свет держится
                else:
                    st = 0.0 if m["state"] != "playing" else m["pos_now"]
                self.song_lumen = (sid, st)
                self.status = f"ПЕСНЯ {sid} (LumenStage {m['state']}) {fmt(st)}"
                return sid, st
            if self.song_lumen is not None:
                self.song_lumen = None
                self.ls_base = self.ls_t0 = None
                if self.last_scene:
                    self.welcome_out = (now, self.last_scene, 2.0)
        if self.song is not None:
            sid, t0, frm = self.song
            d = self.songs().get(sid)
            st = frm + (now - t0)
            if d is None or st > d["dur"] + 1.0:
                self.say(f"песня {sid} кончилась — назад к свету постановки")
                self.song = None
                if self.last_scene:
                    self.welcome_out = (now, self.last_scene, 3.0)
                return None
            self.status = f"ПЕСНЯ {sid} (вручную) {fmt(st)} / {fmt(d['dur'])}"
            return sid, st
        return None

    def _song_scene(self, sid, x):
        """Свет песни: вся сцена. Фронт — ровная тёплая заливка по частям песни (тихо / полный состав / кульминация),
        контровые PAR — на доли (на полном составе — через одну пару, в кульминации все, сильная доля ярче),
        бары — цвет части, дышат с громкостью. Головы: в полном составе — медленно по сцене, в кульминации —
        по залу (как во встрече). Без дыма и строба. Настройки — rig_map songs."""
        sh = self.show
        d = self.songs()[sid]
        cfg = d["cfg"]
        pal = sh.palettes
        master = 0.0 if self.blackout else self.master
        fps = float(d["fps"])
        def at(arr):
            f = x * fps
            i = int(f)
            if i < 0:
                return arr[0]
            if i + 1 >= len(arr):
                return arr[-1]
            return arr[i] + (arr[i + 1] - arr[i]) * (f - i)
        env, bass = at(d["env"]), at(d["bass"])
        secs = d["sections"]
        xf = float(cfg.get("section_fade", 1.5))
        def sec_val(table):                       # уровень части с плавным переходом на стыках
            v, wsum = 0.0, 0.0
            for a, b, l in secs:
                w = max(0.0, min(1.0, (x - a) / xf + 0.5)) * max(0.0, min(1.0, (b - x) / xf + 0.5))
                v += w * float(table[min(l, len(table) - 1)])
                wsum += w
            return v / wsum if wsum > 0 else float(table[0])
        si = next((i for i, (a, b, l) in enumerate(secs) if a <= x < b), len(secs) - 1)
        lvl_now = secs[si][2] if secs else 0
        cols = [pal[c] for c in cfg.get("colors", ["GOLD", "DEEP_BLUE", "ROYAL", "FESTIVE"]) if c in pal]
        col_sec = cols[si % len(cols)] if cols else pal["WARM"]
        prev_col = cols[(si - 1) % len(cols)] if cols else col_sec
        p_col = min(1.0, (x - secs[si][0]) / xf) if secs else 1.0
        col = {k: prev_col.get(k, 0) + (col_sec.get(k, 0) - prev_col.get(k, 0)) * scurve(p_col) for k in set(col_sec) | set(prev_col)}
        # конец и начало файла: мягко
        edge = min(1.0, max(0.0, x / 1.0)) * min(1.0, max(0.0, (d["dur"] - x) / 2.0))
        scene = {f: dict(v, dimmer=0.0) for f, v in to_scene(sh, sh.state(-1)).items()}
        fr = cfg.get("front", {})
        flv = sec_val(fr.get("levels", [0, 0.45, 0.7, 0.85])) * (1 + float(fr.get("swell", 0.1)) * (env - 0.5))
        fcol = pal.get(fr.get("color", "WARM"), pal["WARM"])
        for f in fr.get("fixtures", []):
            if f in scene:
                scene[f] = {"dimmer": max(0.0, min(1.0, flv)) * edge * master, "color": fcol}
        # доли
        beats = d["beats"]
        bi = bisect.bisect_right(beats, x) - 1
        dt = x - beats[bi] if bi >= 0 else 9.0
        bk = cfg.get("back", {})
        att, dec = float(bk.get("attack", 0.04)), float(bk.get("decay", 0.28))
        pulse = (dt / att if dt < att else math.exp(-(dt - att) / dec)) if bi >= 0 else 0.0
        strong = bi >= 0 and (bi - int(d.get("downbeat", 0))) % 4 == 0
        base = sec_val(bk.get("base", [0, 0.12, 0.2, 0.25]))
        amp = sec_val(bk.get("pulse", [0, 0.0, 0.5, 0.75]))
        pars = bk.get("fixtures", ["par1", "par2", "par3", "par4", "par5", "par6"])
        for j, f in enumerate(pars):
            if f not in scene:
                continue
            if lvl_now >= 3:
                hit = 1.0
            elif lvl_now == 2:
                hit = 1.0 if (j % 2) == (bi % 2) else 0.35       # через одну пару: лево-право по долям
            else:
                hit = 0.0
            wave = 0.5 + 0.5 * math.sin(2 * math.pi * (x / 8.0 - j / len(pars)))
            v = base * (0.7 + 0.6 * wave) + amp * hit * pulse * (1.25 if strong else 1.0)
            scene[f] = {"dimmer": max(0.0, min(1.0, v)) * edge * master, "color": col}
        br = cfg.get("wall", {})
        wl = sec_val(br.get("levels", [0, 0.3, 0.55, 0.8])) * (0.8 + 0.4 * env)
        for f in br.get("fixtures", ["bar1", "bar2"]):
            if f in scene:
                scene[f] = {"dimmer": max(0.0, min(1.0, wl)) * edge * master, "color": col}
        # головы
        homes = getattr(sh, "homes", {})
        hcfg = cfg.get("heads") or {}
        hl = sec_val(hcfg.get("levels", [0, 0, 0.5, 0.85]))
        bpm = float(d.get("bpm", 100))
        for f, h in (hcfg.get("fixtures") or {}).items():
            if f not in scene or not homes.get(f):
                continue
            dd = dict(scene[f])
            dd.update({k2: v for k2, v in h.items() if k2 in ("gobo", "gobo_rotation", "prism", "iris", "zoom", "focus", "color_wheel")})
            dd.update(self.welcome_over.get(f, {}))
            # смена «по сцене» ↔ «по залу» — через короткое затемнение головы (не ездит горящей)
            dip = 1.0
            for (a0, b0, l0), (a1, b1, l1) in zip(secs, secs[1:]):
                if (l0 >= 3) != (l1 >= 3):
                    dip = min(dip, min(1.0, abs(x - a1) / 0.7))
            dd["dimmer"] = hl * dip * edge * master
            hh = dict(h)
            if lvl_now >= 3:
                hh["mode"] = h.get("peak_mode", h.get("mode", "orbit"))
                hh["speed"] = float(h.get("speed", 30)) * bpm / 100
            else:
                hh["mode"] = "orbit"
            if hh["mode"] != "hall" and not isinstance(self._wl_pan.get(f), tuple):
                self._wl_pan.pop(f, None)       # hall хранит азимут, mirror — (pan, tilt)
            if hh["mode"] == "hall" and isinstance(self._wl_pan.get(f), tuple):
                self._wl_paths.pop(f, None)
            dd["pan"], dd["tilt"] = self._wl_aim(f, hh, homes[f], x)
            scene[f] = dd
        return scene

    # --- общая сцена (23.12) ------------------------------------------------------
    def _general_scene(self):
        """«Общая» сцена (Michael 23.12, настройка под камеру): ровный свет, значения DMX каналов — как в записке
        (rig_map general). Цвет — прямо в каналы (raw), без баланса белого профиля; яркость — диммером (master, blackout)."""
        cfg = self.show.map.get("general") or {}
        master = 0.0 if self.blackout else self.master
        out = {}
        for part in cfg.get("parts", []):
            raw = {k: int(v) for k, v in (part.get("rgbwa") or {}).items()}
            for f in part.get("fixtures", []):
                if f in self.engine.rig.fixtures:
                    out[f] = {"dimmer": min(1.0, float(part.get("level", 0.85)) * self.general_gain) * master,
                              "color": {}, "raw": dict(raw)}
        return out

    def _general_apply(self, scene):
        """Поверх шоу/встречи. Переход «через темноту»: текущий свет гаснет за половину fade, общая загорается за вторую
        (и обратно) — цвета не смешиваются, головы не ездят горящими."""
        if self.general is None:
            return scene
        on, t0 = self.general
        cfg = self.show.map.get("general") or {}
        ln = float(cfg.get("fade", 3.0))
        p = (time.monotonic() - t0) / ln if ln > 0 else 1.0
        gen = self._general_scene()
        a, b = (scene, gen) if on else (gen, scene)
        if p >= 1:
            if not on:
                self.general = None
                return scene
            self.status = "ОБЩАЯ сцена"
            fogfx = (self.show.map.get("fog") or {}).get("fixture", "fog")
            out = {f: dict(v, dimmer=0.0) for f, v in scene.items() if f != fogfx}   # дым под общей — нет
            out.update(gen)
            return out
        self.status = "ОБЩАЯ сцена: переход"
        out = {}
        for f in set(a) | set(b):
            if p < 0.5:
                v = a.get(f) or dict(b[f], dimmer=0.0)
                out[f] = dict(v, dimmer=v.get("dimmer", 0) * (1 - scurve(p * 2)))
            else:
                v = b.get(f) or dict(a[f], dimmer=0.0)
                out[f] = dict(v, dimmer=v.get("dimmer", 0) * scurve(p * 2 - 1))
        return out

    # --- встреча (22.12) -----------------------------------------------------------
    def _welcome_stop(self, why=""):
        cfg = self.show.map.get("welcome") or {}
        if self.welcome_t0 is not None and self.welcome_last is not None:
            self.welcome_out = (time.monotonic(), self.welcome_last, float(cfg.get("fade_out", 3.0)))
        self.welcome_t0 = None
        if why:
            self.say(f"ВСТРЕЧА выкл: {why}")

    def _welcome_scene(self, now):
        """Спокойные переливы, пока зал заполняется: стена и контровые PAR медленно меняют
        рождественские цвета волной, K200 и Mini Spot звёздами медленно плывут по сцене.
        Фронт (на входящих людей) выключен, без строба и дыма."""
        sh, cfg = self.show, self.show.map.get("welcome") or {}
        x = now - self.welcome_t0
        k = min(1.0, x / max(0.1, float(cfg.get("fade_in", 4.0))))
        master = 0.0 if self.blackout else self.master
        pal = sh.palettes
        cols = [pal[c] for c in cfg.get("colors", ["DEEP_BLUE", "GOLD", "ROYAL", "WARM"]) if c in pal] or [pal["WARM"]]
        def mix(a, b, p):
            return {c: a.get(c, 0) + (b.get(c, 0) - a.get(c, 0)) * p for c in set(a) | set(b)}
        def cyc(pos):                       # плавный цикл по палитрам, pos — в «цветах»
            i = int(math.floor(pos)) % len(cols)
            return mix(cols[i], cols[(i + 1) % len(cols)], scurve(pos - math.floor(pos)))
        scene = {f: dict(v, dimmer=0.0) for f, v in to_scene(sh, sh.state(-1)).items()}
        step = float(cfg.get("color_step", 20.0))           # с на один цвет
        # стена (бары): медленная смена цвета, бары в противофазе, лёгкое дыхание
        w = cfg.get("wall", {})
        for j, f in enumerate(w.get("fixtures", ["bar1", "bar2"])):
            br = 1 + float(w.get("breathe", 0.15)) * math.sin(2 * math.pi * (x / 11.0 + j / 2))
            scene[f] = {"dimmer": float(w.get("level", 0.35)) * br * k * master, "color": cyc(x / step + j * len(cols) / 2)}
        # контровые PAR: волна слева направо и обратно, цвет смещён по приборам
        b = cfg.get("back", {})
        pars = b.get("fixtures", ["par1", "par2", "par3", "par4", "par5", "par6"])
        per, lo, hi = float(b.get("period", 14.0)), float(b.get("min", 0.05)), float(b.get("max", 0.28))
        for j, f in enumerate(pars):
            ph = j / max(1, len(pars) - 1) * float(b.get("spread", 0.5))
            wv = 0.5 + 0.5 * math.sin(2 * math.pi * (x / per - ph))
            scene[f] = {"dimmer": (lo + (hi - lo) * wv) * k * master, "color": cyc(x / step + 0.5 + j * 0.35)}
        # фронт: заливает пустую сцену цветом (смещён по фазе от стены)
        fr = cfg.get("front", {})
        for j, f in enumerate(fr.get("fixtures", [])):
            if f in scene:
                br = 1 + float(fr.get("breathe", 0.1)) * math.sin(2 * math.pi * (x / 9.0 + j / 4))
                scene[f] = {"dimmer": float(fr.get("level", 0.5)) * br * k * master,
                            "color": cyc(x / step + 1.0 + j * 0.25)}
        # головы (Michael 22.12: «чтобы достаточно активно по залу лучи бегали»): луч всё время в движении
        homes = getattr(sh, "homes", {})
        xs = x * self.welcome_speed
        for f, h in (cfg.get("heads") or {}).items():
            if f not in scene or not homes.get(f):
                continue
            d = dict(scene[f])
            d.update({k2: v for k2, v in h.items() if k2 in ("gobo", "gobo_rotation", "prism", "iris", "zoom", "focus", "color_wheel")})
            d.update(self.welcome_over.get(f, {}))          # «welcome gobo …» / «welcome rot …» на месте
            d["dimmer"] = float(h.get("level", 0.4)) * k * master
            wheel = h.get("wheel_cycle")
            if wheel:
                d["color_wheel"] = int(wheel[int(xs / float(h.get("wheel_step", 6))) % len(wheel)])
            pan, tilt = self._wl_aim(f, h, homes[f], xs)
            d["pan"], d["tilt"] = pan, tilt
            scene[f] = d
        for f in scene:
            if "dimmer" in scene[f]:
                scene[f]["dimmer"] = min(1.0, scene[f]["dimmer"] * self.welcome_gain)
        self.welcome_last = scene
        return scene

    # направление головы: pan/tilt (tilt от «вниз») ↔ вектор; так переезд между точками идёт по дуге, без разворотов
    @staticmethod
    def _wl_vec(pan, tilt):
        p, t = math.radians(pan), math.radians(tilt)
        return (math.sin(t) * math.cos(p), math.sin(t) * math.sin(p), math.cos(t))

    def _wl_aim(self, f, h, home, xs):
        mode = h.get("mode", "orbit")
        ph = float(h.get("phase", 0))
        if mode == "hall":
            # луч бегает по залу через наведённые точки людей (positions.yaml → spot, P_*), туда-обратно, не стоит на них
            path = self._wl_paths.get(f)
            if path is None:
                pts = {tuple(v[:2]) for kk, v in (self.show.pos.get(h.get("section", "spot")) or {}).items()
                       if kk.startswith(h.get("points", "P_")) and v}
                # почти отвесные точки (под фермой) пропускаем: у надира pan крутится слишком быстро;
                # порядок — по азимуту, начиная от стороны, противоположной сцене (home), то есть через зал
                hv = self._wl_vec(*home)
                haz = math.atan2(hv[1], hv[0])
                vecs = [self._wl_vec(*pt) for pt in pts]
                vecs = [v for v in vecs if math.degrees(math.acos(max(-1, min(1, v[2])))) >= float(h.get("min_tilt", 15))]
                vecs.sort(key=lambda v: (math.atan2(v[1], v[0]) - haz) % (2 * math.pi))
                cum = [0.0]
                for a, b in zip(vecs, vecs[1:]):
                    cum.append(cum[-1] + math.degrees(math.acos(max(-1, min(1, sum(i * j for i, j in zip(a, b)))))))
                # один способ записи (pan + сдвиг, ±tilt) на весь путь — тот, что целиком влезает в pan ±270
                azs, prev = [], None
                for a, b in zip(vecs, vecs[1:]):
                    for u in range(11):
                        v = [p_ + (q_ - p_) * u / 10 for p_, q_ in zip(a, b)]
                        az = math.degrees(math.atan2(v[1], v[0]))
                        if prev is not None:
                            az += 360 * round((prev - az) / 360)
                        azs.append(az)
                        prev = az
                marg = float(h.get("wobble", 4)) + 2
                opts = [(o + n * 360, sg) for o, sg in ((0, 1), (180, -1)) for n in (-2, -1, 0, 1, 2)
                        if all(abs(a_ + o + n * 360) <= 270 - marg for a_ in azs)] if azs else []
                o_s = min(opts, key=lambda c: abs(azs[0] + c[0] - home[0]) + abs(c[1] * 60 - home[1])) if opts else (0, 1)
                path = [vecs, cum, o_s, azs[0] if azs else 0.0]
                self._wl_paths[f] = path
                self._wl_pan[f] = path[3]
            vecs, cum, (off, sg), _az0 = path
            if len(vecs) >= 2 and cum[-1] > 1:
                L = cum[-1]
                sp = (xs * float(h.get("speed", 25)) + ph * L) % (2 * L)
                sp = sp if sp <= L else 2 * L - sp
                i = max(0, min(len(vecs) - 2, bisect.bisect_right(cum, sp) - 1))
                seg = cum[i + 1] - cum[i]
                u = (sp - cum[i]) / seg if seg > 0 else 0.0
                a, b = vecs[i], vecs[i + 1]
                om = math.radians(seg)
                if om > 1e-4:
                    wa, wb = math.sin((1 - u) * om) / math.sin(om), math.sin(u * om) / math.sin(om)
                else:
                    wa, wb = 1 - u, u
                v = [wa * p + wb * q for p, q in zip(a, b)]
                tilt = math.degrees(math.acos(max(-1, min(1, v[2] / (math.sqrt(sum(c * c for c in v)) or 1)))))
                az = math.degrees(math.atan2(v[1], v[0]))
                prev_az = self._wl_pan.get(f)
                prev_az = prev_az if isinstance(prev_az, float) else path[3]
                az += 360 * round((prev_az - az) / 360)               # без скачков: рядом с прошлым кадром
                self._wl_pan[f] = az
                wob = float(h.get("wobble", 4))
                return (az + off + wob * math.sin(2 * math.pi * xs / 3.1),
                        sg * (tilt + wob * 0.6 * math.sin(2 * math.pi * xs / 2.3)))
            else:
                mode, pan, tilt = "mirror", None, None
        if mode == "mirror":
            # нет точек в зале: зал — напротив сцены, то есть home, развёрнутый на 180° по pan
            per = float(h.get("period", 10))
            pan = home[0] + 180 + float(h.get("pan_amp", 35)) * math.sin(2 * math.pi * (xs / per + ph))
            tilt = float(h.get("tilt", home[1] - 12)) + float(h.get("tilt_amp", 12)) * math.sin(2 * math.pi * (xs / (per * 0.63) + ph))
        elif mode == "orbit":
            per = float(h.get("period", 40.0))
            return (home[0] + float(h.get("pan_amp", 12)) * math.sin(2 * math.pi * (xs / per + ph)),
                    home[1] + float(h.get("tilt_amp", 5)) * math.sin(4 * math.pi * (xs / per + ph)))
        # «живой» луч: поверх пути небольшая восьмёрка, чтобы и на поворотах не замирал
        wob = float(h.get("wobble", 4))
        pan += wob * math.sin(2 * math.pi * xs / 3.1)
        tilt += wob * 0.6 * math.sin(2 * math.pi * xs / 2.3)
        # одно и то же направление = (pan, tilt) = (pan ± 180, −tilt) = (pan ± 360, tilt). Берём вариант,
        # ближайший к прошлому кадру (сначала — к home), в пределах pan ±270, tilt ±135: голова не крутится лишнего
        ref = self._wl_pan.get(f, tuple(home))
        cands = [(pan + n * 360, tilt) for n in (-2, -1, 0, 1, 2)] + [(pan + 180 + n * 360, -tilt) for n in (-2, -1, 0, 1, 2)]
        cands = [c for c in cands if abs(c[0]) <= 270 and abs(c[1]) <= 135] or [(pan, tilt)]
        pan, tilt = min(cands, key=lambda c: abs(c[0] - ref[0]) + abs(c[1] - ref[1]))
        self._wl_pan[f] = (pan, tilt)
        return pan, tilt

    def _welcome_mix(self, scene, now):
        """Мягкий уход из встречи в шоу: приборы плавно перетекают; головы сперва гаснут на месте,
        потом загораются в своей точке (не ездят горящими)."""
        t0, ws, ln = self.welcome_out
        p = (now - t0) / ln if ln > 0 else 1.0
        if p >= 1:
            self.welcome_out = None
            return scene
        q = scurve(p)
        heads = set((self.show.map.get("welcome") or {}).get("heads") or {})
        out = dict(scene)
        for f in set(ws) | set(scene):
            a, b = ws.get(f), scene.get(f)
            if a is None or b is None:
                continue
            if f in heads:
                if p < 0.5:
                    out[f] = dict(a, dimmer=a.get("dimmer", 0) * (1 - scurve(p * 2)))
                else:
                    out[f] = dict(b, dimmer=b.get("dimmer", 0) * scurve(p * 2 - 1))
                continue
            d = dict(b)
            d["dimmer"] = a.get("dimmer", 0) + (b.get("dimmer", 0) - a.get("dimmer", 0)) * q
            if "color" in a and "color" in b:
                ca, cb = a["color"], b["color"]
                d["color"] = {c: ca.get(c, 0) + (cb.get(c, 0) - ca.get(c, 0)) * q for c in set(ca) | set(cb)}
            out[f] = d
        return out

    def _fog(self, scene):
        """Дым: по расписанию — только пока часы идут; вручную (fog 3) — всегда, кроме BLACKOUT."""
        cfg = self.show.map.get("fog") or {}
        fx = cfg.get("fixture")
        if not fx or fx not in self.engine.rig.fixtures or self.blackout or not self.fog_on:
            return
        now = time.monotonic()
        start = int(cfg.get("start", 80))
        peak, ramp, x_span = None, 1.5, 1e9
        if now < self.fog_until and self.fog_manual:
            peak, ramp = self.fog_manual
        t = self.last_t
        running = (self.mode == "clock" and self.clock_t0 is not None) or (self.mode == "lumen" and self.ls_playing)
        if peak is None and t is not None and running and not self.hold and not self.alarm:
            for a, b, _, pk, rp in self.show.fog_spans:
                if a <= t < b:
                    peak, ramp, x_span = pk, rp, t - a
                    g = getattr(self, "fog_gain", 1.0)     # 26.12: «fog 50%» — тише/меньше по расписанию на месте
                    if g <= 0:
                        peak = None
                    elif g != 1.0 and pk > start:
                        peak = int(round(start + (pk - start) * g))
                    break
        on = peak is not None
        if on:
            if not getattr(self, "_fog_was", False):
                self._fog_on_mono = now
                self._log("ДЫМ")
            # плавный старт: от start до пика; разгон считается и от начала выпуска, и от включения
            # (если часы прыгнули в середину выпуска — машина всё равно стартует с минимума)
            x = min(x_span, now - self._fog_on_mono)
            # 23.12 (Michael): «старт дыма везде максимально плавным» — S-кривая (нулевой наклон в начале)
            lvl = peak if peak <= start or ramp <= 0 else start + (peak - start) * scurve(min(1.0, x / ramp))
            scene[fx] = {"dimmer": 1.0, "raw": {"fog": int(round(lvl))}}
        self._fog_was = on

    def _announce(self, t):
        i = self.show.cue_index(t)
        if i != self.last_cue_idx:
            self.last_cue_idx = i
            if i >= 0:
                c = self.show.timed[i]
                nxt = self.show.timed[i + 1] if i + 1 < len(self.show.timed) else None
                tail = f" | след. {nxt['id']} через {nxt['time'] - t:.1f} с" if nxt else " | последний"
                self.say(f"▶ {c['id']:6} {fmt(c['time'])}  {c['note']}{tail}")
                if "SPOT" in c["state"] and not self.show.map["spot_head"].get("fixture"):
                    self.say(f"   🔦 голова в зал: {c['state']['SPOT']} (головы пока нет)")
        sg = self.show.video.active(t)
        vid = sg["id"] if sg else None
        if vid != getattr(self, "last_video", None):
            self.last_video = vid
            if sg:
                self.say(f"   🎬 ВИДЕО {sg['id']} ({sg['clip']}) до {fmt(sg['t1'])}: контровой в цвете клипа, пульсы")
        hints = self.show.hint_at(t)
        for g, (lvl, cid) in hints.items():
            if self.last_hints.get(g) != (lvl, cid):
                if self.last_hints or lvl > 0:
                    self.say(f"   ⚠ ВРУЧНУЮ: {self.show.map['no_fixture'][g]} → {int(lvl * 100)} %  ({cid})")
        self.last_hints = hints

    def loop(self):
        while not self._stop.is_set():
            t0 = time.monotonic()
            try:
                self.frame()
            except Exception as e:  # никогда не гасим сцену из-за ошибки
                self.hold = True
                self.say(f"!!! ОШИБКА: {e!r} → HOLD, свет держится. Команда h — отпустить.")
            if self.ls_watch and t0 - self.ls_watch_t >= 1.0:
                self.ls_watch_t = t0
                try:
                    print(self.lumen_status(), flush=True)
                except Exception:
                    pass
            time.sleep(max(0.0, 1 / 30 - (time.monotonic() - t0)))

    # --- команды -------------------------------------------------------------
    def jump_to(self, t):
        """Прямой переход к времени mp3: состояние света считается заново для этой точки (≈0,3 с без щелчка)."""
        with self.lock:
            self.overlay_cue = None
            if self.mode != "clock":
                running = self.mode == "man" or self.clock_t0 is not None
                self.mode = "clock"
                self.clock_t0 = time.monotonic() if running else None
            self.last_cue_idx = None          # объявить сигнал, в который попали
            self.clock_set(t, fade=0.3)
        i = self.show.cue_index(t)
        sg = self.show.video.active(t)
        self.say(f"⏩ часы → {fmt(t)}  (сигнал {self.show.timed[i]['id'] if i >= 0 else '—'}"
                 + (f", видео {sg['id']}" if sg else "") + ")"
                 + ("" if self.clock_t0 else "  [часы стоят: p — пустить]"))

    def go_to(self, idx):
        idx = max(0, min(idx, len(self.show.timed) - 1))
        with self.lock:
            self.smooth(0.3)
            self.mode, self.man_index, self.man_start = "man", idx, time.monotonic()
            self.overlay_cue, self.last_cue_idx = None, None
            # GO начинает сигнал заново: стартовое значение = как в таймлайне перед ним
            self.blend_from = None

    def command(self, cmd: str):
        c = cmd.strip()
        low = c.lower()
        sh = self.show
        if self.sermon is not None:              # строкой (страница симулятора): клавиши проповеди + Enter
            from sermon import split_keys
            for k in split_keys(c) or ["enter"]:
                if not self.sermon_press(k):
                    return
            print(self.sermon_status(), flush=True)
            return
        if getattr(self.engine.driver, "simulated", False) and low.split()[:1] in (["calib"], ["aim"]):
            self.say("в симуляторе calib/aim выключены: они перезаписали бы positions.yaml. Наводка — только на месте.")
            return
        if low == "":
            if self.mode == "man":
                self.go_to(self.man_index + 1)
            else:
                self.print_status()
        elif low.startswith("start"):
            n = low[5:].strip()
            if n.isdigit():
                for k in range(int(n), 0, -1):
                    print(f"   {k}…", flush=True)
                    time.sleep(1)
                print("   ПУСК!", flush=True)
            start_at = float(sh.map.get("mp3_offset", 0.0))
            self.clock_set(start_at if self.clock_base < 0 or self.mode != "clock" else self.clock_base, run=True)
            self.say(f"часы пошли с {fmt(self.clock_now())}")
        elif low == "p" and self.mode == "clock":
            if self.clock_t0 is None:
                self.clock_set(self.clock_now(), run=True)
                self.say(f"часы продолжили с {fmt(self.clock_now())}")
            else:
                self.clock_set(self.clock_now(), run=False)
                self.say(f"часы на паузе на {fmt(self.clock_now())} — свет держится")
        elif self.mode == "lumen" and low[:1] in "+-" and low[1:].replace(".", "", 1).isdigit():
            self.ls_nudge += float(low)
            self.say(f"LumenStage: свет сдвинут на {self.ls_nudge:+.2f} с относительно видео (lumen 0 — сброс)")
        elif low[:1] in "+-" and low[1:].replace(".", "", 1).isdigit():
            self.clock_set(self.clock_now() + float(low))
            self.say(f"часы {low} с → {fmt(self.clock_now())}")
        elif (low.startswith("t ") and low[2:].strip()[:1].isdigit()) or (
                ":" in low and low.lstrip("=").strip()[:1].isdigit()):
            self.jump_to(parse_time(low[2:] if low.startswith("t ") else low.lstrip("=")))
        elif low == "clock":
            t = self.last_t if self.last_t is not None and self.last_t >= 0 else -1.0
            self.clock_set(t, run=False)
            self.say(f"режим часов, стоят на {fmt(t)}; p — пустить")
        elif self.mode == "clock" and (low.startswith("=") or low.startswith("q") or low[:1].isdigit()):
            want = c.lstrip("=").strip().upper().lstrip("Q")
            q = next((q for q in sh.timed if q["id"].upper().lstrip("Q") == want), None)
            if q is None:
                self.say(f"нет сигнала {c}")
            else:
                self.clock_set(q["time"], run=None)
                self.say(f"часы → {q['id']} ({fmt(q['time'])})" + ("" if self.clock_t0 else "  [стоят: p — пустить]"))
        elif low == "b" and self.mode == "clock":
            i = sh.cue_index(self.clock_now() - 0.5)
            self.clock_set(sh.timed[max(0, i)]["time"])
            self.say(f"часы → {sh.timed[max(0, i)]['id']}")
        elif low == "b":
            self.go_to(self.man_index - 1 if self.mode == "man" else max(0, (self.last_cue_idx or 0) - 1))
        elif low == "tc":
            with self.lock:
                self.smooth(1.0)
                self.mode, self.overlay_cue = "tc", None
            self.say("режим TC: свет за Logic" + ("" if self.mtc and self.mtc.port_name else
                                                 "  (!) таймкод выключен/недоступен (midi.enabled в rig_map.yaml)"))
        elif low == "lumen" or low == "lumen 0":
            if low == "lumen 0":
                self.ls_nudge = 0.0
            if self.lumen is None or not self.lumen.ok:
                cfg = sh.map.get("lumenstage") or {}
                self.lumen = LumenClock(int(cfg.get("port", 7778)), str(cfg.get("host", "0.0.0.0")))
                if not self.lumen.ok:
                    self.say(f"LumenStage: {self.lumen.error}. Режим не включён, свет как был ({self.mode}).")
                    self.lumen = None
                    return
                self.say(f"LumenStage: слушаю OSC на {self.lumen.host}:{self.lumen.port} ({'/lumenstage/video'})")
            with self.lock:
                if self.mode != "lumen":
                    self.smooth(1.0)
                    self.ls_base, self.ls_t0, self.ls_jumps, self.ls_state, self.ls_link = None, None, None, None, None
                    self.ls_playing = False
                self.mode, self.overlay_cue = "lumen", None
            self.say("режим LUMEN: свет идёт за видео LumenStage (clock — назад к своим часам; lw — строка состояния)")
        elif low == "full" or low.startswith("full "):
            arg = c[4:].strip()
            if not arg:
                self.say("full: " + (", ".join(self.full) if self.full else "ничего") + "  (full cob3 — вкл/выкл, full off — снять все)")
            elif arg.lower() == "off":
                with self.lock:
                    self.full = []
                self.say("full: все приборы вернулись к шоу")
            else:
                try:
                    names = [f.name for f in self.engine.rig.resolve(arg)]
                except KeyError:
                    self.say(f"нет прибора/группы '{arg}'. Приборы: {', '.join(sorted(self.engine.rig.fixtures))}")
                    return
                names = [n for n in names if n != (sh.map.get("fog") or {}).get("fixture", "fog")]
                with self.lock:
                    if all(n in self.full for n in names):
                        self.full = [n for n in self.full if n not in names]
                        self.say(f"full {arg}: выкл — {', '.join(names)} снова по шоу")
                    else:
                        self.full += [n for n in names if n not in self.full]
                        self.say(f"full {arg}: {', '.join(names)} на 100 % поверх шоу (ещё раз full {arg} — выкл)")
        elif low == "nwheel" or low.startswith("nwheel "):
            # 24.12 (Michael): Mini Spot на Оповідача — оранжевым, в тон K200. Слот колеса подобрать на месте.
            arg = low[6:].strip()
            nf = sh.map.get("narr_follow") or {}
            key = nf.get("beam_color", "WHITE")
            slots = sh.map.setdefault("beam_slots", {})
            steps = [0, 19, 38, 56, 75, 93, 112, 130]
            if arg == "off":
                self.nwheel_test = False
                self.say(f"nwheel: проверка выкл; Оповідач лучом Mini Spot — колесо {slots.get(key, 0)} ({key})")
                return
            if arg == "":
                cur = int(slots.get(key, 0))
                v = steps[(steps.index(cur) + 1) % len(steps)] if (self.nwheel_test and cur in steps) else cur
            else:
                try:
                    v = max(0, min(139, int(arg)))
                except ValueError:
                    self.say("nwheel — следующий цвет, nwheel 56 — значение колеса 0–139, nwheel off — выкл")
                    return
            slots[key] = v
            self.nwheel_test = True
            try:
                _save_local("beam_slots", {key: v})
                saved = "сохранено"
            except OSError as e:
                saved = f"НЕ сохранено: {e}"
            self.say(f"nwheel: Mini Spot на Оповідаче, колесо {v} ({saved}); "
                     f"nwheel — следующий, nwheel {v + 4} — точнее, nwheel off — выкл")
        elif low == "kgobo" or low.startswith("kgobo "):
            # 26.12 (Michael): в переезде «окон» нужно гобо «много мелких кружков по окружности» — подобрать на приборе
            arg = low[5:].strip()
            g = sh.map.setdefault("glide", {})
            slots = [int(x) for x in ((sh.map.get("welcome") or {}).get("heads", {}).get("k200", {}).get("gobo_slots")
                                      or [30, 60, 90, 120, 150, 175, 195])]
            if arg == "off":
                self.kgobo_test = None
                self.say(f"kgobo: проверка выкл; в «окнах» гобо {g.get('gobo', 30)}, призма {g.get('prism', 210)}")
                return
            if arg == "prism":
                g["prism"] = 0 if int(g.get("prism", 210)) else 210
                _save_local("glide", {"prism": g["prism"]})
                self.say(f"kgobo: призма в переезде {'ВКЛ (4 копии, медленно по часовой)' if g['prism'] else 'ВЫКЛ'} (сохранено)")
                return
            if arg.startswith("rot"):                 # kgobo rot — следующая скорость вращения, kgobo rot 200 — точно
                steps = [130, 150, 170, 200, 220, 240, 100]
                cur = int(g.get("gobo_rotation", 200))
                try:
                    v = max(0, min(255, int(arg.split()[1]))) if len(arg.split()) > 1 else \
                        steps[(steps.index(cur) + 1) % len(steps)] if cur in steps else steps[0]
                except ValueError:
                    self.say("kgobo rot — следующая скорость вращения гобо, kgobo rot 200 — точно (0–255), kgobo rot 0 — стоп")
                    return
                g["gobo_rotation"] = v
                if self.kgobo_test is None:
                    self.kgobo_test = int(g.get("gobo", 30))
                _save_local("glide", {"gobo_rotation": v})
                self.say(f"kgobo: вращение гобо {v} (сохранено); kgobo rot — следующее, kgobo rot {v + 10} — точнее")
                return
            if arg.startswith("focus") or arg.startswith("zoom"):   # kgobo focus 160 / kgobo zoom 200 — резкость рисунка
                key = "cloud_focus" if arg.startswith("focus") else "spread_zoom"
                try:
                    v = max(0, min(255, int(arg.split()[1])))
                except (IndexError, ValueError):
                    self.say("kgobo focus 160 — фокус кружков, kgobo zoom 200 — зум (0–255)")
                    return
                g[key] = v
                if self.kgobo_test is None:
                    self.kgobo_test = int(g.get("gobo", 30))
                _save_local("glide", {key: v})
                self.say(f"kgobo: {'фокус' if key == 'cloud_focus' else 'зум'} {v} (сохранено)")
                return
            if arg.startswith("f"):                   # kgobo f60 — колесо ФИКСИРОВАННЫХ гобо (вращающееся — открыто)
                try:
                    curf = int(g.get("gobo_fixed", 0))
                    v = (slots[(slots.index(curf) + 1) % len(slots)] if curf in slots else slots[0]) if arg == "f" \
                        else max(0, min(255, int(arg[1:])))
                except ValueError:
                    self.say("kgobo f60 — фиксированное гобо 60, kgobo f0 — убрать")
                    return
                g["gobo_fixed"], self.kgobo_test = v, v
                if v:
                    g["gobo"] = 0
                _save_local("glide", {"gobo_fixed": v, "gobo": g.get("gobo", 30)})
                self.say(f"kgobo: фиксированное гобо {v}" + (" (вращающееся — открыто)" if v else "") + " — сохранено")
                return
            cur = int(g.get("gobo", 30))
            if arg == "":
                v = slots[(slots.index(cur) + 1) % len(slots)] if (self.kgobo_test is not None and cur in slots) else cur
            else:
                try:
                    v = max(0, min(255, int(arg)))
                except ValueError:
                    self.say("kgobo — следующее гобо, kgobo 60 — точно, kgobo prism — призма вкл/выкл, kgobo off — выкл")
                    return
            g["gobo"], g["gobo_fixed"] = v, 0
            self.kgobo_test = v
            try:
                _save_local("glide", {"gobo": v, "gobo_fixed": 0})
                saved = "сохранено"
            except OSError as e:
                saved = f"НЕ сохранено: {e}"
            n = slots.index(v) + 1 if v in slots else "?"
            self.say(f"kgobo: K200 на K_NARR, вращающееся гобо {v} (№{n} из {len(slots)}, {saved}); "
                     f"kgobo — следующее, kgobo {v + 5} — точнее, kgobo prism — призма, kgobo off — выкл")
        elif low.startswith("glide ") and low[6:].strip().isdigit():
            v = max(0, min(100, int(low[6:].strip())))
            sh.map.setdefault("glide", {})["level_travel"] = v / 100
            _save_local("glide", {"level_travel": v / 100})
            self.say(f"glide: яркость луча в переезде «окон» {v} % (сохранено)")
        elif low in ("glide", "glide on", "glide off"):
            # 26.12: переезд луча K200 по «окнам» облаком кружков (rig_map glide) — вкл/выкл на месте
            on = (low == "glide on") or (low == "glide" and not sh.glides)
            with self.lock:
                sh.glides = build_glides(sh) if on else []
            self.say("glide: " + ("ВКЛ — в «окнах» луч K200 переезжает горящим (кружки → точка на человеке)" if on
                                  else "ВЫКЛ — «окна» как раньше: луч гаснет и переезжает в темноте"))
        elif low == "lw":
            self.ls_watch = not self.ls_watch
            self.say("строка LumenStage раз в секунду ВКЛ (lw — выкл)" if self.ls_watch else "строка LumenStage ВЫКЛ")
        elif low == "man":
            with self.lock:
                i = sh.cue_index(self.last_t) if self.last_t is not None else -1
                self.mode, self.man_index = "man", i
                if i >= 0:
                    self.man_start = time.monotonic() - (self.last_t - sh.timed[i]["time"])
            self.say(f"ручной режим, текущий {sh.timed[i]['id'] if i >= 0 else '—'}; Enter = GO")
        elif low == "h":
            with self.lock:
                self.hold = not self.hold
                if not self.hold:
                    self.smooth(2.0)
            self.say("HOLD" if self.hold else "HOLD отпущен (переход 2 с)")
        elif low == "song" or low.startswith("song "):
            parts = low.split()
            ids = list(self.songs())
            if len(parts) == 1:
                self.say("песни: " + ", ".join(f"{k} — «{v['cfg'].get('title', k)}» {fmt(v['dur'])}" for k, v in self.songs().items())
                         + ".  song ИМЯ — старт сейчас; song ИМЯ 1:20 — с 1:20; song off — стоп")
                return
            with self.lock:
                if parts[1] == "off":
                    if self.song and self.last_scene:
                        self.welcome_out = (time.monotonic(), self.last_scene, 3.0)
                    self.song = None
                    self.say("песня выкл — назад к свету постановки (3 с)")
                    return
                sid = parts[1] if parts[1] in ids else next((k for k in ids if k.startswith(parts[1])), None)
                if sid is None:
                    self.say(f"нет песни «{parts[1]}». Есть: {', '.join(ids)}")
                    return
                frm = 0.0
                if len(parts) > 2:
                    try:
                        frm = sum(float(v) * 60 ** i for i, v in enumerate(reversed(parts[2].split(":"))))
                    except ValueError:
                        pass
                if self.last_scene:
                    self.welcome_out = (time.monotonic(), self.last_scene, 1.5)
                self.welcome_t0 = None
                self.song = (sid, time.monotonic(), frm)
                self.say(f"ПЕСНЯ {sid} «{self.songs()[sid]['cfg'].get('title', sid)}» — свет пошёл с {fmt(frm)} "
                         "(запускайте одновременно с плейбеком; song off — стоп)")
        elif low in ("general", "общая", "general off") or low.startswith("general "):
            with self.lock:
                parts = low.split()
                if len(parts) == 2 and parts[1] != "off":
                    try:
                        self.general_gain = max(0.0, min(1.2, float(parts[1]) / 100))
                        self.say(f"ОБЩАЯ сцена: яркость {int(self.general_gain * 100)} % от настройки")
                    except ValueError:
                        self.say("general — вкл/выкл общую сцену;  general 90 — её яркость 90 %")
                    return
                was_on = self.general is not None and self.general[0]
                turn_on = not was_on and low != "general off"
                if turn_on or was_on:
                    self.general = (turn_on, time.monotonic())
                ln = float((sh.map.get("general") or {}).get("fade", 3.0))
                self.say(f"ОБЩАЯ сцена ВКЛ (переход {ln:g} с). Выключить: general" if turn_on
                         else f"ОБЩАЯ сцена ВЫКЛ — назад к текущему свету за {ln:g} с")
        elif low in ("sermon", "проповедь", "проповідь"):
            self.sermon_start()
        elif low.split()[:1] in (["live"], ["лайв"]):
            self.live_start((low.split() + [None])[1])
        elif low.startswith("welcome gobo") or low.startswith("welcome rot"):
            # 23.12 (Michael): K200 во встрече — «мелкие кружочки по кругу» и вращение; слот на колесе подбирается на месте
            hc = ((sh.map.get("welcome") or {}).get("heads") or {}).get("k200") or {}
            ov = self.welcome_over.setdefault("k200", {})
            parts = low.split()
            key = "gobo" if parts[1] == "gobo" else "gobo_rotation"
            cur = int(ov.get(key, hc.get(key, 0)))
            if len(parts) > 2:
                try:
                    ov[key] = max(0, min(255, int(parts[2])))
                except ValueError:
                    self.say("welcome gobo 60 — гобо K200 = 60;  welcome gobo — следующее;  welcome rot 90 — вращение")
                    return
            elif key == "gobo":
                slots = [int(g) for g in hc.get("gobo_slots", [30, 60, 90, 120, 150, 175, 195])]
                ov[key] = next((g for g in slots if g > cur), slots[0])
            else:
                ov[key] = 0 if cur else int(hc.get("gobo_rotation", 90) or 90)
            self.say(f"ВСТРЕЧА: K200 {'гобо' if key == 'gobo' else 'вращение гобо'} = {ov[key]}"
                     f"  (понравилось — запишу в rig_map → welcome → k200)")
        elif low.startswith("welcome ") and low != "welcome off":
            v = low.split()[1]
            try:
                if v.startswith("x"):
                    self.welcome_speed = max(0.2, min(4.0, float(v[1:])))
                    self.say(f"ВСТРЕЧА: скорость лучей ×{self.welcome_speed:g}")
                else:
                    self.welcome_gain = max(0.0, min(2.0, float(v) / 100))
                    self.say(f"ВСТРЕЧА: яркость {int(self.welcome_gain * 100)} %")
            except ValueError:
                self.say("welcome 80 — яркость встречи 80 %;  welcome x1.5 — лучи в 1,5 раза быстрее")
        elif low in ("welcome", "welcome off", "встреча"):
            with self.lock:
                if self.welcome_t0 is None and low != "welcome off":
                    self.welcome_out = None
                    self.welcome_t0 = time.monotonic()
                    self.say("ВСТРЕЧА: свет и лучи по залу, пока зал заполняется. Уйдёт сама в начало постановки "
                             "по start (или по play в LumenStage, если включён lumen). Выключить: welcome off")
                else:
                    self._welcome_stop("по команде (переход 3 с)")
        elif low in ("pre", "bows", "gifts"):
            cue = sh.manual[low.upper()]
            with self.lock:
                if self.last_state is None:
                    self.last_state = sh.state(-1)
                self.overlay_cue = (cue, time.monotonic())
                if self.mode == "man" and self.man_index < 0:
                    pass
            self.say(f"▶ {cue['id']}: {cue['note']}")
            for g in ("HOUSE",):
                if g in cue["state"]:
                    self.say(f"   ⚠ ВРУЧНУЮ: {sh.map['no_fixture'][g]} → {cue['state'][g]} %")
        elif low == "alarm":
            with self.lock:
                self.alarm = not self.alarm
                if self.alarm:
                    self.blend_from = None
                else:
                    self.smooth(2.0)
            self.say("!!! ТРЕВОГА: всё белое. ВКЛЮЧИТЕ СВЕТ В ЗАЛЕ. (alarm — отмена)" if self.alarm else "тревога снята")
        elif low in ("fx", "fx off", "fx on"):
            self.fx_on = (low == "fx on") or (low == "fx" and not self.fx_on)
            self.say("эффекты ВКЛ" if self.fx_on else "эффекты ВЫКЛ (только сигналы)")
        elif low in ("pulse", "pulse on", "pulse off"):
            sh.pulses_on = (low == "pulse on") or (low == "pulse" and not sh.pulses_on)
            self.say("пульсы видео ВКЛ" if sh.pulses_on else "пульсы видео ВЫКЛ (контровой держит base)")
        elif low.startswith("pg "):
            sh.pulse_gain = max(0.0, min(1.5, float(low[3:]) / 100))
            self.say(f"сила пульсов {int(sh.pulse_gain * 100)} %")
        elif low == "fog":
            self.fog_on = not self.fog_on
            self.say("дым ВКЛ" if self.fog_on else "дым ВЫКЛ (по расписанию и вручную)")
        elif low.startswith("fog ") and low.rstrip().endswith("%"):
            try:
                g = max(0, min(200, int(low[4:].strip().rstrip("%")))) / 100
            except ValueError:
                self.say("fog 50% — дым по расписанию слабее (выше минимума 80 — вдвое), fog 0% — без расписания, fog 100% — как задано")
                return
            self.fog_gain = g
            self.say(f"дым по расписанию: {int(g * 100)} % от заданного (ручной fog N — как есть)")
        elif low.startswith("fog "):
            try:
                parts = low[4:].split()
                n = max(0.5, min(30.0, float(parts[0])))
                fc = sh.map.get("fog") or {}
                lvl = int(parts[1]) if len(parts) > 1 else int(fc.get("value", 255))
                lvl = max(1, min(255, lvl))
                self.fog_manual = (lvl, float(fc.get("ramp", 4.0)))
                self.fog_until = time.monotonic() + n
                self._fog_was = False   # ручной выпуск всегда с плавного старта
                self.say(f"дым вручную {n:g} с, до {lvl} (старт с {int(fc.get('start', 80))})")
            except (ValueError, IndexError):
                self.say("fog 3 — дым на 3 с;  fog 5 100 — 5 с на уровне 100")
        elif low == "bo":
            self.blackout = not self.blackout
            self.say("BLACKOUT" if self.blackout else "blackout снят")
        elif low.startswith("m "):
            self.master = max(0.0, min(1.0, float(low[2:]) / 100))
            self.say(f"master {int(self.master * 100)} %")
        elif low == "s":
            self.print_status(full=True)
        elif low == "list":
            for c in sh.cues:
                print(f"  {c['id']:6} {fmt(c['time'])}  {c['note'][:80]}")
        elif low.startswith("calib"):
            self.calib(c[5:].strip())
        elif low.startswith("aim"):
            self.aim(c[3:].strip().upper() or "SOURCE")
        else:
            want = c.upper().lstrip("Q")
            idx = next((i for i, q in enumerate(sh.timed) if q["id"].upper().lstrip("Q") == want), None)
            if idx is None:
                self.say(f"не понял '{c}'")
            else:
                self.go_to(idx)

    def print_status(self, full=False):
        t = self.last_t
        i = self.show.cue_index(t) if t is not None else -1
        nxt = self.show.timed[i + 1] if i + 1 < len(self.show.timed) else None
        print(f"[{self.status}] t={fmt(t)}  сейчас {self.show.timed[i]['id'] if i >= 0 else '—'}"
              f"  след. {nxt['id'] + ' через %.1f с' % (nxt['time'] - t) if nxt and t is not None else '—'}"
              f"  master {int(self.master * 100)}%  MTC: {(self.mtc.port_name or self.mtc.error) if self.mtc else 'выкл'}")
        if self.lumen is not None or self.mode == "lumen":
            print("   " + self.lumen_status())
        if self.full:
            print("   full (100 % поверх шоу): " + ", ".join(self.full))
        if full and self.last_state:
            for g, v in sorted(self.last_state.items()):
                if not g.startswith("_") and v[0] > 0.005:
                    print(f"   {g:9} {int(v[0] * 100):3d} %")
            print(f"   луч @ {self.last_state['_beam_pos']}   голова в зал @ {self.last_state.get('_spot_pos')}"
                  + ("" if self.show.map["spot_head"].get("fixture") else " (головы нет — только подсказка)"))
            if self.last_state.get("_video"):
                vid, lvl, env = self.last_state["_video"]
                print(f"   видео {vid}: контровой {int(lvl * 100)} %  пульсы {'вкл' if self.show.pulses_on else 'ВЫКЛ'}"
                      f" {int(self.show.pulse_gain * 100)} %")

    def aim(self, name):
        """Навести точку; Enter — сохранить. В calib: n — пропустить, b — назад, q — закончить.
        У K200 ещё зум/ирис/фокус — сохраняются в точке. Возвращает 'ok'/'skip'/'back'/'quit'."""
        base = name.split(".")[0]
        sect = ("spot" if base in SPOT_POSITIONS or base.startswith("K_") or base in self.show.pos.get("spot", {})
                else "beam")
        fx = self.show.map["spot_head"]["fixture"] if sect == "spot" else self.show.map["beam"]
        if not fx:
            self.say("Головы в зал пока нет (spot_head.fixture в rig_map.yaml)")
            return "skip"
        fix = self.engine.rig.fixtures.get(fx)
        has_opt = [o for o in OPTICS if fix is not None and o in fix.types]
        self.show.pos.setdefault(sect, {})
        # старт: своя точка → та же точка в другой сцене (последняя наведённая) → общая → home прибора
        same = [v for k, v in self.show.pos[sect].items() if k.split(".")[0] == base and v is not None]
        start = list(self.show.pos[sect].get(name) or (same[-1] if same else None)
                     or getattr(fix, "home", None) or [0, 0])
        pan, tilt = start[:2]
        opt = dict(OPTICS_DEFAULT)
        opt.update(dict(zip(OPTICS, start[2:5])))
        was = self.hold
        self.hold = True
        inv = getattr(fix, "aim_invert", set())
        print(f"Наводка {name} ({fx}). a/d pan, w/s tilt (2°, заглавные 10°), точно 0,5°: [ ] pan, - = tilt"
              + (". z/x зум, i/o ирис (уже/шире), f/g фокус (15, заглавные 60)" if has_opt else "")
              + ". Enter — сохранить, b — назад, n — пропуск, q — стоп")
        while True:
            st = {"dimmer": 0.7, "pan": pan, "tilt": tilt, "color_wheel": 0, "gobo": 0,
                  "auto_mode": 0, "control": 0, "color": "white"}
            st.update({o: opt[o] for o in has_opt})
            self.engine.apply({fx: st}, fade=0)
            extra = "".join(f" {o}={opt[o]}" for o in has_opt)
            k = input(f"  {name}: pan={pan:g} tilt={tilt:g}{extra} > ").strip()
            if not k:
                break
            if k.lower() in ("n", "q", "b"):
                self.hold = was
                return {"n": "skip", "q": "quit", "b": "back"}[k.lower()]
            for ch in k:
                step = 10 if ch.isupper() else 2
                c = ch.lower()
                pan += (-1 if "pan" in inv else 1) * {"a": -step, "d": step}.get(c, 0)
                tilt += (-1 if "tilt" in inv else 1) * {"w": step, "s": -step}.get(c, 0)
                pan += (-1 if "pan" in inv else 1) * {"[": -0.5, "]": 0.5}.get(ch, 0)     # точно: 0,5°
                tilt += (-1 if "tilt" in inv else 1) * {"=": 0.5, "-": -0.5}.get(ch, 0)
                ostep = 60 if ch.isupper() else 15
                for o, (minus, plus) in (("zoom", "zx"), ("iris", "oi"), ("focus", "fg")):
                    if o in has_opt and c in (minus, plus):
                        opt[o] = max(0, min(255, opt[o] + (ostep if c == plus else -ostep)))
        self.show.pos[sect][name] = [pan, tilt] + [opt[o] for o in OPTICS] if has_opt else [pan, tilt]
        # в файле — в порядке сценария (как в calib), остальные (общие без номера сцены) — в конце
        order = {k: i for i, (_, k, _) in enumerate(self.show.aim_points())}
        for sc in self.show.pos:
            d = self.show.pos[sc] or {}
            self.show.pos[sc] = dict(sorted(d.items(), key=lambda kv: order.get(kv[0], len(order))))
        with open(os.path.join(DIR, "positions.yaml"), "w", encoding="utf-8") as f:
            f.write("# Позиции: beam = Mini Spot, spot = голова в зал (K200). [pan, tilt]; у K200 [pan, tilt, zoom, iris, focus];\n"
                    "# null = ещё не наведено → home прибора. Наводить: calib / aim ИМЯ в шоу.\n")
            yaml.safe_dump(self.show.pos, f, allow_unicode=True, default_flow_style=None, sort_keys=False)
        self.say(f"сохранено: {sect}.{name} = {self.show.pos[sect][name]}")
        self.hold = was
        return "ok"

    def calib(self, start=""):
        """Пройти все точки луча и головы по порядку спектакля: свет встаёт как в сцене, наводим, Enter; b — назад."""
        pts = self.show.aim_points()
        if start:
            pts = [p for p in pts if p[1].upper().startswith(start.upper())] or pts
        print(f"Калибровка: {len(pts)} точек. Enter — сохранить, b — назад, n — пропустить, q — закончить.")
        k = 0
        while 0 <= k < len(pts):
            sect, key, cue = pts[k]
            if cue is not None:
                idx = next(i for i, q in enumerate(self.show.timed) if q is cue)
                self.go_to(idx)
                time.sleep(min(3.0, cue["fade"] + 0.5))
            who = "голова в зал" if sect == "spot" else "луч Mini Spot"
            print(f"\n[{k + 1}/{len(pts)}] {key} — {who}" + (f", {cue['id']} сц.{cue['scene']}: {cue['note'][:70]}" if cue else ", Оповідач"))
            r = self.aim(key)
            if r == "quit":
                break
            if r == "back":
                if k == 0:
                    print("  это первая точка")
                k = max(0, k - 1)
                continue
            k += 1
        self.say("калибровка закончена; позиции — shows/christmas_tc/positions.yaml")


def _fit_to_rig(show, rig):
    """Оставить в группах только приборы текущего патча (ферма отдельно, сцена отдельно, всё вместе)."""
    have = set(rig.fixtures)
    if getattr(rig, "groups", None):         # группы эффектов (cobs, pars, heads…) — из того патча, что запущен
        show.effects.patch_groups = dict(rig.groups)
        for e in show.effects.items:
            e["fixtures"] = show.effects.fixtures(e.get("target"))
    show.homes = {n: tuple(f.home) for n, f in rig.fixtures.items() if f.home}
    gone = sorted({f for g in show.map["groups"].values() for f in g} - have)
    for g in show.map["groups"]:
        show.map["groups"][g] = {f: k for f, k in show.map["groups"][g].items() if f in have}
    if show.map["spot_head"].get("fixture") not in have:
        show.map["spot_head"]["fixture"] = None
    if show.map.get("beam") not in have:
        print(f"⚠ луча {show.map.get('beam')} нет в патче — луч не работает")
    if gone:
        print("В этом патче нет:", ", ".join(gone), "— их часть шоу пропускается")
    print("Голова в зал:", show.map["spot_head"]["fixture"] or "нет (подсказки)")


def main(engine):
    show = Show()
    _fit_to_rig(show, engine.rig)
    for e in show.errors:
        print("ОШИБКА:", e)
    if show.errors:
        print("В списке сигналов ошибки — исправьте (python shows/christmas_tc.py check).")
        return
    print(__doc__.split("Команды в шоу")[1])
    print(f"Таймлайн: {show.source or 'approx_time'}; сигналов: {len(show.timed)} + ручных {len(show.manual)}")
    r = Runner(engine, show)
    if hasattr(engine.driver, "attach"):          # симулятор (--sim): страница двигает часы и шлёт команды
        engine.driver.attach(r)
    print("Режим ЧАСОВ. До начала: pre (предпоказ). Старт фонограммы: start (или start 3 с отсчётом).")
    th = threading.Thread(target=r.loop, daemon=True)
    th.start()
    try:
        while True:
            cmd = input("> ")
            if cmd.strip().lower() == "q" and r.sermon is None:
                if input("Выйти? Свет погаснет. (y/n) ").strip().lower() == "y":
                    break
                continue
            try:
                r.command(cmd)
                if r.sermon is not None and sys.stdin.isatty():
                    r.sermon_keys()
            except Exception as e:
                r.say(f"ошибка команды: {e!r}")
    finally:
        r._stop.set()
        th.join(timeout=1)
        r._sermon_close(r.sermon)
        if r.mtc:
            r.mtc.close()
        if r.lumen:
            r.lumen.close()


# ============================ БЕЗ СВЕТА: check / sheet / at ===================

def build_line_ends():
    """Концы реплик по реальному звуку: stems/lines/<дорожка>/NNN <Герой>.wav, файл начинается в start − 0,05 с,
    конец = последнее окно 10 мс громче −45 dBFS. Результат — shows/christmas_tc/data/line_ends.csv."""
    import glob
    import re
    import wave
    with open(os.path.join(DIR, "rig_map.yaml"), encoding="utf-8") as f:
        m = yaml.safe_load(f)
    tl = os.path.expanduser(m["data"]["timeline"])
    stems = os.path.expanduser(m["data"].get("stems", "~/Downloads/theatre-voice/stems/lines"))
    if not os.path.exists(tl) or not os.path.isdir(stems):
        print(f"нет {tl} или {stems}")
        return
    starts = {}
    with open(tl, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            starts[int(r["n"])] = (float(r["start"]), float(r["slot"]))
    try:
        import numpy as np
    except ImportError:
        np = None
    ends = {}
    for fn in sorted(glob.glob(os.path.join(stems, "*", "*.wav"))):
        mm = re.match(r"(\d+)", os.path.basename(fn))
        if not mm or int(mm.group(1)) not in starts:
            continue
        n = int(mm.group(1))
        w = wave.open(fn)
        sw, ch, sr, raw = w.getsampwidth(), w.getnchannels(), w.getframerate(), w.readframes(w.getnframes())
        win = int(sr * 0.01)
        thr = 10 ** (-45 / 20)
        if np is not None and sw in (2, 3, 4):
            if sw == 2:
                a = np.frombuffer(raw, "<i2").astype(np.float32) / 32768
            elif sw == 3:
                b = np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(np.int32)
                a = (((b[:, 0] | (b[:, 1] << 8) | (b[:, 2] << 16)) << 8) >> 8).astype(np.float32) / 8388608
            else:
                a = np.frombuffer(raw, "<f4")
            a = a.reshape(-1, ch).mean(1)
            k = len(a) // win
            rms = np.sqrt((a[:k * win].reshape(k, win) ** 2).mean(1))
            idx = np.nonzero(rms > thr)[0]
            last = int(idx[-1]) if len(idx) else None
        else:
            import array
            if sw != 2:
                print(f"  {fn}: без numpy умею только 16 бит")
                continue
            a = array.array("h", raw)
            last = None
            step = win * ch
            for i in range(len(a) // step):
                blk = a[i * step:(i + 1) * step]
                if math.sqrt(sum(x * x for x in blk) / len(blk)) / 32768 > thr:
                    last = i
        if last is None:
            continue
        e = starts[n][0] - 0.05 + (last + 1) * 0.01
        ends[n] = max(e, ends.get(n, e))
    out = os.path.join(DIR, "data", "line_ends.csv")
    with open(out, "w", encoding="utf-8") as f:
        f.write("n,start,end_real,slot_end\n")
        for n in sorted(starts):
            st, sl = starts[n]
            f.write(f"{n},{st:.3f},{ends.get(n, st + sl):.3f},{st + sl:.3f}\n")
    miss = [n for n in starts if n not in ends]
    print(f"Записано: {out}; по звуку {len(ends)} реплик, по slot: {miss}")


def _read_wav_mono(fn):
    import wave
    import numpy as np
    w = wave.open(fn)
    sw, ch, sr, raw = w.getsampwidth(), w.getnchannels(), w.getframerate(), w.readframes(w.getnframes())
    if sw == 2:
        a = np.frombuffer(raw, "<i2").astype(np.float32) / 32768
    elif sw == 3:
        b = np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(np.int32)
        a = (((b[:, 0] | (b[:, 1] << 8) | (b[:, 2] << 16)) << 8) >> 8).astype(np.float32) / 8388608
    else:
        a = np.frombuffer(raw, "<f4")
    return a.reshape(-1, ch).mean(1), sr


def build_voice_env(stems=None):
    """«Эквалайзер» контрового (Michael 16.12): громкость голоса по кадрам 40 мс для видео-сегментов
    из video.eq.segments. Голос = сумма файлов реплик (stems/lines), каждый с позиции start − 0,05 с.
    → shows/christmas_tc/data/voice_env.json (dB на кадр; нормировка и сглаживание — в шоу)."""
    import fnmatch
    import glob
    import re
    import numpy as np
    with open(os.path.join(DIR, "rig_map.yaml"), encoding="utf-8") as f:
        m = yaml.safe_load(f)
    stems = os.path.expanduser(stems or m["data"].get("stems", "~/Downloads/theatre-voice/stems/lines"))
    if not os.path.isdir(stems):
        repo_lines = os.path.join(HERE, "..", "..", "..", "audio", "lines")
        stems = repo_lines if os.path.isdir(repo_lines) else stems
    tl = os.path.expanduser(m["data"]["timeline"])
    if not os.path.exists(tl):
        tl = os.path.join(DIR, "data", "timeline.csv")
    starts = {}
    with open(tl, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            starts[int(r["n"])] = float(r["start"])
    vfile = os.path.join(DIR, _pick(m.get("files", {}).get("video"), "video_pulses.yaml"))
    with open(vfile, encoding="utf-8") as f:
        segs = yaml.safe_load(f)["segments"]
    eqc = m["video"].get("eq", {})
    pats = eqc.get("segments", []) + eqc.get("music_segments", [])
    fps = 25
    # музыка (сцена 3 «Творення»: свет за текстом И музыкой) — файлы S../T.. и их время из fx.json
    mdir = os.path.expanduser(m["data"].get("music_audio", "~/Downloads/theatre-voice/fx/music2"))
    if not os.path.isdir(mdir):
        mdir = os.path.join(HERE, "..", "..", "..", "audio", "fx", "music2")
    show = Show()
    music = []
    for mid, mt in show.music.items():
        fn = os.path.join(mdir, f"{mid}.wav")
        if os.path.exists(fn):
            try:
                music.append((show._ref_time(mt), fn, mid))
            except KeyError:
                pass
    files = {}
    for fn in glob.glob(os.path.join(stems, "*", "*.wav")):
        mm = re.match(r"(\d+)", os.path.basename(fn))
        if mm and int(mm.group(1)) in starts:
            files.setdefault(int(mm.group(1)), []).append(fn)
    out = {"fps": fps, "note": "dB (RMS 40 мс) суммы голосов; t0 — время начала кадров по таймлайну", "segments": {}}
    for sg in segs:
        if not any(fnmatch.fnmatch(sg["id"], p) for p in pats):
            continue
        t0, t1 = float(sg["start"]) - 1.0, float(sg["end"]) + 1.0
        sr = 48000
        buf = np.zeros(int((t1 - t0) * sr), np.float32)
        used = []
        for n, fns in files.items():
            for fn in fns:
                a, sr_f = _read_wav_mono(fn)
                if sr_f != sr:
                    continue
                a0 = starts[n] - 0.05
                if a0 > t1 or a0 + len(a) / sr < t0:
                    continue
                i0 = int(round((a0 - t0) * sr))
                j0, j1 = max(0, -i0), min(len(a), len(buf) - i0)
                if j1 > j0:
                    buf[i0 + j0:i0 + j1] += a[j0:j1]
                    used.append(n)
        win = sr // fps
        k = len(buf) // win

        def to_db(x):
            rms = np.sqrt((x[:k * win].reshape(k, win) ** 2).mean(1) + 1e-10)
            return [round(float(v), 1) for v in np.maximum(-80, 20 * np.log10(rms))]
        rec = {"t0": round(t0, 3), "lines": sorted(set(used)), "db": to_db(buf)}
        if any(fnmatch.fnmatch(sg["id"], p) for p in eqc.get("music_segments", [])):
            mb = np.zeros_like(buf)
            mus = []
            for mt0, fn, mid in music:
                a, sr_f = _read_wav_mono(fn)
                if sr_f != sr or mt0 > t1 or mt0 + len(a) / sr < t0:
                    continue
                i0 = int(round((mt0 - t0) * sr))
                j0, j1 = max(0, -i0), min(len(a), len(mb) - i0)
                if j1 > j0:
                    mb[i0 + j0:i0 + j1] += a[j0:j1]
                    mus.append(mid)
            rec["music"], rec["db_music"] = mus, to_db(mb)
        out["segments"][sg["id"]] = rec
        print(f"  {sg['id']}: {k} кадров, реплики {rec['lines']}" + (f", музыка {rec.get('music')}" if "music" in rec else ""))
    path = os.path.join(DIR, "data", "voice_env.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    print("Записано:", path)


def _cli():
    if len(sys.argv) > 1 and sys.argv[1] == "build":
        build_line_ends()
        build_voice_env()
        return
    show = Show()
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    if cmd == "check":
        print(f"Таймлайн: {show.source or '— (approx_time)'}; сигналов по времени {len(show.timed)}, "
              f"ручных {len(show.manual)}; реплик Оповідача {len(show.narr_lines)}")
        for c in show.cues:
            print(f"  {c['id']:6} {fmt(c['time'])}  fade {c['fade']:4}  {c['note'][:70]}")
        if getattr(show, "narr_conflicts", None) is not None:
            print(f"\nОповідач в луче: {show.narr_spans} раз" + (". Без луча (спот занят сценой):" if show.narr_conflicts else "."))
            for a0, ns, cid in show.narr_conflicts:
                print(f"  {fmt(a0)}  реплики {', '.join(map(str, ns))} — луч занят ({cid})")
            if show.map["spot_head"].get("fixture"):
                w = show.head_narr_windows()
                ho = [x for x in w if x[3]]
                print(f"  Второй луч (голова {show.map['spot_head']['fixture']}, точка K_NARR): {len(w) - len(ho)} раз из {len(show.narr_windows)}"
                      " (в остальных голова занята залом/ангелами)")
                nho = len(getattr(show, "narr_head_only", []))
                if nho:
                    print(f"  Луч Mini Spot занят сценой (звезда и т. п.) → Оповідач только головой: {len(ho)} из {nho}"
                          + ("" if len(ho) == nho else " (в остальных голова тоже занята — Оповідач без луча)"))
            if show.narr_taken:
                print("  Спот уходит со сцены к Оповідачу (сценический луч на это время гаснет):")
                for a0, ns, cid in show.narr_taken:
                    print(f"  {fmt(a0)}  реплики {', '.join(map(str, ns))} — вместо луча {cid}")
        print("\nДым:", "; ".join(f"{fmt(a)}–{fmt(b)} ({cid}, до {pk})" for a, b, cid, pk, _ in show.fog_spans) or "нет")
        print("\nТолько кімната (остальная сцена тёмная):", ", ".join(show.room_only_cues))
        print(f"\nВидео-слой: {len(show.video.segs)} клипов, {sum(len(v['acc']) for v in show.video.segs)} пульсов"
              f" (контровой = {', '.join(show.map['video']['owns'])}):")
        for sg in show.video.segs:
            inside = [c["id"] for c in show.timed if sg["t0"] < c["time"] < sg["t1"]
                      and any(g in c["state"] for g in ("BACK",) + tuple(show.map["video"]["owns"]))]
            print(f"  {sg['id']:10} {fmt(sg['t0'])}–{fmt(sg['t1'])}  пульсов {len(sg['acc']):3}"
                  + ("  эквалайзер" if sg.get("eq") else "")
                  + (f"  (сигналы внутри меняют BACK: {', '.join(inside)} — сработают после клипа)" if inside else ""))
        hd = show.map["spot_head"].get("fixture") or "НЕТ (только подсказки оператору)"
        print(f"\nГолова в зал (SPOT): прибор {hd}; включений {len(show.spot_lit)}; переезды в темноте:")
        for cid, gap, need, a, b in show.spot_moves:
            print(f"  {cid:6} {a:9} → {b:9} темнота {gap:5.2f} с  (нужно ≈{need:.2f})" + ("  ⚠" if gap < 1.5 else ""))
        print("\nПредупреждения:" if show.warnings else "\nПредупреждений нет.")
        for w in show.warnings:
            print("  -", w)
        print("\nОШИБКИ:" if show.errors else "Ошибок нет.")
        for e in show.errors:
            print("  -", e)
        sys.exit(1 if show.errors else 0)
    if cmd == "at":
        t = parse_time(sys.argv[2])
        st = show.state(t)
        i = show.cue_index(t)
        print(f"t={fmt(t)}  сигнал {show.timed[i]['id'] if i >= 0 else '—'}")
        for g, v in sorted(st.items()):
            if not g.startswith("_") and v[0] > 0.005:
                print(f"  {g:9} {int(round(v[0] * 100)):3d} %")
        print(f"  луч @ {st['_beam_pos']}  {st['_beam_color']}   голова в зал @ {st.get('_spot_pos')}")
        if st.get("_video"):
            print(f"  видео {st['_video'][0]}: контровой {int(st['_video'][1] * 100)} % (владение {st['_video'][2]:.2f})")
        for g, (lvl, cid) in show.hint_at(t).items():
            print(f"  вручную: {g} {int(lvl * 100)} % ({cid})")
        sc = final_scene(show, st, t, t)
        for e in show.effects.active(t):
            print(f"  эффект: {e['name']} ({e['type']})")
        print("  приборы:", ", ".join(f"{k} {int(v['dimmer'] * 100)}" for k, v in sorted(sc.items())))
    if cmd == "fx":
        for e in show.effects.items:
            print(f"  {fmt(e['t0'])}–{fmt(e['t1'])}  {e['type']:12} {e['name']}")
    if cmd == "sheet":
        out = os.path.join(os.path.dirname(HERE), "docs", "christmas_tc_sheet.md")
        with open(out, "w", encoding="utf-8") as f:
            f.write("# Карточка сигналов — запасной вариант (вести вручную)\n\n"
                    "| Сигнал | Время | Подсказка (реплика) | Фейд | Что | Уровни |\n|---|---|---|---|---|---|\n")
            for c in show.cues:
                at = c["at"]
                cue_hint = "вручную"
                if isinstance(at, dict):
                    n = at.get("start") or at.get("end")
                    if "music" in at:
                        cue_hint = f"музыка {at['music']}"
                    elif n and int(n) in show.lines:
                        cue_hint = f"{'начало' if 'start' in at else 'конец'} реплики {n} ({show.lines[int(n)]['speaker']})"
                    elif "sfx" in at:
                        cue_hint = f"звук {at['sfx']}"
                    elif "t" in at:
                        cue_hint = "старт"
                levels = ", ".join(f"{k} {v}" for k, v in c["state"].items())
                f.write(f"| {c['id']} | {fmt(c['time'])} | {cue_hint} | {c['fade']} | {c['note']} | {levels} |\n")
            f.write("\n## Видео-слой (контровой = PAR у стены)\n\nВручную: контровой в цвете окна/клипа, "
                    "пульсировать на ударных словах.\n\n| Клип | С | До | Цвет (RGB) | База / пик |\n|---|---|---|---|---|\n")
            for sg in show.video.segs:
                cols = " → ".join(f"{int(c['red'] * 255)} {int(c['green'] * 255)} {int(c['blue'] * 255)}"
                                  + (f" с +{fr:g} с" if fr else "") for fr, c in sg["colors"])
                f.write(f"| {sg['id']} ({sg['clip']}) | {fmt(sg['t0'])} | {fmt(sg['t1'])} | {cols} | "
                        f"{int(sg['base'] * 100)} / {int(sg['peak'] * 100)} |\n")
        print("Записано:", out)


if __name__ == "__main__":
    _cli()
