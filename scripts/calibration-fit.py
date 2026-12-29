#!/usr/bin/env python3
# UNVERIFIED HOST-SIDE TOOL -- ONYX-LINUX touch calibration fitting.
#
# Implements docs/nixos/CALIBRATION_FIT_2026-12-24.md (parallel BZ),
# which refines TOUCH_CALIBRATION_2026-12-24.md (BA) sections 5.2/5.3/
# 6/7. Input chain: .othp recording frames (BR/BW thp-frame-replay.py,
# virtual-clock deterministic decode via AT thp-decoder-synthetic.py)
# plus a target-point sidecar. Output: a parameter *proposal* JSON and
# a residual report Markdown. The tool never writes daemon config or
# udev rules; landing is a separate reviewed batch (BA section 7).
#
# Geometry discipline (BA section 2): axis/scale/offset/edge correction
# is fitted into the decoder layer only. The libinput matrix proposal
# defaults to identity and is hard-capped at ~2% deviation; flip/swap
# forms are never proposed. Full affine (M2) is diagnostic only: a
# significant shear triggers shear_investigate, not landable params.
# Edge compensation (M3) has no decoder config surface yet, so M3
# proposals are marked NOT_LANDABLE_YET.
#
# Fail-closed: synthetic/truncated frames, identity/session/hash
# mismatch, blacklisted annotation keys, overlapping seq ranges,
# axis-prior failure, insufficient/unstable points, outlier ratio
# >20%, parameters outside the reasonable domain, or bootstrap
# intervals too wide all reject with a reason code and a report;
# no proposal file is produced on rejection.
#
# All thresholds are design placeholders from BZ (valid-frame ratio,
# sigma low-quality line, 15% model-upgrade improvement, reasonable
# domain, bootstrap count). A synthetic PASS proves fitting-logic
# self-consistency only; it is NOT device evidence and never means
# touch calibration works on onyx. Linux touch validation is zero;
# L0 touch OUT and the G3 gate are unchanged.
# Stdlib only, no subprocess, no network, no device access.
import argparse
import contextlib
import io
import hashlib
import importlib.util
import json
import math
import random
import sys
import tempfile
from pathlib import Path

TOOL_VERSION = "calibration-fit-1"
PANEL_W, PANEL_H = 1280, 2772
CENTER = (PANEL_W / 2.0, PANEL_H / 2.0)
CELL_X = PANEL_W / 18.0          # ~71.1 px, dtbo-confirmed 18x39
CELL_Y = PANEL_H / 39.0
EDGE_BAND_X = CELL_X / 2.0       # outer cell centre to panel edge
EDGE_BAND_Y = CELL_Y / 2.0
BLACKLIST = ("serial", "imei", "mac", "account", "token", "password")
TARGET_SCHEMA = "onyx-touch-calibration-targets/1"
TARGET_KINDS = ("grid", "edge", "corner", "axis-check")

# BZ placeholder thresholds (revise after first real frames, with
# recorded reasons; do not silently change).
MIN_VALID_RATIO = 0.70
MAX_MULTI_RATIO = 0.05
MIN_GRID_POINTS = 30
SIGMA_LOW_QUALITY = 25.0
SIGMA0 = 6.0
WEIGHT_RATIO_CAP = 10.0
UPGRADE_IMPROVEMENT = 0.15
MAX_OTHER_WORSEN = 0.05
SCALE_DOMAIN = (0.90, 1.10)
OFFSET_DOMAIN = 71.0
OUTLIER_STD = 4.0
MAX_OUTLIER_RATIO = 0.20
BOOTSTRAP_N = 200
BOOTSTRAP_SEED = 20261224
SCALE_CI_MAX_WIDTH = 0.02
SHEAR_MIN = 0.003
LIBINPUT_MAX_DEVIATION = 0.02
# BA section 6 design targets (goals, not attainment claims).
BA_TARGETS = {"inner_median_px": 18.0, "inner_p95_px": 35.0,
              "edge_max_px": 71.0, "jitter_sigma_px": 6.0}

START_CONFIG_FIELDS = {
    "swap_xy": bool, "flip_x": bool, "flip_y": bool,
    "scale_x": (int, float), "scale_y": (int, float),
    "offset_x_px": (int, float), "offset_y_px": (int, float),
    "threshold": (int, float), "peak_min": (int, float),
    "min_cells": int, "max_cells": int,
}


class GateReject(Exception):
    """Calibration gate rejection: report produced, no proposal, rc=2."""
    def __init__(self, code, detail=""):
        super().__init__(f"{code}: {detail}" if detail else code)
        self.code = code
        self.detail = detail


class InputInvalid(Exception):
    """Malformed input / usage error: rc=1."""
    def __init__(self, detail=""):
        super().__init__(detail)
        self.detail = detail


def _load_sibling(name, filename):
    path = Path(__file__).resolve().parent / filename
    if not path.exists():
        raise InputInvalid(f"sibling module not found: {path}")
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) \
        and math.isfinite(v)


def _median(vals):
    s = sorted(vals)
    n = len(s)
    if n == 0:
        return float("nan")
    return s[n // 2] if n % 2 else 0.5 * (s[n // 2 - 1] + s[n // 2])


def _mad_sigma(vals, med=None):
    if not vals:
        return 0.0
    med = _median(vals) if med is None else med
    return 1.4826 * _median([abs(v - med) for v in vals])


def _percentile(vals, q):
    if not vals:
        return float("nan")
    s = sorted(vals)
    if len(s) == 1:
        return s[0]
    pos = q * (len(s) - 1)
    lo = int(math.floor(pos))
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)


def _r(v, nd=6):
    return round(float(v), nd) if _is_num(v) else v


# ------------------------------------------------------------------ inputs
def validate_start_config(obj):
    if not isinstance(obj, dict):
        raise InputInvalid("start config must be a JSON object")
    cfg = {"swap_xy": False, "flip_x": False, "flip_y": False,
           "scale_x": 1.0, "scale_y": 1.0,
           "offset_x_px": 0.0, "offset_y_px": 0.0}
    for k, v in obj.items():
        if k not in START_CONFIG_FIELDS:
            raise InputInvalid(f"unknown start-config field: {k}")
        want = START_CONFIG_FIELDS[k]
        if want is bool:
            if not isinstance(v, bool):
                raise InputInvalid(f"start-config {k} must be bool")
        elif want is int:
            if not isinstance(v, int) or isinstance(v, bool):
                raise InputInvalid(f"start-config {k} must be int")
        elif not _is_num(v):
            raise InputInvalid(f"start-config {k} must be a finite number")
        cfg[k] = v
    if cfg["scale_x"] <= 0 or cfg["scale_y"] <= 0:
        raise InputInvalid("start-config scale must be positive")
    return cfg


def _scan_blacklist(obj, path=""):
    hits = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            low = str(k).lower()
            for bad in BLACKLIST:
                if bad in low:
                    hits.append(f"{path}{k}")
            hits += _scan_blacklist(v, path + str(k) + ".")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            hits += _scan_blacklist(v, f"{path}[{i}].")
    return hits


