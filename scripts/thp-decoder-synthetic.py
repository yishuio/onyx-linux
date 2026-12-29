#!/usr/bin/env python3
# UNVERIFIED SYNTHETIC HOST-SIDE PROTOTYPE ONLY -- ONYX-LINUX THP decoder.
#
# Purpose (parallel AT): prove, on synthetic frames only, that a
# host-side decoder can turn an 18x39 mutual-capacitance differential
# matrix into sub-cell touch coordinates for the 1280x2772 panel
# (cell pitch ~71 px, so sub-cell interpolation decides quality).
#
# Anchors (docs/hardware/DTBO_PANEL_TOUCH_2026-12-24.md,
# PANEL_TOUCH_DEEPDIVE.md section 2):
#   * 18x39 geometry: CONFIRMED by same-version dtbo MP criteria
#     (702 = 18x39, SelfTX 18, SelfRX 39). MP limits are factory
#     test criteria, NOT decoder thresholds -- none are used here.
#   * Frame shape "64 B header + 18x39 int16 column-major" is a
#     third-party hakios-onyx (XNU) clue, NOT verified on Linux.
#     This prototype therefore treats header size, byte order,
#     major order and sign as explicit config, defaulting to that
#     clue, and self-tests the alternatives it claims to support.
#   * Baseline / amplitude / noise / sigma / thresholds below are
#     SYNTHETIC placeholders. Real values require recorded frames
#     from the device (probe-gated); yupei's 60x40 numbers must not
#     be copied. Axis orientation, edge compensation, palm rules
#     and the kernel interface (/dev/xiaomi-touch vs
#     /proc/nvt_thp_*) are all still UNKNOWN for onyx.
#
# A PASS proves decoder logic self-consistency on synthetic inputs
# only. It is NOT device evidence and never means touch works.
# Stdlib only, no subprocess, no network, no device access.
import argparse
import json
import math
import random
import struct
import sys
from dataclasses import dataclass, field

COLS = 18            # x cells (SelfTX count, dtbo-confirmed)
ROWS = 39            # y cells (SelfRX count, dtbo-confirmed)
PANEL_W = 1280
PANEL_H = 2772
HEADER_BYTES = 64    # third-party clue, config-overridable


class FrameError(ValueError):
    pass


@dataclass
class DecoderConfig:
    cols: int = COLS
    rows: int = ROWS
    panel_w: int = PANEL_W
    panel_h: int = PANEL_H
    header_bytes: int = HEADER_BYTES
    byte_order: str = "<"          # int16 endianness in frame
    column_major: bool = True      # clue: index = col*rows + row
    sign: int = +1                 # +1 finger raises diff, -1 lowers
    # Synthetic placeholder thresholds (counts). NOT calibrated.
    threshold: float = 120.0       # cell counts above baseline = active
    peak_min: float = 300.0        # component peak must reach this
    min_cells: int = 3             # smaller components = noise spikes
    max_cells: int = 90            # larger = palm / common-mode fault
    max_width_cells: float = 7.0   # component bbox extent limit
    peak_separation: float = 2.2   # min cell distance between peaks
    peak_ratio: float = 0.45       # secondary peak >= ratio * primary
    saturated_fraction: float = 0.5
    # Affine cell->pixel calibration placeholders (identity).
    # Real edge compensation must come from recorded frames.
    swap_xy: bool = False
    flip_x: bool = False
    flip_y: bool = False
    scale_x: float = 1.0
    scale_y: float = 1.0
    offset_x_px: float = 0.0
    offset_y_px: float = 0.0

    def validate(self):
        if self.cols <= 0 or self.rows <= 0:
            raise FrameError("geometry must be positive")
        if self.byte_order not in ("<", ">"):
            raise FrameError("byte_order must be '<' or '>'")
        if self.sign not in (+1, -1):
            raise FrameError("sign must be +1 or -1")
        if not (0 < self.threshold < self.peak_min):
            raise FrameError("need 0 < threshold < peak_min")
        if not (1 <= self.min_cells <= self.max_cells <= self.cols * self.rows):
            raise FrameError("cell-count limits out of range")
        if self.scale_x <= 0 or self.scale_y <= 0:
            raise FrameError("calibration scale must be positive")


@dataclass
class Contact:
    cx: float                 # sub-cell x, cell units, 0..cols-1 centres
    cy: float                 # sub-cell y, cell units, 0..rows-1 centres
    x_px: float
    y_px: float
    peak: float
    mass: float
    cells: int
    method: str               # "log-parabola" | "centroid"
    edge: bool                # blob truncated by matrix border
    track_id: int = -1


# ---------------------------------------------------------------- frame I/O
def parse_frame(data: bytes, cfg: DecoderConfig):
    """bytes -> rows-major matrix m[row][col] of raw int16 counts."""
    cfg.validate()
    n = cfg.cols * cfg.rows
    want = cfg.header_bytes + 2 * n
    if len(data) != want:
        raise FrameError(f"frame length {len(data)} != expected {want}")
    vals = struct.unpack_from(f"{cfg.byte_order}{n}h", data, cfg.header_bytes)
    m = [[0.0] * cfg.cols for _ in range(cfg.rows)]
    for i, v in enumerate(vals):
        if cfg.column_major:
            col, row = divmod(i, cfg.rows)
        else:
            row, col = divmod(i, cfg.cols)
        m[row][col] = float(v)
    return m


def encode_frame(matrix, cfg: DecoderConfig, header: bytes = b"") -> bytes:
    """Inverse of parse_frame; used by the synthetic generator/tests."""
    cfg.validate()
    if len(matrix) != cfg.rows or any(len(r) != cfg.cols for r in matrix):
        raise FrameError("matrix shape mismatch")
    vals = []
    if cfg.column_major:
        order = [(r, c) for c in range(cfg.cols) for r in range(cfg.rows)]
    else:
        order = [(r, c) for r in range(cfg.rows) for c in range(cfg.cols)]
    for r, c in order:
        v = int(round(matrix[r][c]))
        if not -32768 <= v <= 32767:
            raise FrameError("cell value outside int16")
        vals.append(v)
    hdr = (header + b"\x00" * cfg.header_bytes)[:cfg.header_bytes]
    return hdr + struct.pack(f"{cfg.byte_order}{len(vals)}h", *vals)


# ---------------------------------------------------------------- decoding
def _components(active, rows, cols):
    seen = [[False] * cols for _ in range(rows)]
    comps = []
    for r in range(rows):
        for c in range(cols):
            if not active[r][c] or seen[r][c]:
                continue
            stack, cells = [(r, c)], []
            seen[r][c] = True
            while stack:
                y, x = stack.pop()
                cells.append((y, x))
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        ny, nx = y + dy, x + dx
                        if (0 <= ny < rows and 0 <= nx < cols
                                and active[ny][nx] and not seen[ny][nx]):
                            seen[ny][nx] = True
                            stack.append((ny, nx))
            comps.append(cells)
    return comps


def _peaks(cells, sig, cfg):
    """Local maxima inside a component, strongest first, separated."""
    cellset = set(cells)
    cand = []
    for (r, c) in cells:
        v = sig[r][c]
        if all(sig[ny][nx] <= v
               for ny in range(r - 1, r + 2) for nx in range(c - 1, c + 2)
               if (ny, nx) in cellset and (ny, nx) != (r, c)):
            cand.append((v, r, c))
    cand.sort(reverse=True)
    if not cand:
        return []
    top = cand[0][0]
    peaks = []
    for v, r, c in cand:
        if v < cfg.peak_ratio * top:
            continue
        if all(math.hypot(r - pr, c - pc) >= cfg.peak_separation
               for _, pr, pc in peaks):
            peaks.append((v, r, c))
    return peaks