def validate_targets(obj, parsed):
    """Sidecar validation against the .othp manifest. Gate failures
    raise GateReject(identity_mismatch); structural damage raises
    InputInvalid."""
    if not isinstance(obj, dict):
        raise InputInvalid("targets sidecar must be a JSON object")
    hits = _scan_blacklist(obj)
    if hits:
        raise GateReject("identity_mismatch",
                         "blacklisted annotation keys: " + ",".join(hits))
    if obj.get("schema") != TARGET_SCHEMA:
        raise InputInvalid(f"targets schema must be {TARGET_SCHEMA}")
    man = parsed["manifest"]
    session = obj.get("calibration_session")
    if not session or session != man.get("calibration_session"):
        raise GateReject("identity_mismatch",
                         "calibration_session mismatch or missing")
    if obj.get("frame_file_sha256") != parsed["file_sha256"]:
        raise GateReject("identity_mismatch", "frame_file_sha256 mismatch")
    if obj.get("panel_px") != [PANEL_W, PANEL_H]:
        raise GateReject("identity_mismatch",
                         f"panel_px must be [{PANEL_W}, {PANEL_H}]")
    ident = obj.get("identity")
    if ident is not None:
        if not isinstance(ident, dict) or ident != man.get("identity"):
            raise GateReject("identity_mismatch",
                             "identity differs from frame manifest")
    targets = obj.get("targets")
    if not isinstance(targets, list) or not targets:
        raise InputInvalid("targets must be a non-empty list")
    seqs = [r["seq"] for r in parsed["records"]]
    seq_lo, seq_hi = (min(seqs), max(seqs)) if seqs else (None, None)
    seen_ids, ranges, out = set(), [], []
    for t in targets:
        if not isinstance(t, dict):
            raise InputInvalid("each target must be an object")
        tid, kind = t.get("id"), t.get("kind")
        if not isinstance(tid, str) or not tid or tid in seen_ids:
            raise InputInvalid(f"target id missing/duplicate: {tid!r}")
        seen_ids.add(tid)
        if kind not in TARGET_KINDS:
            raise InputInvalid(f"target {tid}: kind must be one of "
                               f"{TARGET_KINDS}")
        tp = t.get("target_px")
        if not (isinstance(tp, list) and len(tp) == 2
                and all(_is_num(v) for v in tp)
                and 0 <= tp[0] < PANEL_W and 0 <= tp[1] < PANEL_H):
            raise InputInvalid(f"target {tid}: target_px outside panel")
        rng = t.get("frame_seq_range")
        if not (isinstance(rng, list) and len(rng) == 2
                and all(isinstance(v, int) and not isinstance(v, bool)
                        for v in rng) and rng[0] <= rng[1]):
            raise InputInvalid(f"target {tid}: bad frame_seq_range")
        if seq_lo is None or rng[0] < seq_lo or rng[1] > seq_hi:
            raise GateReject("identity_mismatch",
                             f"target {tid}: seq range outside recording")
        if "note" in t and not isinstance(t["note"], str):
            raise InputInvalid(f"target {tid}: note must be a string")
        ranges.append((rng[0], rng[1], tid))
        out.append({"id": tid, "kind": kind,
                    "target_px": [float(tp[0]), float(tp[1])],
                    "frame_seq_range": [rng[0], rng[1]]})
    ranges.sort()
    for (a0, a1, aid), (b0, _b1, bid) in zip(ranges, ranges[1:]):
        if b0 <= a1:
            raise GateReject("identity_mismatch",
                             f"seq ranges overlap: {aid} / {bid}")
    return out


def aggregate_points(parsed, targets, start_cfg, decoder):
    """Virtual-clock decode of each target's seq range -> per-point
    median observation. Coordinates are computed here from frames;
    no external coordinate table is accepted as a fact source."""
    ff = parsed["manifest"]["frame_format"]
    cfg = decoder.DecoderConfig(
        cols=ff["cols"], rows=ff["rows"], header_bytes=ff["header_bytes"],
        byte_order=ff["byte_order"],
        column_major=(ff["major_order"] == "column"), sign=ff["polarity"],
        swap_xy=start_cfg["swap_xy"], flip_x=start_cfg["flip_x"],
        flip_y=start_cfg["flip_y"], scale_x=start_cfg["scale_x"],
        scale_y=start_cfg["scale_y"], offset_x_px=start_cfg["offset_x_px"],
        offset_y_px=start_cfg["offset_y_px"],
        **{k: start_cfg[k] for k in
           ("threshold", "peak_min", "min_cells", "max_cells")
           if k in start_cfg})
    by_seq = {r["seq"]: r for r in parsed["records"]}
    points, excluded = [], []
    for t in targets:
        lo, hi = t["frame_seq_range"]
        xs, ys = [], []
        n_total = n_multi = n_rejected = 0
        for seq in range(lo, hi + 1):
            rec = by_seq.get(seq)
            if rec is None:
                continue            # dropped frame: gap is evidence
            n_total += 1
            try:
                matrix = decoder.parse_frame(rec["payload"], cfg)
                contacts, _rejects = decoder.decode(matrix, cfg)
            except Exception:
                n_rejected += 1
                continue
            if len(contacts) == 1:
                xs.append(contacts[0].x_px)
                ys.append(contacts[0].y_px)
            elif len(contacts) > 1:
                n_multi += 1
            else:
                n_rejected += 1    # no contact / palm / weak
        n_valid = len(xs)
        valid_ratio = n_valid / n_total if n_total else 0.0
        multi_ratio = n_multi / n_total if n_total else 0.0
        base = {"id": t["id"], "kind": t["kind"],
                "target_px": t["target_px"],
                "frames_total": n_total, "frames_valid": n_valid,
                "frames_multi": n_multi, "frames_rejected": n_rejected,
                "valid_ratio": _r(valid_ratio, 4),
                "multi_ratio": _r(multi_ratio, 4)}
        if n_valid == 0 or valid_ratio < MIN_VALID_RATIO \
                or multi_ratio > MAX_MULTI_RATIO:
            excluded.append({**base, "reason": "unstable_output"})
            continue
        mx, my = _median(xs), _median(ys)
        sx, sy = _mad_sigma(xs, mx), _mad_sigma(ys, my)
        sigma = math.sqrt(0.5 * (sx * sx + sy * sy))
        points.append({**base, "observed_px": [mx, my],
                       "sigma_x_px": sx, "sigma_y_px": sy,
                       "sigma_px": sigma,
                       "low_quality": sigma > SIGMA_LOW_QUALITY})
    _assign_weights(points)
    return points, excluded


def _assign_weights(points):
    for p in points:
        p["weight"] = 1.0 / (p["sigma_px"] ** 2 + SIGMA0 ** 2)
    if points:
        wmax = max(p["weight"] for p in points)
        floor = wmax / WEIGHT_RATIO_CAP
        for p in points:
            p["weight"] = max(p["weight"], floor)


def region_of(target_px):
    x, y = target_px
    ex = x < CELL_X or x > PANEL_W - CELL_X
    ey = y < CELL_Y or y > PANEL_H - CELL_Y
    if ex and ey:
        return "corner"
    return "edge" if (ex or ey) else "inner"


# ------------------------------------------------------------------ models
def predict(model, params, p):
    """Correction mapping observed p -> fitted q (panel px)."""
    cx, cy = CENTER
    dx, dy = p[0] - cx, p[1] - cy
    if model == "M0":
        return (p[0], p[1])
    if model == "M1":
        ax, ox, ay, oy = params
        return (cx + ax * dx + ox, cy + ay * dy + oy)
    if model == "M2":
        a, b, ox, c, d, oy = params
        return (cx + a * dx + b * dy + ox, cy + c * dx + d * dy + oy)
    if model in ("M3a", "M3b"):
        ax, ox, ay, oy, ex, ey = params
        ux, uy = cx + ax * dx + ox, cy + ay * dy + oy
        return (_edge_apply(ux, PANEL_W, EDGE_BAND_X, ex, model),
                _edge_apply(uy, PANEL_H, EDGE_BAND_Y, ey, model))
    raise ValueError(model)


def _edge_apply(u, size, band, e, model):
    lo, hi = band, size - band
    if model == "M3a":              # piecewise-linear gain beyond band
        if u < lo:
            q = lo + (u - lo) * e
        elif u > hi:
            q = hi + (u - hi) * e
        else:
            q = u
    else:                           # M3b cubic extrapolation in band
        if u < lo:
            d = (u - lo) / band     # -1 at panel edge
            q = u + e * d ** 3
        elif u > hi:
            d = (u - hi) / band
            q = u + e * d ** 3
        else:
            q = u
    return min(max(q, 0.0), size - 1.0)


def _solve(a_mat, b_vec):
    n = len(b_vec)
    m = [row[:] + [b_vec[i]] for i, row in enumerate(a_mat)]
    for col in range(n):
        piv = max(range(col, n), key=lambda r: abs(m[r][col]))
        if abs(m[piv][col]) < 1e-12:
            raise GateReject("insufficient_points",
                             "singular normal equations (unidentifiable)")
        m[col], m[piv] = m[piv], m[col]
        div = m[col][col]
        m[col] = [v / div for v in m[col]]
        for r in range(n):
            if r != col and m[r][col] != 0.0:
                f = m[r][col]
                m[r] = [v - f * w for v, w in zip(m[r], m[col])]
    return [m[i][n] for i in range(n)]


def _design(model, p):
    cx, cy = CENTER
    dx, dy = p[0] - cx, p[1] - cy
    if model == "M1":
        return ([dx, 1.0, 0.0, 0.0], [0.0, 0.0, dy, 1.0])
    if model == "M2":
        return ([dx, dy, 1.0, 0.0, 0.0, 0.0],
                [0.0, 0.0, 0.0, dx, dy, 1.0])
    raise ValueError(model)


def _huber_factors(residuals):
    scale = _mad_sigma(residuals)
    if scale <= 1e-12:
        return [1.0] * len(residuals)
    delta = 1.345 * scale
    return [1.0 if abs(r) <= delta else delta / abs(r) for r in residuals]


def fit_linear(model, points):
    """Weighted LS + Huber IRLS for M1/M2. Deterministic."""
    cx, cy = CENTER
    npar = 4 if model == "M1" else 6
    params = [1.0, 0.0, 1.0, 0.0] if model == "M1" \
        else [1.0, 0.0, 0.0, 0.0, 1.0, 0.0]
    for _ in range(25):
        rows, rhs, wts = [], [], []
        for p in points:
            rx, ry = _design(model, p["observed_px"])
            rows += [rx, ry]
            rhs += [p["target_px"][0] - cx, p["target_px"][1] - cy]
            wts += [p["weight"], p["weight"]]
        resid = [sum(a * b for a, b in zip(row, params)) - y
                 for row, y in zip(rows, rhs)]
        hub = _huber_factors(resid)
        ata = [[0.0] * npar for _ in range(npar)]
        atb = [0.0] * npar
        for row, y, w, h in zip(rows, rhs, wts, hub):
            ww = w * h
            for i in range(npar):
                atb[i] += ww * row[i] * y
                for j in range(npar):
                    ata[i][j] += ww * row[i] * row[j]
        new = _solve(ata, atb)
        if max(abs(a - b) for a, b in zip(new, params)) < 1e-9:
            params = new
            break
        params = new
    return params


def _edge_derivs(u, size, band, e, model):
    """(dq/du, dq/de) for the M3 edge forms, clamp-aware."""
    lo, hi = band, size - band
    q = _edge_apply(u, size, band, e, model)
    if q <= 0.0 or q >= size - 1.0:
        # Clamped at panel edge: locally flat (unless exactly at the
        # clamp boundary from inside, measure-zero; treat as flat).
        if (u < lo and q <= 0.0) or (u > hi and q >= size - 1.0):
            return 0.0, 0.0
    if model == "M3a":
        if u < lo:
            return e, u - lo
        if u > hi:
            return e, u - hi
        return 1.0, 0.0
    if u < lo:
        d = (u - lo) / band
    elif u > hi:
        d = (u - hi) / band
    else:
        return 1.0, 0.0
    return 1.0 + e * 3.0 * d * d / band, d ** 3


def fit_m3(model, points, init_m1):
    """Gauss-Newton (analytic Jacobian, damped) + Huber, M1+edge joint."""
    cx, cy = CENTER
    e0 = 1.0 if model == "M3a" else 0.0
    params = list(init_m1) + [e0, e0]
    npar = 6
    for _ in range(15):
        resid, jac, wts = [], [], []
        ax, ox, ay, oy, ex, ey = params
        for p in points:
            dx = p["observed_px"][0] - cx
            dy = p["observed_px"][1] - cy
            ux, uy = cx + ax * dx + ox, cy + ay * dy + oy
            qx = _edge_apply(ux, PANEL_W, EDGE_BAND_X, ex, model)
            qy = _edge_apply(uy, PANEL_H, EDGE_BAND_Y, ey, model)
            resid += [qx - p["target_px"][0], qy - p["target_px"][1]]
            wts += [p["weight"], p["weight"]]
            dux, dex = _edge_derivs(ux, PANEL_W, EDGE_BAND_X, ex, model)
            duy, dey = _edge_derivs(uy, PANEL_H, EDGE_BAND_Y, ey, model)
            jac.append([dux * dx, dux, 0.0, 0.0, dex, 0.0])
            jac.append([0.0, 0.0, duy * dy, duy, 0.0, dey])
        hub = _huber_factors(resid)
        ata = [[0.0] * npar for _ in range(npar)]
        atb = [0.0] * npar
        for row, r, w, h in zip(jac, resid, wts, hub):
            ww = w * h
            for i in range(npar):
                if row[i] == 0.0:
                    continue
                atb[i] += ww * row[i] * (-r)
                for j in range(npar):
                    ata[i][j] += ww * row[i] * row[j]
        for i in range(npar):
            ata[i][i] += 1e-9      # Levenberg-style damping floor
        delta = _solve(ata, atb)
        params = [a + b for a, b in zip(params, delta)]
        if max(abs(d) for d in delta) < 1e-7:
            break
    return params


def fit_model(model, points):
    if model == "M0":
        return []
    if model in ("M1", "M2"):
        return fit_linear(model, points)
    return fit_m3(model, points, fit_linear("M1", points))


def residuals(model, params, points):
    out = []
    for p in points:
        q = predict(model, params, p["observed_px"])
        rx, ry = q[0] - p["target_px"][0], q[1] - p["target_px"][1]
        out.append({"id": p["id"], "region": region_of(p["target_px"]),
                    "rx": rx, "ry": ry, "radial": math.hypot(rx, ry)})
    return out


def metrics(res):
    inner = [r["radial"] for r in res if r["region"] == "inner"]
    edge = [r["radial"] for r in res if r["region"] != "inner"]
    return {
        "inner_median_px": _r(_median(inner), 3) if inner else None,
        "inner_p95_px": _r(_percentile(inner, 0.95), 3) if inner else None,
        "edge_max_px": _r(max(edge), 3) if edge else None,
        "edge_median_px": _r(_median(edge), 3) if edge else None,
        "n_inner": len(inner), "n_edge": len(edge),
    }


def _score(m):
    parts = []
    if m["inner_p95_px"] is not None:
        parts.append(m["inner_p95_px"] / BA_TARGETS["inner_p95_px"])
    if m["edge_max_px"] is not None:
        parts.append(m["edge_max_px"] / BA_TARGETS["edge_max_px"])
    return max(parts) if parts else float("inf")


def _improves(new_m, base_m):
    """BZ 4.1: held-out inner p95 OR edge max improves >=15%, and
    neither region worsens >5%."""
    improved = False
    for k in ("inner_p95_px", "edge_max_px"):
        if new_m[k] is None or not base_m[k]:
            continue
        if new_m[k] > base_m[k] * (1.0 + MAX_OTHER_WORSEN):
            return False
        if new_m[k] <= base_m[k] * (1.0 - UPGRADE_IMPROVEMENT):
            improved = True
    return improved


def cross_validate(model, points):
    """Spatial 3x3 block CV: held-out residuals, never train residuals."""
    folds = {}
    for p in points:
        bx = min(2, int(p["target_px"][0] / PANEL_W * 3))
        by = min(2, int(p["target_px"][1] / PANEL_H * 3))
        folds.setdefault((bx, by), []).append(p)
    held = []
    for key in sorted(folds):
        train = [p for k, v in folds.items() if k != key for p in v]
        if len(train) < 10:
            continue
        params = fit_model(model, train)
        held += residuals(model, params, folds[key])
    return metrics(held)