def _log_parabola(sig, r, c, rows, cols):
    """3-point Gaussian (log-parabola) sub-cell offset per axis.

    Exact for a noiseless Gaussian blob. Returns (dx, dy) in cells
    or None when a neighbour is missing/weak or curvature is wrong
    (edge truncation, plateau, noise) -- caller falls back to the
    centroid rather than emitting a confident wrong offset.
    """
    if r <= 0 or r >= rows - 1 or c <= 0 or c >= cols - 1:
        return None
    centre = sig[r][c]
    if centre <= 0:
        return None
    out = []
    for a, b in ((sig[r][c - 1], sig[r][c + 1]),
                 (sig[r - 1][c], sig[r + 1][c])):
        if a <= 0.05 * centre or b <= 0.05 * centre:
            return None
        la, lc, lb = math.log(a), math.log(centre), math.log(b)
        denom = la - 2.0 * lc + lb
        if denom >= -1e-9:            # not concave: not a Gaussian peak
            return None
        off = 0.5 * (la - lb) / denom
        if abs(off) > 0.5:            # peak cell would not be the max
            return None
        out.append(off)
    return out[0], out[1]


def _edge_offset(v0, v1, v2):
    """One-sided log-parabola for a peak on the matrix border.

    Fits log-values at inward distances 0,1,2 and returns the vertex
    distance inward from the border cell (negative = centre lies
    outside the matrix, as for a touch at the panel edge). Returns
    None on weak/non-concave data; caller keeps the centroid.
    Extrapolation is noise-sensitive, hence the caller's blend and
    the tight vertex bound.
    """
    if v0 <= 0 or v1 <= 0.02 * v0 or v2 <= 0.02 * v0:
        return None
    y0, y1, y2 = math.log(v0), math.log(v1), math.log(v2)
    a = 0.5 * (y0 - 2.0 * y1 + y2)
    if a >= -1e-9:
        return None
    b = 0.5 * (-3.0 * y0 + 4.0 * y1 - y2)
    vertex = -b / (2.0 * a)
    if not -0.6 <= vertex <= 0.6:
        return None
    return vertex


def _axis_offsets(sig, r, c, rows, cols):
    """(dx, dy) sub-cell offsets, using one-sided fits at borders."""
    centre = sig[r][c]
    if c == 0:
        t = _edge_offset(centre, sig[r][1], sig[r][2])
        dx = t
    elif c == cols - 1:
        t = _edge_offset(centre, sig[r][c - 1], sig[r][c - 2])
        dx = -t if t is not None else None
    else:
        off = _log_parabola(sig, r, c, rows, cols)
        dx = off[0] if off else None
    if r == 0:
        t = _edge_offset(centre, sig[1][c], sig[2][c])
        dy = t
    elif r == rows - 1:
        t = _edge_offset(centre, sig[r - 1][c], sig[r - 2][c])
        dy = -t if t is not None else None
    else:
        off = _log_parabola(sig, r, c, rows, cols)
        dy = off[1] if off else None
    if dx is None and dy is None:
        return None
    return dx, dy


def _centroid(cells, sig, cfg):
    """Threshold-clipped weighted centroid; robust, slightly biased
    toward cell centres and inward at edges (flagged via `edge`)."""
    mass = sx = sy = 0.0
    for r, c in cells:
        w = max(sig[r][c] - cfg.threshold, 0.0)
        mass += w
        sx += w * c
        sy += w * r
    if mass <= 0:
        return None
    return sx / mass, sy / mass, mass


def cell_to_pixel(cx, cy, cfg):
    if cfg.swap_xy:
        cx, cy = cy, cx
    x = (cx + 0.5) / cfg.cols * cfg.panel_w
    y = (cy + 0.5) / cfg.rows * cfg.panel_h
    if cfg.flip_x:
        x = cfg.panel_w - x
    if cfg.flip_y:
        y = cfg.panel_h - y
    x = (x - cfg.panel_w / 2.0) * cfg.scale_x + cfg.panel_w / 2.0 + cfg.offset_x_px
    y = (y - cfg.panel_h / 2.0) * cfg.scale_y + cfg.panel_h / 2.0 + cfg.offset_y_px
    return (min(max(x, 0.0), cfg.panel_w - 1.0),
            min(max(y, 0.0), cfg.panel_h - 1.0))