# ------------------------------------------------------------------ prechecks
def precheck_points(points, excluded):
    """BZ section 3. Returns notes; raises GateReject on failure."""
    notes = []
    grid = [p for p in points if p["kind"] == "grid"]
    sides = {"left": 0, "right": 0, "top": 0, "bottom": 0}
    for p in points:
        x, y = p["target_px"]
        if x < CELL_X:
            sides["left"] += 1
        if x > PANEL_W - CELL_X:
            sides["right"] += 1
        if y < CELL_Y:
            sides["top"] += 1
        if y > PANEL_H - CELL_Y:
            sides["bottom"] += 1
    if len(grid) < MIN_GRID_POINTS or any(v < 1 for v in sides.values()):
        raise GateReject(
            "insufficient_points",
            f"grid={len(grid)} (need >={MIN_GRID_POINTS}), "
            f"edge sides={sides} (need >=1 each); excluded="
            f"{[e['id'] for e in excluded]} -- return to threshold "
            "calibration, do not relax the fit")
    if points and all(p["low_quality"] for p in points):
        raise GateReject("unstable_output",
                         "all points low-quality (sigma > "
                         f"{SIGMA_LOW_QUALITY} px placeholder)")
    # Axis prior: four-corner quadrant + ordering, before any fit.
    corners = [p for p in points if p["kind"] in ("axis-check", "corner")]
    quadrants = {}
    for p in corners:
        q = (p["target_px"][0] > CENTER[0], p["target_px"][1] > CENTER[1])
        quadrants.setdefault(q, []).append(p)
    if len(quadrants) < 4:
        raise GateReject("axis_prior_fail",
                         "axis-check/corner points do not cover four "
                         "quadrants; axis orientation cannot be verified")
    med = {q: (_median([p["observed_px"][0] for p in v]),
               _median([p["observed_px"][1] for p in v]))
           for q, v in quadrants.items()}
    for (right, bottom), (ox, oy) in med.items():
        if (ox > CENTER[0]) != right or (oy > CENTER[1]) != bottom:
            raise GateReject(
                "axis_prior_fail",
                f"corner target quadrant right={right} bottom={bottom} "
                f"observed at ({ox:.1f}, {oy:.1f}); suspected swap/flip "
                "configuration error -- fix decoder axis config and "
                "re-record; affine must not absorb a flip")
    if not (med[(False, False)][0] < med[(True, False)][0]
            and med[(False, True)][0] < med[(True, True)][0]
            and med[(False, False)][1] < med[(False, True)][1]
            and med[(True, False)][1] < med[(True, True)][1]):
        raise GateReject("axis_prior_fail",
                         "corner ordering incorrect; suspected swap/flip")
    notes.append("axis_prior_ok")
    # Monotonicity coarse check, grouped by target row/column.
    def grouped(idx):
        g = {}
        for p in points:
            g.setdefault(round(p["target_px"][1 - idx]), []).append(p)
        return [sorted(v, key=lambda p: p["target_px"][idx])
                for v in g.values() if len(v) >= 3]
    bad_rows = bad_cols = total_rows = total_cols = 0
    for row in grouped(0):
        total_rows += 1
        obs = [p["observed_px"][0] for p in row]
        if any(b <= a for a, b in zip(obs, obs[1:])):
            bad_rows += 1
    for col in grouped(1):
        total_cols += 1
        obs = [p["observed_px"][1] for p in col]
        if any(b <= a for a, b in zip(obs, obs[1:])):
            bad_cols += 1
    if total_rows and bad_rows == total_rows:
        raise GateReject("axis_prior_fail",
                         "every target row is x-non-monotonic; "
                         "frame order / axis problem")
    if total_cols and bad_cols == total_cols:
        raise GateReject("axis_prior_fail",
                         "every target column is y-non-monotonic; "
                         "frame order / axis problem")
    if bad_rows or bad_cols:
        notes.append(f"monotonicity_violations rows={bad_rows}/{total_rows} "
                     f"cols={bad_cols}/{total_cols} (outlier candidates)")
    else:
        notes.append("monotonicity_ok")
    low = [p["id"] for p in points if p["low_quality"]]
    if low:
        notes.append(f"low_quality_points_downweighted: {low}")
    return notes


def screen_outliers(points):
    """M1-robust residual screening (BZ 5.2). Returns (kept, removed)."""
    params = fit_linear("M1", points)
    res = residuals("M1", params, points)
    sx = _mad_sigma([r["rx"] for r in res]) or SIGMA0
    sy = _mad_sigma([r["ry"] for r in res]) or SIGMA0
    kept, removed = [], []
    for p, r in zip(points, res):
        std = max(abs(r["rx"]) / sx, abs(r["ry"]) / sy)
        if std > OUTLIER_STD:
            removed.append({"id": p["id"], "residual_px": _r(r["radial"], 2),
                            "standardized": _r(std, 2),
                            "suspected_cause": ""})
        else:
            kept.append(p)
    if points and len(removed) / len(points) > MAX_OUTLIER_RATIO:
        raise GateReject("outlier_ratio",
                         f"{len(removed)}/{len(points)} points beyond "
                         f"{OUTLIER_STD} standardized residuals "
                         f"(> {MAX_OUTLIER_RATIO:.0%}); collection "
                         "quality unacceptable -- recollect, do not trim to pass")
    return kept, removed


def bootstrap_ci(model, points, params):
    if model == "M0" or not params:
        return {}
    rng = random.Random(BOOTSTRAP_SEED)
    samples = [[] for _ in params]
    for _ in range(BOOTSTRAP_N):
        draw = [points[rng.randrange(len(points))]
                for _ in range(len(points))]
        try:
            got = fit_model(model, draw)
        except GateReject:
            continue
        for i, v in enumerate(got):
            samples[i].append(v)
    names = {"M1": ("scale_x", "offset_x_px", "scale_y", "offset_y_px"),
             "M3a": ("scale_x", "offset_x_px", "scale_y", "offset_y_px",
                     "edge_gain_x", "edge_gain_y"),
             "M3b": ("scale_x", "offset_x_px", "scale_y", "offset_y_px",
                     "edge_coef_x", "edge_coef_y")}[model]
    return {names[i]: {"estimate": _r(params[i]),
                       "ci95": [_r(_percentile(s, 0.025)),
                                _r(_percentile(s, 0.975))],
                       "n": len(s)}
            for i, s in enumerate(samples)}


def libinput_proposal(residual_affine):
    """BA 4.1 discipline. residual_affine = (a, b, ox, c, d, oy) in
    centred pixel form. Returns (matrix6, note). Deviation >2% or any
    flip/swap form -> identity only, conclusion returns to decoder."""
    a, b, ox, c, d, oy = residual_affine
    cx, cy = CENTER
    # Uncentred: q = M p + t, t = centre + o - M centre.
    tx = cx + ox - (a * cx + b * cy)
    ty = cy + oy - (c * cx + d * cy)
    # Normalised libinput form.
    mat = [a, b * PANEL_H / PANEL_W, tx / PANEL_W,
           c * PANEL_W / PANEL_H, d, ty / PANEL_H]
    identity = [1.0, 0.0, 0.0, 0.0, 1.0, 0.0]
    if a <= 0 or d <= 0 or abs(b) > abs(a) or abs(c) > abs(d):
        return identity, "flip/swap form refused; identity proposed"
    dev = max(abs(m - i) for m, i in zip(mat, identity))
    if dev > LIBINPUT_MAX_DEVIATION:
        return identity, (f"residual matrix deviation {dev:.4f} > "
                          f"{LIBINPUT_MAX_DEVIATION}; matrix proposal "
                          "refused, return to decoder-layer refit")
    if dev < 0.002:
        return identity, "residual negligible; identity proposed"
    return [_r(v) for v in mat], \
        f"residual micro-adjustment proposed (deviation {dev:.4f})"