def decode(matrix, cfg: DecoderConfig, baseline=None):
    """Matrix (or baseline-subtracted signal) -> (contacts, rejects).

    Fail-closed: malformed shapes and saturated/common-mode frames
    raise FrameError; palm-sized components are reported as rejects,
    never silently turned into contacts.
    """
    cfg.validate()
    if len(matrix) != cfg.rows or any(len(r) != cfg.cols for r in matrix):
        raise FrameError("matrix shape mismatch")
    if baseline is not None and (
            len(baseline) != cfg.rows
            or any(len(r) != cfg.cols for r in baseline)):
        raise FrameError("baseline shape mismatch")
    sig = [[cfg.sign * (matrix[r][c] - (baseline[r][c] if baseline else 0.0))
            for c in range(cfg.cols)] for r in range(cfg.rows)]
    flat = [v for row in sig for v in row]
    if any(not math.isfinite(v) for v in flat):
        raise FrameError("non-finite cell value")
    n_sat = sum(1 for v in flat if v >= 32000)
    if n_sat > cfg.saturated_fraction * len(flat):
        raise FrameError("frame saturated / common-mode fault")

    active = [[sig[r][c] > cfg.threshold for c in range(cfg.cols)]
              for r in range(cfg.rows)]
    contacts, rejects = [], []
    for cells in _components(active, cfg.rows, cfg.cols):
        peak = max(sig[r][c] for r, c in cells)
        rs = [r for r, _ in cells]
        cs = [c for _, c in cells]
        width = max(max(cs) - min(cs), max(rs) - min(rs)) + 1
        if peak < cfg.peak_min or len(cells) < cfg.min_cells:
            rejects.append({"reason": "weak/small", "cells": len(cells),
                            "peak": peak})
            continue
        if len(cells) > cfg.max_cells or width > cfg.max_width_cells:
            rejects.append({"reason": "palm/oversized", "cells": len(cells),
                            "peak": peak, "width": width})
            continue
        peaks = _peaks(cells, sig, cfg)
        if not peaks:
            rejects.append({"reason": "no-peak", "cells": len(cells)})
            continue
        # Split merged fingers: assign each cell to its nearest peak.
        groups = [[] for _ in peaks]
        for (r, c) in cells:
            k = min(range(len(peaks)),
                    key=lambda i: (r - peaks[i][1]) ** 2 + (c - peaks[i][2]) ** 2)
            groups[k].append((r, c))
        for (pv, pr, pc), group in zip(peaks, groups):
            if len(group) < cfg.min_cells and len(peaks) > 1:
                continue
            cent = _centroid(group, sig, cfg)
            if cent is None:
                continue
            cx, cy, mass = cent
            method = "centroid"
            if len(peaks) == 1:
                off = _axis_offsets(sig, pr, pc, cfg.rows, cfg.cols)
                if off is not None:
                    # Blend: log-parabola is exact for a clean Gaussian
                    # but noise-sensitive; centroid is the opposite.
                    if off[0] is not None:
                        cx = 0.65 * (pc + off[0]) + 0.35 * cx
                    if off[1] is not None:
                        cy = 0.65 * (pr + off[1]) + 0.35 * cy
                    method = "log-parabola+centroid"
            edge = (min(cs) == 0 or max(cs) == cfg.cols - 1
                    or min(rs) == 0 or max(rs) == cfg.rows - 1)
            x_px, y_px = cell_to_pixel(cx, cy, cfg)
            contacts.append(Contact(cx=cx, cy=cy, x_px=x_px, y_px=y_px,
                                    peak=pv, mass=mass, cells=len(group),
                                    method=method, edge=edge))
    contacts.sort(key=lambda k: (-k.peak, k.cy, k.cx))
    return contacts, rejects