def _check_domain(model, params, composite):
    def bad_scale(v):
        return not (SCALE_DOMAIN[0] <= v <= SCALE_DOMAIN[1])
    if model == "M0":
        return
    ax, ox, ay, oy = params[:4]
    for name, v in (("scale_x", ax), ("scale_y", ay),
                    ("composite scale_x", composite["scale_x"]),
                    ("composite scale_y", composite["scale_y"])):
        if bad_scale(v):
            raise GateReject("param_out_of_domain",
                             f"{name}={v:.4f} outside {SCALE_DOMAIN}; "
                             "upstream systematic error, fit must not "
                             "absorb it (no clamping)")
    for name, v in (("offset_x_px", ox), ("offset_y_px", oy),
                    ("composite offset_x_px", composite["offset_x_px"]),
                    ("composite offset_y_px", composite["offset_y_px"])):
        if abs(v) > OFFSET_DOMAIN:
            raise GateReject("param_out_of_domain",
                             f"{name}={v:.1f} beyond +/-{OFFSET_DOMAIN} px")
    if model == "M3a" and not (1.0 <= params[4] <= 2.0
                               and 1.0 <= params[5] <= 2.0):
        raise GateReject("param_out_of_domain",
                         f"edge gains {params[4]:.3f}/{params[5]:.3f} "
                         "outside [1, 2]")
    if model == "M3b" and not (0.0 <= params[4] <= OFFSET_DOMAIN
                               and 0.0 <= params[5] <= OFFSET_DOMAIN):
        raise GateReject("param_out_of_domain",
                         f"edge coefs {params[4]:.1f}/{params[5]:.1f} "
                         f"outside [0, {OFFSET_DOMAIN}]")


def fit_points(points, excluded, start_cfg, identity_bound=True):
    """Core pipeline on aggregated points. Returns result dict;
    raises GateReject. Pure and deterministic."""
    notes = precheck_points(points, excluded)
    kept, removed = screen_outliers(points)
    if len(kept) < 10:
        raise GateReject("insufficient_points",
                         f"only {len(kept)} points after outlier screen")
    cv = {m: cross_validate(m, kept) for m in ("M0", "M1", "M2")}
    n_edge = sum(1 for p in kept if region_of(p["target_px"]) != "inner")
    m3_models = ("M3a", "M3b") if n_edge >= 8 else ()
    for m in m3_models:
        cv[m] = cross_validate(m, kept)
    # M2 shear diagnosis before any landable selection (BZ 4.1).
    m2 = fit_linear("M2", kept)
    shear = max(abs(m2[1]), abs(m2[3]))
    if shear > SHEAR_MIN and _improves(cv["M2"], cv["M1"]):
        raise GateReject(
            "shear_investigate",
            f"M2 shear={shear:.4f} improves held-out score over M1; "
            "check frame row/column order assumption, matrix-vs-panel "
            "physical angle, target drawing coordinate frame -- "
            "no landable M2 parameters are produced")
    model, params = "M0", []
    if _improves(cv["M1"], cv["M0"]) or _score(cv["M1"]) < _score(cv["M0"]):
        model, params = "M1", fit_linear("M1", kept)
    best_m3, best_m3_params = None, None
    for m in m3_models:
        if not _improves(cv[m], cv["M1"]):
            continue
        cand = fit_model(m, kept)
        # Edge parameters have a physical direction (outward expansion
        # against inner bias): gain < 1 / coef < 0 is shrinkage that
        # can game held-out maxima via regression to the mean. Such a
        # candidate is invalid, not a whole-fit rejection.
        if m == "M3a" and not (1.0 <= cand[4] <= 2.0
                               and 1.0 <= cand[5] <= 2.0):
            notes.append(f"{m}_candidate_rejected_edge_domain "
                         f"gains={cand[4]:.3f}/{cand[5]:.3f}")
            continue
        if m == "M3b" and not (0.0 <= cand[4] <= OFFSET_DOMAIN
                               and 0.0 <= cand[5] <= OFFSET_DOMAIN):
            notes.append(f"{m}_candidate_rejected_edge_domain "
                         f"coefs={cand[4]:.1f}/{cand[5]:.1f}")
            continue
        if best_m3 is None or _score(cv[m]) < _score(cv[best_m3]):
            best_m3, best_m3_params = m, cand
    if best_m3 is not None:
        model, params = best_m3, best_m3_params
    # Fold back into decoder config absolute values (BZ section 6):
    # q = S_fit (p - c) + c + o_fit, p = S_start (raw - c) + c + o_start
    # => scale' = S_fit * S_start, offset' = S_fit * o_start + o_fit.
    if model == "M0":
        composite = {"scale_x": start_cfg["scale_x"],
                     "scale_y": start_cfg["scale_y"],
                     "offset_x_px": start_cfg["offset_x_px"],
                     "offset_y_px": start_cfg["offset_y_px"]}
    else:
        composite = {
            "scale_x": params[0] * start_cfg["scale_x"],
            "scale_y": params[2] * start_cfg["scale_y"],
            "offset_x_px": params[0] * start_cfg["offset_x_px"] + params[1],
            "offset_y_px": params[2] * start_cfg["offset_y_px"] + params[3],
        }
    _check_domain(model, params, composite)
    ci = bootstrap_ci(model, kept, params)
    for name in ("scale_x", "scale_y"):
        if name in ci:
            lo, hi = ci[name]["ci95"]
            if hi - lo > SCALE_CI_MAX_WIDTH or lo < SCALE_DOMAIN[0] \
                    or hi > SCALE_DOMAIN[1]:
                raise GateReject(
                    "sample_insufficient_for_final",
                    f"{name} bootstrap 95% CI [{lo}, {hi}] too wide / "
                    "crosses domain; collect more points instead of "
                    "landing parameters")
    res = residuals(model, params, kept)
    full_metrics = metrics(res)
    jitter = _median([p["sigma_px"] for p in kept]) if kept else None
    # Residual affine for the libinput micro-adjustment proposal.
    fitted_points = [{**p, "observed_px": list(predict(
        model, params, p["observed_px"]))} for p in kept]
    resid_affine = fit_linear("M2", fitted_points)
    matrix, matrix_note = libinput_proposal(resid_affine)
    if not identity_bound:
        status = "UNBOUND_IDENTITY"
    elif model in ("M3a", "M3b"):
        status = "NOT_LANDABLE_YET"
    else:
        status = "LANDABLE"
    param_names = {"M0": (), "M1": ("scale_x", "offset_x_px", "scale_y",
                                    "offset_y_px"),
                   "M3a": ("scale_x", "offset_x_px", "scale_y",
                           "offset_y_px", "edge_gain_x", "edge_gain_y"),
                   "M3b": ("scale_x", "offset_x_px", "scale_y",
                           "offset_y_px", "edge_coef_x", "edge_coef_y")}
    return {
        "status": status,
        "model": model,
        "correction_params": {k: _r(v) for k, v in
                              zip(param_names[model], params)},
        "start_params": {k: start_cfg[k] for k in
                         ("swap_xy", "flip_x", "flip_y", "scale_x",
                          "scale_y", "offset_x_px", "offset_y_px")},
        "composite_decoder_params": {k: _r(v) for k, v in composite.items()},
        "fold_back": "scale' = scale_fit * scale_start; "
                     "offset' = scale_fit * offset_start + offset_fit",
        "bootstrap_ci95": ci,
        "cv_metrics": cv,
        "full_fit_metrics": full_metrics,
        "jitter_sigma_median_px": _r(jitter, 3) if jitter is not None else None,
        "ba_targets": BA_TARGETS,
        "ba_target_check": {
            "inner_median_px": _target_verdict(
                cv[model]["inner_median_px"], BA_TARGETS["inner_median_px"]),
            "inner_p95_px": _target_verdict(
                cv[model]["inner_p95_px"], BA_TARGETS["inner_p95_px"]),
            "edge_max_px": _target_verdict(
                cv[model]["edge_max_px"], BA_TARGETS["edge_max_px"]),
            "jitter_sigma_px": _target_verdict(
                jitter, BA_TARGETS["jitter_sigma_px"]),
        },
        "shear_diagnosis": {"m2_shear": _r(shear),
                            "triggered": False},
        "libinput_matrix": matrix,
        "libinput_note": matrix_note,
        "points_used": len(kept),
        "points_excluded_unstable": excluded,
        "outliers_removed": removed,
        "precheck_notes": notes,
        "_points": kept,
        "_residuals": res,
    }


def _target_verdict(value, limit):
    if value is None:
        return "NOT_MEASURED"
    return "PASS" if value <= limit else "FAIL"


# ------------------------------------------------------------------ report
def render_report(result, meta, rejection=None):
    lines = ["# ONYX touch calibration fit report", "",
             f"- tool: `{TOOL_VERSION}` (host-side, UNVERIFIED; "
             "synthetic/design evidence only, not device evidence)",
             f"- calibration_session: `{meta.get('calibration_session')}`",
             f"- frames_sha256: `{meta.get('frames_sha256')}`",
             f"- targets_sha256: `{meta.get('targets_sha256')}`",
             f"- start_config_sha256: `{meta.get('start_config_sha256')}`",
             f"- manifest_config_sha256: "
             f"`{meta.get('manifest_config_sha256')}`",
             f"- decoder_version: `{meta.get('decoder_version')}`",
             f"- identity_bound: {meta.get('identity_bound')}",
             "- replay_mode: virtual (only evidence timing)",
             "- finger-posture aiming error is an irreducible noise "
             "floor inside these residuals; do not attribute all "
             "residual to the decoder, or vice versa.", ""]
    if rejection is not None:
        lines += ["## REJECTED", "",
                  f"- reason_code: `{rejection.code}`",
                  f"- detail: {rejection.detail}",
                  "- No parameter proposal was produced. Rejection is "
                  "the gate working, not a tool failure; follow the "
                  "next action in the detail (re-record / fix axis "
                  "config / return to threshold calibration / collect "
                  "more points).", ""]
        return "\n".join(lines) + "\n"
    r = result
    lines += [f"## Proposal: {r['status']} (model {r['model']})", "",
              f"- correction_params: `{json.dumps(r['correction_params'], sort_keys=True)}`",
              f"- composite_decoder_params: "
              f"`{json.dumps(r['composite_decoder_params'], sort_keys=True)}`",
              f"- fold_back: {r['fold_back']}",
              f"- libinput_matrix: `{r['libinput_matrix']}` "
              f"({r['libinput_note']})",
              f"- points_used: {r['points_used']}; "
              f"excluded_unstable: "
              f"{[e['id'] for e in r['points_excluded_unstable']]}; "
              f"outliers_removed: "
              f"{[o['id'] for o in r['outliers_removed']]}",
              f"- precheck: {r['precheck_notes']}",
              f"- shear_diagnosis: {r['shear_diagnosis']}", "",
              "## Held-out (spatial-block CV) metrics", "",
              "| model | inner median | inner p95 | edge max |",
              "|---|---|---|---|"]
    for m in sorted(r["cv_metrics"]):
        v = r["cv_metrics"][m]
        lines.append(f"| {m} | {v['inner_median_px']} | "
                     f"{v['inner_p95_px']} | {v['edge_max_px']} |")
    lines += ["", "## BA section 6 design targets (held-out)", ""]
    for k, v in r["ba_target_check"].items():
        lines.append(f"- {k}: {v} (target <= {r['ba_targets'][k]} px)")
    lines += ["", "## Bootstrap 95% intervals", "",
              f"`{json.dumps(r['bootstrap_ci95'], sort_keys=True)}`", "",
              "## Per-point residuals (full fit)", "",
              "| id | kind | region | target | observed median | "
              "residual px | sigma px | weight |",
              "|---|---|---|---|---|---|---|---|"]
    res_by_id = {x["id"]: x for x in r["_residuals"]}
    for p in sorted(r["_points"], key=lambda p: p["id"]):
        x = res_by_id[p["id"]]
        lines.append(
            f"| {p['id']} | {p['kind']} | {x['region']} | "
            f"{p['target_px']} | "
            f"[{p['observed_px'][0]:.2f}, {p['observed_px'][1]:.2f}] | "
            f"{x['radial']:.2f} | {p['sigma_px']:.2f} | "
            f"{p['weight']:.6f} |")
    lines += ["", "Deterministic: same inputs produce byte-identical "
              "proposal and report (fixed bootstrap seed "
              f"{BOOTSTRAP_SEED}, no wall clock in outputs).", ""]
    return "\n".join(lines) + "\n"


def proposal_document(result, meta):
    doc = {k: v for k, v in result.items() if not k.startswith("_")}
    doc.update({
        "schema": "onyx-touch-calibration-proposal/1",
        "tool_version": TOOL_VERSION,
        "evidence_grade": "host_side_fit_unverified",
        "hash_chain": {k: meta.get(k) for k in
                       ("frames_sha256", "targets_sha256",
                        "start_config_sha256", "manifest_config_sha256",
                        "decoder_version", "calibration_session",
                        "identity_bound")},
        "landing": "proposal only; tool does not write daemon config "
                   "or udev rules (BA section 7 same-batch landing)",
    })
    return doc