# ---------------------------------------------------------------- tracking
@dataclass
class Tracker:
    """Nearest-neighbour ID assignment with velocity prediction and
    a short dropout grace. Synthetic logic only."""
    max_dist_cells: float = 3.0
    grace_frames: int = 2
    _next_id: int = 0
    _tracks: dict = field(default_factory=dict)  # id -> [cx, cy, vx, vy, miss]

    def update(self, contacts):
        pairs = []
        for tid, (tx, ty, vx, vy, _miss) in self._tracks.items():
            for i, k in enumerate(contacts):
                d = math.hypot(k.cx - (tx + vx), k.cy - (ty + vy))
                if d <= self.max_dist_cells:
                    pairs.append((d, tid, i))
        pairs.sort()
        used_t, used_c = set(), set()
        for _d, tid, i in pairs:
            if tid in used_t or i in used_c:
                continue
            used_t.add(tid)
            used_c.add(i)
            contacts[i].track_id = tid
        for i, k in enumerate(contacts):
            if i in used_c:
                tx, ty, vx, vy, _ = self._tracks[k.track_id]
                self._tracks[k.track_id] = [
                    k.cx, k.cy, 0.5 * vx + 0.5 * (k.cx - tx),
                    0.5 * vy + 0.5 * (k.cy - ty), 0]
            else:
                k.track_id = self._next_id
                self._next_id += 1
                self._tracks[k.track_id] = [k.cx, k.cy, 0.0, 0.0, 0]
        for tid in list(self._tracks):
            if tid not in {k.track_id for k in contacts}:
                self._tracks[tid][4] += 1
                if self._tracks[tid][4] > self.grace_frames:
                    del self._tracks[tid]
        return contacts


# ------------------------------------------------------- synthetic generator
def synth_matrix(touches, cfg, baseline_level=0.0, noise=0.0, rng=None,
                 common_mode=0.0, drift_per_col=0.0):
    """touches: list of (cx, cy, amplitude, sigma_cells)."""
    rng = rng or random.Random(0)
    m = []
    for r in range(cfg.rows):
        row = []
        for c in range(cfg.cols):
            v = baseline_level + common_mode + drift_per_col * c
            for (cx, cy, amp, sigma) in touches:
                v += cfg.sign * amp * math.exp(
                    -((c - cx) ** 2 + (r - cy) ** 2) / (2.0 * sigma ** 2))
            if noise:
                v += rng.gauss(0.0, noise)
            row.append(v)
        m.append(row)
    return m


def _err_cells(contact, cx, cy):
    return math.hypot(contact.cx - cx, contact.cy - cy)