# ------------------------------------------------------------------ CLI fit
def run_fit(args):
    replay_mod = _load_sibling("thp_frame_replay", "thp-frame-replay.py")
    decoder = _load_sibling("thp_decoder", "thp-decoder-synthetic.py")
    meta = {}
    try:
        frames_data = Path(args.frames).read_bytes()
        targets_data = Path(args.targets).read_bytes()
        start_data = Path(args.start_config).read_bytes()
    except OSError as e:
        raise InputInvalid(f"cannot read input: {e}")
    meta["targets_sha256"] = hashlib.sha256(targets_data).hexdigest()
    meta["start_config_sha256"] = hashlib.sha256(start_data).hexdigest()
    try:
        parsed = replay_mod.parse_container(frames_data)
    except replay_mod.Reject as e:
        raise InputInvalid(f"frame container invalid: {e}")
    man = parsed["manifest"]
    meta.update({"frames_sha256": parsed["file_sha256"],
                 "manifest_config_sha256": man["config_sha256"],
                 "decoder_version": man["decoder_version"],
                 "calibration_session": man["calibration_session"],
                 "identity_bound": not any(
                     man["identity"].get(k) is None
                     for k in ("panel_supplier", "touch_firmware",
                               "strap"))})
    # Calibration gate: synthetic / recovered-truncated never fit.
    try:
        replay_mod.check_gates(parsed, for_calibration=True)
    except replay_mod.Reject as e:
        raise GateReject("identity_mismatch", str(e))
    if meta["start_config_sha256"] != man["config_sha256"] \
            and not args.allow_config_drift:
        raise GateReject(
            "identity_mismatch",
            "config_drift: start config hash differs from recording "
            "manifest; pass --allow-config-drift to explore refits "
            "with both hashes registered")
    try:
        targets_obj = json.loads(targets_data.decode("utf-8"))
        start_obj = json.loads(start_data.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as e:
        raise InputInvalid(f"JSON input invalid: {e}")
    start_cfg = validate_start_config(start_obj)
    targets = validate_targets(targets_obj, parsed)
    points, excluded = aggregate_points(parsed, targets, start_cfg, decoder)
    result = fit_points(points, excluded, start_cfg,
                        identity_bound=meta["identity_bound"])
    return result, meta


def _write_new(path, text):
    p = Path(path)
    if p.exists():
        raise InputInvalid(f"refusing to overwrite existing file: {path}")
    p.write_text(text, encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="ONYX touch calibration fitting (host-side, "
                    "UNVERIFIED)")
    ap.add_argument("--self-test", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    f = sub.add_parser("fit")
    f.add_argument("--frames", required=True)
    f.add_argument("--targets", required=True)
    f.add_argument("--start-config", required=True)
    f.add_argument("--allow-config-drift", action="store_true")
    f.add_argument("--out-proposal", required=True)
    f.add_argument("--out-report", required=True)
    args = ap.parse_args(argv)
    if args.self_test:
        return self_test()
    if args.cmd != "fit":
        ap.print_usage(sys.stderr)
        return 1
    meta = {}
    try:
        for path in (args.out_proposal, args.out_report):
            if Path(path).exists():
                raise InputInvalid(
                    f"refusing to overwrite existing file: {path}")
        result, meta = run_fit(args)
    except GateReject as e:
        try:
            _write_new(args.out_report, render_report(None, meta, e))
        except (InputInvalid, OSError):
            pass
        print(json.dumps({"status": "REJECTED", "reason_code": e.code,
                          "detail": e.detail}, sort_keys=True))
        return 2
    except InputInvalid as e:
        print(json.dumps({"status": "INPUT_INVALID", "detail": e.detail},
                         sort_keys=True))
        return 1
    proposal = proposal_document(result, meta)
    _write_new(args.out_proposal,
               json.dumps(proposal, indent=2, sort_keys=True) + "\n")
    _write_new(args.out_report, render_report(result, meta))
    print(json.dumps({"status": result["status"],
                      "model": result["model"],
                      "correction_params": result["correction_params"],
                      "composite_decoder_params":
                          result["composite_decoder_params"]},
                     sort_keys=True))
    return 0


# ------------------------------------------------------------------ self-test
def _synth_points(transform, noise=6.0, seed=7, edge_gain=None,
                  shear=0.0, outlier_frac=0.0):
    """Point-level synthetic set: 5x9 grid + edge/corner/axis-check.
    transform maps target q -> observed p (inverse correction)."""
    rng = random.Random(seed)
    targets = []
    for r in range(9):
        for c in range(5):
            targets.append((f"g-r{r}c{c}", "grid",
                            160.0 + c * 240.0, 200.0 + r * 296.5))
    # Edge/corner targets sit inside the edge band (closer to the
    # panel edge than the outer cell centre ~35.6 px), where the
    # BZ 4.2 inner-bias compensation acts.
    for i, (x, y) in enumerate([(12.0, 1386.0), (1268.0, 1386.0),
                                (640.0, 12.0), (640.0, 2760.0),
                                (12.0, 700.0), (1268.0, 700.0),
                                (12.0, 2072.0), (1268.0, 2072.0),
                                (320.0, 12.0), (960.0, 12.0),
                                (320.0, 2760.0), (960.0, 2760.0)]):
        targets.append((f"e{i}", "edge", x, y))
    for i, (x, y) in enumerate([(12.0, 12.0), (1268.0, 12.0),
                                (12.0, 2760.0), (1268.0, 2760.0)]):
        targets.append((f"a{i}", "axis-check", x, y))
    points = []
    n_out = int(round(outlier_frac * len(targets)))
    out_idx = set(rng.sample(range(len(targets)), n_out)) if n_out else set()
    for i, (tid, kind, qx, qy) in enumerate(targets):
        px, py = transform(qx, qy)
        if edge_gain is not None:
            # Observed inward bias: inverse of M3a edge expansion.
            px = _edge_inverse(px, PANEL_W, EDGE_BAND_X, edge_gain)
            py = _edge_inverse(py, PANEL_H, EDGE_BAND_Y, edge_gain)
        if shear:
            px += shear * (qy - CENTER[1])
        px += rng.gauss(0.0, noise)
        py += rng.gauss(0.0, noise)
        if i in out_idx:
            px += 120.0
            py -= 90.0
        points.append({"id": tid, "kind": kind, "target_px": [qx, qy],
                       "observed_px": [px, py], "sigma_px": noise,
                       "sigma_x_px": noise, "sigma_y_px": noise,
                       "low_quality": False, "frames_total": 10,
                       "frames_valid": 10, "frames_multi": 0,
                       "frames_rejected": 0, "valid_ratio": 1.0,
                       "multi_ratio": 0.0})
    _assign_weights(points)
    return points


def _edge_inverse(q, size, band, gain):
    lo, hi = band, size - band
    if q < lo:
        return lo + (q - lo) / gain
    if q > hi:
        return hi + (q - hi) / gain
    return q


def _inv_m1(scale_x, offset_x, scale_y, offset_y):
    cx, cy = CENTER
    return lambda qx, qy: (cx + (qx - cx - offset_x) / scale_x,
                           cy + (qy - cy - offset_y) / scale_y)


def self_test():
    cases = []

    def check(name, fn):
        try:
            detail = fn() or ""
            cases.append({"name": name, "ok": True, "detail": str(detail)})
        except Exception as e:      # noqa: BLE001 - report, keep going
            cases.append({"name": name, "ok": False,
                          "detail": f"{type(e).__name__}: {e}"})

    start = validate_start_config({})

    def known_recovery():
        pts = _synth_points(_inv_m1(1.03, 12.0, 0.98, -18.0))
        r = fit_points(pts, [], start)
        p = r["correction_params"]
        assert r["model"] == "M1", r["model"]
        assert abs(p["scale_x"] - 1.03) < 0.01, p
        assert abs(p["scale_y"] - 0.98) < 0.01, p
        assert abs(p["offset_x_px"] - 12.0) < 6.0, p
        assert abs(p["offset_y_px"] + 18.0) < 6.0, p
        lo, hi = r["bootstrap_ci95"]["scale_x"]["ci95"]
        assert lo <= 1.03 <= hi, (lo, hi)
        assert r["status"] == "LANDABLE"
        return f"recovered {p}, CI [{lo}, {hi}]"
    check("known M1 parameter recovery + bootstrap CI", known_recovery)

    def edge_form():
        pts = _synth_points(lambda qx, qy: (qx, qy), noise=3.0,
                            edge_gain=1.4)
        r = fit_points(pts, [], start)
        assert r["model"] == "M3a", (r["model"], r["cv_metrics"])
        assert abs(r["correction_params"]["edge_gain_x"] - 1.4) < 0.25, \
            r["correction_params"]
        assert r["status"] == "NOT_LANDABLE_YET"
        assert r["cv_metrics"]["M3b"]["edge_max_px"] is not None
        return (f"M3a selected, gains "
                f"{r['correction_params']['edge_gain_x']}/"
                f"{r['correction_params']['edge_gain_y']}; "
                f"M3b edge_max={r['cv_metrics']['M3b']['edge_max_px']} "
                "reported for form comparison")
    check("edge inner-bias selects M3a, NOT_LANDABLE_YET", edge_form)

    def axis_flip():
        pts = _synth_points(lambda qx, qy: (PANEL_W - qx, qy), noise=1.0)
        try:
            fit_points(pts, [], start)
        except GateReject as e:
            assert e.code == "axis_prior_fail", e.code
            return e.detail[:80]
        raise AssertionError("flip was fitted instead of rejected")
    check("axis flip rejected axis_prior_fail, zero params", axis_flip)

    def outliers_ok():
        pts = _synth_points(_inv_m1(1.02, 5.0, 1.01, -5.0),
                            outlier_frac=0.10)
        r = fit_points(pts, [], start)
        assert 1 <= len(r["outliers_removed"]) <= 12, r["outliers_removed"]
        assert abs(r["correction_params"]["scale_x"] - 1.02) < 0.01
        return f"removed {[o['id'] for o in r['outliers_removed']]}"
    check("10% outliers screened, params not pulled", outliers_ok)

    def outliers_reject():
        pts = _synth_points(lambda qx, qy: (qx, qy), outlier_frac=0.25)
        try:
            fit_points(pts, [], start)
        except GateReject as e:
            assert e.code == "outlier_ratio", e.code
            return e.detail[:80]
        raise AssertionError("25% outliers were fitted")
    check("25% outliers rejected outlier_ratio", outliers_reject)

    def shear_diag():
        pts = _synth_points(lambda qx, qy: (qx, qy), noise=3.0,
                            shear=0.01)
        try:
            fit_points(pts, [], start)
        except GateReject as e:
            assert e.code == "shear_investigate", (e.code, e.detail)
            return e.detail[:90]
        raise AssertionError("shear produced landable params")
    check("synthetic shear triggers shear_investigate", shear_diag)

    def domain():
        pts = _synth_points(_inv_m1(1.20, 0.0, 1.0, 0.0), noise=1.0)
        try:
            fit_points(pts, [], start)
        except GateReject as e:
            assert e.code == "param_out_of_domain", (e.code, e.detail)
            return e.detail[:80]
        raise AssertionError("scale 1.20 accepted")
    check("scale outside domain rejected, not clamped", domain)

    def insufficient():
        pts = _synth_points(lambda qx, qy: (qx, qy))[:20]
        try:
            fit_points(pts, [], start)
        except GateReject as e:
            assert e.code == "insufficient_points", e.code
            return e.detail[:80]
        raise AssertionError("20 points fitted")
    check("insufficient grid points rejected", insufficient)

    def matrix_discipline():
        ident, note = libinput_proposal((1.03, 0.0, 0.0, 0.0, 1.0, 0.0))
        assert ident == [1.0, 0.0, 0.0, 0.0, 1.0, 0.0], ident
        mat, _ = libinput_proposal((1.01, 0.0, 0.0, 0.0, 0.995, 0.0))
        assert abs(mat[0] - 1.01) < 1e-6, mat
        flip, _ = libinput_proposal((-1.0, 0.0, 0.0, 0.0, 1.0, 0.0))
        assert flip == [1.0, 0.0, 0.0, 0.0, 1.0, 0.0]
        return note
    check("libinput >2%/flip refused, <=2% proposed", matrix_discipline)

    def determinism():
        pts = _synth_points(_inv_m1(1.03, 12.0, 0.98, -18.0))
        meta = {"calibration_session": "selftest"}
        docs = []
        for _ in range(2):
            r = fit_points([dict(p) for p in pts], [], start)
            docs.append(json.dumps(proposal_document(r, meta),
                                   sort_keys=True)
                        + render_report(r, meta))
        assert docs[0] == docs[1]
        return "proposal+report byte-identical across runs"
    check("determinism: identical proposal and report", determinism)

    def gates_and_e2e():
        replay_mod = _load_sibling("thp_frame_replay",
                                   "thp-frame-replay.py")
        decoder = _load_sibling("thp_decoder", "thp-decoder-synthetic.py")
        # Synthetic-backend container must be gated out of calibration.
        man = replay_mod.synthetic_manifest()
        blob = replay_mod.build_container(
            man, replay_mod.synthetic_records(3))
        parsed = replay_mod.parse_container(blob)
        try:
            replay_mod.check_gates(parsed, for_calibration=True)
            raise AssertionError("synthetic frames accepted for calibration")
        except replay_mod.Reject as e:
            assert e.code == "synthetic_not_calibration_input"
        # End-to-end frame decode -> aggregate -> fit on a synthetic
        # fixture shaped like a device recording (temp only; the
        # pipeline below is exercised directly, gate above stands).
        cfg = decoder.DecoderConfig()
        start_obj = {}
        start_bytes = json.dumps(start_obj, sort_keys=True).encode()
        man = replay_mod.synthetic_manifest()
        man.update({
            "source_backend": "device",
            "interface": "self-test-fixture",
            "identity": {"panel_supplier": "fixture",
                         "touch_firmware": "fixture", "strap": "fixture"},
            "config_sha256": hashlib.sha256(start_bytes).hexdigest(),
            "calibration_session": "selftest-session",
        })
        inv = _inv_m1(1.02, 8.0, 0.99, -10.0)
        grid = [(160.0 + c * 240.0, 200.0 + r * 296.5)
                for r in range(9) for c in range(5)]
        edge = [(35.6, 1386.0), (1244.4, 1386.0), (640.0, 35.6),
                (640.0, 2736.4)]
        corners = [(35.6, 35.6), (1244.4, 35.6), (35.6, 2736.4),
                   (1244.4, 2736.4)]
        spec = ([(f"g{i}", "grid", q) for i, q in enumerate(grid)]
                + [(f"e{i}", "edge", q) for i, q in enumerate(edge)]
                + [(f"a{i}", "axis-check", q)
                   for i, q in enumerate(corners)])
        records, targets, seq = [], [], 0
        for tid, kind, (qx, qy) in spec:
            px, py = inv(qx, qy)
            cx = px / PANEL_W * cfg.cols - 0.5
            cy = py / PANEL_H * cfg.rows - 0.5
            payload = decoder.encode_frame(
                decoder.synth_matrix([(cx, cy, 1000.0, 0.9)], cfg), cfg)
            lo = seq
            for _ in range(3):
                records.append((seq, 1_000_000_000 + seq * 8_333_333,
                                0, payload))
                seq += 1
            targets.append({"id": tid, "kind": kind,
                            "target_px": [qx, qy],
                            "frame_seq_range": [lo, seq - 1]})
        blob = replay_mod.build_container(man, records)
        parsed = replay_mod.parse_container(blob)
        sidecar = {"schema": TARGET_SCHEMA,
                   "calibration_session": "selftest-session",
                   "frame_file_sha256": parsed["file_sha256"],
                   "panel_px": [PANEL_W, PANEL_H], "targets": targets}
        checked = validate_targets(sidecar, parsed)
        points, excluded = aggregate_points(parsed, checked, start, decoder)
        assert not excluded, excluded
        r = fit_points(points, excluded, start)
        assert abs(r["correction_params"]["scale_x"] - 1.02) < 0.02, \
            r["correction_params"]
        # Gate negatives on the sidecar.
        for mutate, code in (
                (lambda s: s.update(calibration_session="other"),
                 "identity_mismatch"),
                (lambda s: s.update(frame_file_sha256="0" * 64),
                 "identity_mismatch"),
                (lambda s: s.update(device_serial="x"),
                 "identity_mismatch")):
            bad = json.loads(json.dumps(sidecar))
            mutate(bad)
            try:
                validate_targets(bad, parsed)
                raise AssertionError(f"gate negative accepted: {bad}")
            except GateReject as e:
                assert e.code == code, e.code
        bad = json.loads(json.dumps(sidecar))
        bad["targets"][1]["frame_seq_range"] = \
            bad["targets"][0]["frame_seq_range"]
        try:
            validate_targets(bad, parsed)
            raise AssertionError("overlapping ranges accepted")
        except GateReject as e:
            assert e.code == "identity_mismatch"
        # CLI plumbing in temp dir: success writes proposal+report;
        # synthetic input rejects rc=2 with report and no proposal.
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            (td / "s.othp").write_bytes(blob)
            (td / "t.json").write_text(json.dumps(sidecar))
            (td / "c.json").write_bytes(start_bytes)
            with contextlib.redirect_stdout(io.StringIO()):
                rc = main(["fit", "--frames", str(td / "s.othp"),
                       "--targets", str(td / "t.json"),
                       "--start-config", str(td / "c.json"),
                       "--out-proposal", str(td / "p.json"),
                       "--out-report", str(td / "r.md")])
            assert rc == 0 and (td / "p.json").exists() \
                and (td / "r.md").exists(), rc
            syn = replay_mod.build_container(
                replay_mod.synthetic_manifest(),
                replay_mod.synthetic_records(3))
            (td / "syn.othp").write_bytes(syn)
            with contextlib.redirect_stdout(io.StringIO()):
                rc = main(["fit", "--frames", str(td / "syn.othp"),
                       "--targets", str(td / "t.json"),
                       "--start-config", str(td / "c.json"),
                       "--out-proposal", str(td / "p2.json"),
                       "--out-report", str(td / "r2.md")])
            assert rc == 2 and not (td / "p2.json").exists() \
                and (td / "r2.md").exists(), rc
        return (f"e2e recovered {r['correction_params']}; synthetic/"
                "session/hash/blacklist/overlap gates reject")
    check("frame e2e decode+fit; identity/synthetic gates; CLI rc",
          gates_and_e2e)

    passed = sum(1 for c in cases if c["ok"])
    print(json.dumps({"self_test": "PASS" if passed == len(cases)
                      else "FAIL",
                      "passed": passed, "total": len(cases),
                      "evidence_grade": "synthetic_only",
                      "cases": cases}, indent=2, sort_keys=True))
    return 0 if passed == len(cases) else 1


if __name__ == "__main__":
    sys.exit(main())