# ---------------------------------------------------------------- self-tests
def self_test():
    cfg = DecoderConfig()
    results = []

    def check(name, ok, detail=""):
        results.append((name, bool(ok), detail))

    # 1. frame round-trip, both major orders and endiannesses
    m = synth_matrix([(8.3, 19.7, 1000, 0.9)], cfg)
    for cm in (True, False):
        for bo in ("<", ">"):
            c2 = DecoderConfig(column_major=cm, byte_order=bo)
            back = parse_frame(encode_frame(m, c2), c2)
            check(f"frame round-trip cm={cm} bo={bo}",
                  all(abs(back[r][c] - round(m[r][c])) < 1e-9
                      for r in range(ROWS) for c in range(COLS)))

    # 2. fail-closed framing
    for bad in (b"", b"\x00" * 100, encode_frame(m, cfg) + b"\x00\x00"):
        try:
            parse_frame(bad, cfg)
            check("bad frame length rejected", False)
        except FrameError:
            check("bad frame length rejected", True)
    try:
        decode([[0.0] * COLS] * (ROWS - 1), cfg)
        check("bad matrix shape rejected", False)
    except FrameError:
        check("bad matrix shape rejected", True)
    try:
        decode(synth_matrix([], cfg, baseline_level=32767), cfg)
        check("saturated frame rejected", False)
    except FrameError:
        check("saturated frame rejected", True)

    # 3. empty / noise-only frames produce no contacts
    contacts, _ = decode(synth_matrix([], cfg, noise=15,
                                      rng=random.Random(1)), cfg)
    check("noise-only frame: no contacts", contacts == [])
    contacts, rejects = decode(synth_matrix([(9, 20, 200, 0.9)], cfg), cfg)
    check("sub-peak touch rejected, not reported",
          contacts == [] and len(rejects) == 1)

    # 4. sub-cell accuracy sweep (interior, clean): the core claim
    errs = []
    for fx in (0.0, 0.13, 0.25, 0.37, 0.5, 0.71, 0.9):
        for fy in (0.0, 0.21, 0.5, 0.83):
            cx, cy = 8 + fx, 19 + fy
            contacts, _ = decode(synth_matrix([(cx, cy, 1000, 0.9)], cfg), cfg)
            assert len(contacts) == 1, (cx, cy, contacts)
            errs.append(_err_cells(contacts[0], cx, cy))
    rms = math.sqrt(sum(e * e for e in errs) / len(errs))
    check("clean sub-cell sweep max err < 0.10 cell (~7 px)",
          max(errs) < 0.10, f"max={max(errs):.4f} rms={rms:.4f} cells")
    check("clean sub-cell sweep rms < 0.05 cell",
          rms < 0.05, f"rms={rms:.4f}")

    # 5. accuracy under noise (seeded) and sigma variation
    for sigma in (0.7, 0.9, 1.2):
        errs = []
        for seed in range(20):
            rng = random.Random(100 + seed)
            cx, cy = 5 + rng.random() * 8, 8 + rng.random() * 22
            contacts, _ = decode(
                synth_matrix([(cx, cy, 1000, sigma)], cfg,
                             noise=20, rng=rng), cfg)
            if len(contacts) == 1:
                errs.append(_err_cells(contacts[0], cx, cy))
        check(f"noisy sigma={sigma}: >=19/20 found, max err < 0.20 cell",
              len(errs) >= 19 and max(errs) < 0.20,
              f"found={len(errs)} max={max(errs) if errs else -1:.4f}")

    # 6. baseline subtraction: level + drift + common-mode removed
    base = synth_matrix([], cfg, baseline_level=800, drift_per_col=6)
    frame = synth_matrix([(8.4, 19.6, 1000, 0.9)], cfg,
                         baseline_level=800, drift_per_col=6,
                         common_mode=50)
    contacts, _ = decode(frame, cfg, baseline=base)
    # common_mode 50 remains as a uniform offset below threshold
    check("baseline+drift subtracted, contact found",
          len(contacts) == 1 and _err_cells(contacts[0], 8.4, 19.6) < 0.15)

    # 7. negative polarity
    cfg_neg = DecoderConfig(sign=-1)
    contacts, _ = decode(
        synth_matrix([(8.4, 19.6, 1000, 0.9)], cfg_neg,
                     baseline_level=1000), cfg_neg,
        baseline=synth_matrix([], cfg_neg, baseline_level=1000))
    check("negative-polarity decode",
          len(contacts) == 1 and _err_cells(contacts[0], 8.4, 19.6) < 0.10)

    # 8. two well-separated fingers; two close (merged) fingers
    contacts, _ = decode(synth_matrix(
        [(4.3, 10.6, 1000, 0.9), (13.7, 28.2, 900, 0.9)], cfg), cfg)
    check("two separated fingers", len(contacts) == 2 and
          min(_err_cells(k, 4.3, 10.6) for k in contacts) < 0.10 and
          min(_err_cells(k, 13.7, 28.2) for k in contacts) < 0.10)
    contacts, _ = decode(synth_matrix(
        [(8.0, 19.0, 1000, 0.8), (10.6, 19.4, 950, 0.8)], cfg), cfg)
    check("two close fingers split by peaks", len(contacts) == 2,
          f"got {len(contacts)}")

    # 9. palm-sized blob rejected, finger beside it kept
    contacts, rejects = decode(synth_matrix(
        [(9, 12, 700, 2.6), (9.2, 30.4, 1000, 0.9)], cfg), cfg)
    check("palm rejected, finger kept",
          len(contacts) == 1 and any(r["reason"] == "palm/oversized"
                                     for r in rejects))

    # 10. edge/corner touches: found, flagged edge, bounded error.
    #     Truncation biases any estimator inward; calibration, not
    #     this prototype, owns the correction.
    # cell centres span 0..17 / 0..38; panel edges sit at -0.5/17.5
    # and -0.5/38.5, so +-0.2 beyond the outer centres is the
    # realistic worst case, not 17.8/38.8 (outside the panel).
    for (cx, cy) in [(-0.2, 19.5), (17.2, 19.5), (8.5, -0.2),
                     (8.5, 38.2), (-0.2, -0.2), (17.2, 38.2)]:
        contacts, _ = decode(synth_matrix([(cx, cy, 1000, 0.9)], cfg), cfg)
        check(f"edge touch ({cx},{cy}) found+flagged, err<0.45 cell",
              len(contacts) == 1 and contacts[0].edge
              and _err_cells(contacts[0], cx, cy) < 0.45,
              f"err={_err_cells(contacts[0], cx, cy):.3f}"
              if contacts else "none")

    # 11. pixel mapping: centre, corners, flips, 100x fixed point
    x, y = cell_to_pixel(8.5, 19.0, cfg)
    check("centre maps near panel centre",
          abs(x - PANEL_W / 2) < 40 and abs(y - PANEL_H / 2) < 40)
    x0, y0 = cell_to_pixel(0, 0, cfg)
    x1, y1 = cell_to_pixel(COLS - 1, ROWS - 1, cfg)
    check("corner cells inside panel, pitch ~71px",
          0 < x0 < 71.2 and 0 < y0 < 71.2
          and PANEL_W - 71.2 < x1 < PANEL_W
          and PANEL_H - 71.2 < y1 < PANEL_H)
    xf, _ = cell_to_pixel(0, 0, DecoderConfig(flip_x=True))
    check("flip_x mirrors", abs(xf - (PANEL_W - x0)) < 1e-9)

    # 12. tracking: identity persists through motion + 1-frame dropout,
    #     new finger gets a new id, departed id expires after grace
    trk = Tracker()
    ids = []
    for step in range(6):
        contacts, _ = decode(synth_matrix(
            [(4 + 0.4 * step, 10 + 0.3 * step, 1000, 0.9)], cfg), cfg)
        trk.update(contacts)
        ids.append(contacts[0].track_id)
    check("tracking id stable in motion", len(set(ids)) == 1)
    trk.update([])                       # dropout frame
    contacts, _ = decode(synth_matrix([(6.4, 12.0, 1000, 0.9)], cfg), cfg)
    trk.update(contacts)
    check("tracking id survives 1-frame dropout",
          contacts[0].track_id == ids[0])
    for _ in range(4):
        trk.update([])
    contacts, _ = decode(synth_matrix([(6.4, 12.0, 1000, 0.9)], cfg), cfg)
    trk.update(contacts)
    check("expired track not resurrected", contacts[0].track_id != ids[0])

    # 13. determinism
    m = synth_matrix([(8.3, 19.7, 1000, 0.9)], cfg, noise=10,
                     rng=random.Random(7))
    a, _ = decode(m, cfg)
    b, _ = decode(m, cfg)
    check("deterministic decode",
          [(k.cx, k.cy) for k in a] == [(k.cx, k.cy) for k in b])

    failed = [(n, d) for n, ok, d in results if not ok]
    for name, ok, detail in results:
        print(f"{'PASS' if ok else 'FAIL'}  {name}"
              + (f"  [{detail}]" if detail else ""))
    print(f"\n{len(results) - len(failed)}/{len(results)} PASS "
          f"(synthetic only; NOT device evidence)")
    return 1 if failed else 0


def demo():
    cfg = DecoderConfig()
    frame = synth_matrix([(4.3, 10.6, 1000, 0.9),
                          (13.7, 28.2, 900, 0.9)], cfg,
                         noise=15, rng=random.Random(42))
    contacts, rejects = decode(frame, cfg)
    print(json.dumps({
        "geometry": f"{COLS}x{ROWS}", "panel": [PANEL_W, PANEL_H],
        "contacts": [{"cx": round(k.cx, 3), "cy": round(k.cy, 3),
                      "x_px": round(k.x_px, 1), "y_px": round(k.y_px, 1),
                      "x_100x": round(k.x_px * 100),
                      "y_100x": round(k.y_px * 100),
                      "peak": round(k.peak), "cells": k.cells,
                      "method": k.method, "edge": k.edge}
                     for k in contacts],
        "rejects": rejects,
        "note": "synthetic frame; UNVERIFIED, not device evidence",
    }, indent=2))
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--demo", action="store_true")
    args = ap.parse_args()
    if args.demo:
        sys.exit(demo())
    sys.exit(self_test())
