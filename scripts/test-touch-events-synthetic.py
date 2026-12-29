#!/usr/bin/env python3
# UNVERIFIED SYNTHETIC HOST-SIDE TESTS ONLY -- ONYX-LINUX touch events.
#
# Purpose (parallel BJ): reference model + synthetic tests for the
# tracking/event-synthesis layer specified in
# docs/nixos/TOUCH_DAEMON_2026-12-24.md sections 4 and 9 (parallel BE)
# and the uinput spec in docs/nixos/TOUCH_CALIBRATION_2026-12-24.md
# section 3 (parallel BA). Input is the decoded contact list
# (track_id + pixel coordinates, cf. scripts/thp-decoder-synthetic.py
# parallel AT); output is a Linux MT type-B event sequence destined
# for a fake uinput sink. No /dev/uinput, no device, no subprocess,
# no network; stdlib only.
#
# Rules modelled (BE section 4 / BA section 3):
#   * 10 slots; track_id -> slot map, slot reusable only after release.
#   * New contact: ABS_MT_SLOT + ABS_MT_TRACKING_ID (!=-1) + X + Y.
#     Move: only changed coordinates. Lift: ABS_MT_TRACKING_ID=-1.
#   * BTN_TOUCH 1 on first press, 0 when the last contact lifts;
#     every frame batch ends with SYN_REPORT.
#   * Coordinates rounded to integer pixels, clamped 0..1279/0..2771.
#   * ABS_X/ABS_Y, ABS_MT_PRESSURE, ABS_MT_TOUCH_MAJOR are never
#     emitted (no fabricated pressure/area).
#   * Frame-stream stall beyond the placeholder timeout (200 ms,
#     BE section 4, to be fixed after frame-rate measurement)
#     releases every contact; recovery uses new track_ids.
#   * Rejected frames (palm/saturation, AT fail-closed) release
#     active contacts instead of freezing them at the last position.
#   * No smoothing in the event layer: coordinates pass through
#     exactly (round+clamp only), jitter is a decoder-layer metric.
#
# Ambiguities resolved fail-closed in this model (design decisions,
# to be confirmed at implementation/G3, not device facts):
#   * Duplicate/invalid track_id or non-finite coordinate in a frame
#     rejects the whole frame and releases all contacts: identity
#     ambiguity must never leave a stuck or misattributed press.
#   * More contacts than slots: existing contacts keep their slots,
#     excess new contacts are dropped (counted), never evicting.
#   * Lifts are emitted before new presses within a frame so a
#     freed slot can be reused in the same batch.
#   * An empty frame with nothing active emits a lone SYN_REPORT
#     (frame boundary is still observable); release_all() with
#     nothing active emits nothing (idempotent shutdown path).
#
# A PASS proves event-synthesis logic self-consistency on synthetic
# inputs only. It is NOT device evidence and never means touch works
# on onyx; G3 on-device criteria remain untouched.
import argparse
import json
import math
import sys
from dataclasses import dataclass, field

PANEL_W = 1280           # BA section 3 ABS domain: X 0..1279
PANEL_H = 2772           #                       Y 0..2771
MAX_SLOTS = 10           # BA section 1 / BE section 4 (to re-measure)
STALL_TIMEOUT_MS = 200   # BE section 4 placeholder, NOT calibrated

# Event vocabulary: the complete set this layer may ever emit.
ABS_MT_SLOT = "ABS_MT_SLOT"
ABS_MT_TRACKING_ID = "ABS_MT_TRACKING_ID"
ABS_MT_POSITION_X = "ABS_MT_POSITION_X"
ABS_MT_POSITION_Y = "ABS_MT_POSITION_Y"
BTN_TOUCH = "BTN_TOUCH"
SYN_REPORT = "SYN_REPORT"
ALLOWED_CODES = {ABS_MT_SLOT, ABS_MT_TRACKING_ID, ABS_MT_POSITION_X,
                 ABS_MT_POSITION_Y, BTN_TOUCH, SYN_REPORT}
FORBIDDEN_CODES = {"ABS_X", "ABS_Y", "ABS_MT_PRESSURE",
                   "ABS_MT_TOUCH_MAJOR", "ABS_MT_WIDTH_MAJOR"}


class EventError(ValueError):
    pass


@dataclass
class ContactIn:
    """One decoded contact as handed over by the AT decoder layer."""
    track_id: int
    x_px: float
    y_px: float


def _round_clamp(v, hi):
    # round half up (not banker's rounding), then clamp to ABS domain
    return min(max(int(math.floor(v + 0.5)), 0), hi)


@dataclass
class TouchEventSynthesizer:
    """track_id contacts -> MT type-B events. Pure logic, no I/O."""
    max_slots: int = MAX_SLOTS
    panel_w: int = PANEL_W
    panel_h: int = PANEL_H
    stall_timeout_ms: int = STALL_TIMEOUT_MS
    _slot_of: dict = field(default_factory=dict)   # track_id -> slot
    _pos: dict = field(default_factory=dict)       # track_id -> (x, y) ints
    _last_frame_ms: object = None
    counters: dict = field(default_factory=lambda: {
        "frames": 0, "rejected_frames": 0, "dropped_excess": 0,
        "stall_releases": 0, "forced_releases": 0})

    def __post_init__(self):
        if self.max_slots <= 0:
            raise EventError("max_slots must be positive")
        if self.panel_w <= 0 or self.panel_h <= 0:
            raise EventError("panel geometry must be positive")
        if self.stall_timeout_ms <= 0:
            raise EventError("stall timeout must be positive")

    @property
    def active(self):
        return dict(self._slot_of)

    def _validate_frame(self, contacts, now_ms):
        if isinstance(now_ms, bool) or not isinstance(now_ms, (int, float)) \
                or not math.isfinite(now_ms):
            raise EventError("timestamp must be a finite number")
        if self._last_frame_ms is not None and now_ms < self._last_frame_ms:
            raise EventError("timestamp moved backwards")
        seen = set()
        for c in contacts:
            if isinstance(c.track_id, bool) \
                    or not isinstance(c.track_id, int) or c.track_id < 0:
                raise EventError("track_id must be a non-negative int")
            if c.track_id in seen:
                raise EventError("duplicate track_id in frame")
            seen.add(c.track_id)
            for v in (c.x_px, c.y_px):
                if isinstance(v, bool) or not isinstance(v, (int, float)) \
                        or not math.isfinite(v):
                    raise EventError("coordinate must be finite")

    def _release_events(self, track_ids):
        """Lift events for the given active tracks, slot order."""
        ev = []
        for tid in sorted(track_ids, key=lambda t: self._slot_of[t]):
            ev.append((ABS_MT_SLOT, self._slot_of[tid]))
            ev.append((ABS_MT_TRACKING_ID, -1))
            del self._slot_of[tid]
            del self._pos[tid]
        return ev

    def _finish(self, ev, had_active):
        if had_active and not self._slot_of:
            ev.append((BTN_TOUCH, 0))
        ev.append((SYN_REPORT, 0))
        return ev

    def frame(self, contacts, now_ms):
        """One decoded frame -> event batch ending in SYN_REPORT."""
        contacts = list(contacts)
        try:
            self._validate_frame(contacts, now_ms)
        except EventError:
            # identity/coordinate ambiguity: fail closed, no stuck press
            self.counters["rejected_frames"] += 1
            return self.release_all("invalid_frame", now_ms=now_ms)
        self.counters["frames"] += 1
        self._last_frame_ms = now_ms
        had_active = bool(self._slot_of)
        incoming = {c.track_id: c for c in contacts}

        # lifts first: frees slots for reuse within the same batch
        ev = self._release_events(
            [t for t in self._slot_of if t not in incoming])

        # moves: only changed coordinates, slot order, no smoothing
        for tid in sorted((t for t in incoming if t in self._slot_of),
                          key=lambda t: self._slot_of[t]):
            c = incoming[tid]
            xy = (_round_clamp(c.x_px, self.panel_w - 1),
                  _round_clamp(c.y_px, self.panel_h - 1))
            if xy != self._pos[tid]:
                ev.append((ABS_MT_SLOT, self._slot_of[tid]))
                if xy[0] != self._pos[tid][0]:
                    ev.append((ABS_MT_POSITION_X, xy[0]))
                if xy[1] != self._pos[tid][1]:
                    ev.append((ABS_MT_POSITION_Y, xy[1]))
                self._pos[tid] = xy

        # presses: existing contacts are never evicted for newcomers
        free = [s for s in range(self.max_slots)
                if s not in self._slot_of.values()]
        for tid in sorted(t for t in incoming if t not in self._slot_of):
            if not free:
                self.counters["dropped_excess"] += 1
                continue
            slot = free.pop(0)
            c = incoming[tid]
            xy = (_round_clamp(c.x_px, self.panel_w - 1),
                  _round_clamp(c.y_px, self.panel_h - 1))
            self._slot_of[tid] = slot
            self._pos[tid] = xy
            ev.append((ABS_MT_SLOT, slot))
            ev.append((ABS_MT_TRACKING_ID, tid))
            ev.append((ABS_MT_POSITION_X, xy[0]))
            ev.append((ABS_MT_POSITION_Y, xy[1]))

        if not had_active and self._slot_of:
            ev.append((BTN_TOUCH, 1))
        return self._finish(ev, had_active)

    def tick(self, now_ms):
        """Watchdog poll: stall beyond timeout releases everything."""
        if isinstance(now_ms, bool) or not isinstance(now_ms, (int, float)) \
                or not math.isfinite(now_ms):
            raise EventError("timestamp must be a finite number")
        if self._slot_of and self._last_frame_ms is not None \
                and now_ms - self._last_frame_ms > self.stall_timeout_ms:
            self.counters["stall_releases"] += 1
            return self.release_all("stall", now_ms=now_ms)
        return []

    def reject_frame(self, now_ms=None):
        """Decoder rejected this frame (palm/saturation): release,
        never freeze contacts at their last coordinates (BE s.3)."""
        self.counters["rejected_frames"] += 1
        return self.release_all("decoder_reject", now_ms=now_ms)

    def release_all(self, reason="forced", now_ms=None):
        """Backend error / SIGTERM / stall: lift everything once."""
        if now_ms is not None and isinstance(now_ms, (int, float)) \
                and math.isfinite(now_ms):
            self._last_frame_ms = now_ms
        if not self._slot_of:
            return []
        self.counters["forced_releases"] += 1
        ev = self._release_events(list(self._slot_of))
        return self._finish(ev, had_active=True)


def validate_event_stream(batches, max_slots=MAX_SLOTS,
                          panel_w=PANEL_W, panel_h=PANEL_H):
    """Independent MT type-B protocol checker over event batches.

    Reconstructs slot state from scratch; raises EventError on any
    invariant break. Used by the tests (and mutation checks) so the
    synthesizer is not merely asserting against itself.
    """
    slots = {}          # slot -> track_id
    pos = {}            # slot -> [x, y] (None until both reported)
    btn = 0
    for batch in batches:
        if not batch or batch[-1] != (SYN_REPORT, 0):
            raise EventError("batch must end with SYN_REPORT")
        if any(code == SYN_REPORT for code, _ in batch[:-1]):
            raise EventError("SYN_REPORT only at batch end")
        cur = None
        for code, val in batch:
            if code in FORBIDDEN_CODES or code not in ALLOWED_CODES:
                raise EventError("forbidden/unknown code %r" % (code,))
            if isinstance(val, bool) or not isinstance(val, int):
                raise EventError("event value must be int")
            if code == ABS_MT_SLOT:
                if not 0 <= val < max_slots:
                    raise EventError("slot out of range")
                cur = val
            elif code == ABS_MT_TRACKING_ID:
                if cur is None:
                    raise EventError("tracking id without slot select")
                if val == -1:
                    if cur not in slots:
                        raise EventError("lift of inactive slot")
                    del slots[cur]
                    pos.pop(cur, None)
                elif val >= 0:
                    if cur in slots:
                        raise EventError("press on occupied slot")
                    if val in slots.values():
                        raise EventError("track_id active in two slots")
                    slots[cur] = val
                    pos[cur] = [None, None]
                else:
                    raise EventError("tracking id < -1")
            elif code in (ABS_MT_POSITION_X, ABS_MT_POSITION_Y):
                if cur is None or cur not in slots:
                    raise EventError("coordinate for inactive slot")
                hi = panel_w - 1 if code == ABS_MT_POSITION_X else panel_h - 1
                if not 0 <= val <= hi:
                    raise EventError("coordinate out of ABS domain")
                pos[cur][0 if code == ABS_MT_POSITION_X else 1] = val
            elif code == BTN_TOUCH:
                if val not in (0, 1) or val == btn:
                    raise EventError("BTN_TOUCH must toggle")
                btn = val
        for slot, xy in pos.items():
            if xy[0] is None or xy[1] is None:
                raise EventError("active slot missing coordinate at SYN")
        if btn != (1 if slots else 0):
            raise EventError("BTN_TOUCH disagrees with active slots at SYN")
    return {"active_slots": dict(slots), "btn_touch": btn}


def C(tid, x, y):
    return ContactIn(tid, x, y)


def run_tests():
    cases = []

    def rec(name, ok, detail=""):
        cases.append({"name": name, "ok": bool(ok), "detail": str(detail)})

    def codes(ev):
        return [c for c, _ in ev]

    # --- press / move / lift basics ---
    s = TouchEventSynthesizer()
    ev = s.frame([C(7, 100.4, 200.6)], now_ms=0)
    rec("press_sequence",
        ev == [(ABS_MT_SLOT, 0), (ABS_MT_TRACKING_ID, 7),
               (ABS_MT_POSITION_X, 100), (ABS_MT_POSITION_Y, 201),
               (BTN_TOUCH, 1), (SYN_REPORT, 0)], ev)
    ev = s.frame([C(7, 110.0, 201.0)], now_ms=8)
    rec("move_only_changed_axis",
        ev == [(ABS_MT_SLOT, 0), (ABS_MT_POSITION_X, 110),
               (SYN_REPORT, 0)], ev)
    ev = s.frame([C(7, 110.0, 201.0)], now_ms=16)
    rec("stationary_frame_syn_only", ev == [(SYN_REPORT, 0)], ev)
    ev = s.frame([], now_ms=24)
    rec("lift_sequence",
        ev == [(ABS_MT_SLOT, 0), (ABS_MT_TRACKING_ID, -1),
               (BTN_TOUCH, 0), (SYN_REPORT, 0)], ev)
    ev = s.frame([], now_ms=32)
    rec("empty_frame_syn_only", ev == [(SYN_REPORT, 0)], ev)

    # --- rounding / clamp / no smoothing ---
    s = TouchEventSynthesizer()
    ev = s.frame([C(1, 0.5, 2771.5)], now_ms=0)
    rec("round_half_up_and_clamp_hi",
        (ABS_MT_POSITION_X, 1) in ev and (ABS_MT_POSITION_Y, 2771) in ev, ev)
    s = TouchEventSynthesizer()
    ev = s.frame([C(1, -50.0, 99999.0)], now_ms=0)
    rec("clamp_to_abs_domain",
        (ABS_MT_POSITION_X, 0) in ev and (ABS_MT_POSITION_Y, 2771) in ev, ev)
    s = TouchEventSynthesizer()
    xs = []
    for i, x in enumerate([100.0, 130.0, 100.0, 130.0]):
        ev = s.frame([C(1, x, 500.0)], now_ms=i * 8)
        xs += [v for c, v in ev if c == ABS_MT_POSITION_X]
    rec("no_event_layer_smoothing", xs == [100, 130, 100, 130], xs)

    # --- multi-touch slots, BTN edges, slot reuse ---
    s = TouchEventSynthesizer()
    batches = [s.frame([C(10, 100, 100), C(11, 200, 200)], now_ms=0)]
    rec("two_press_one_btn_edge",
        codes(batches[0]).count(BTN_TOUCH) == 1
        and s.active == {10: 0, 11: 1}, batches[0])
    batches.append(s.frame([C(11, 200, 200)], now_ms=8))
    rec("partial_lift_keeps_btn",
        BTN_TOUCH not in codes(batches[1]) and s.active == {11: 1},
        batches[1])
    batches.append(s.frame([C(11, 200, 200), C(12, 300, 300)], now_ms=16))
    rec("freed_slot_reused_lowest_first", s.active == {11: 1, 12: 0},
        s.active)
    batches.append(s.frame([C(13, 400, 400)], now_ms=24))
    rec("same_frame_lift_then_press_reuses_slot",
        s.active == {13: 0}
        and batches[3].index((ABS_MT_TRACKING_ID, -1))
        < batches[3].index((ABS_MT_TRACKING_ID, 13)), batches[3])
    batches.append(s.frame([], now_ms=32))
    try:
        state = validate_event_stream(batches)
    except EventError as e:
        state = {"error": str(e)}
    rec("validator_accepts_multitouch_stream",
        state == {"active_slots": {}, "btn_touch": 0}, state)

    # --- slot exhaustion: never evict, drop excess, recover ---
    s = TouchEventSynthesizer()
    ev = s.frame([C(i, 10 * i, 10 * i) for i in range(12)], now_ms=0)
    try:
        btn = validate_event_stream([ev])["btn_touch"]
    except EventError:
        btn = None
    rec("excess_contacts_dropped_not_evicted",
        len(s.active) == 10 and s.counters["dropped_excess"] == 2
        and btn == 1, s.active)
    ev2 = s.frame([C(i, 10 * i, 10 * i) for i in range(2, 12)], now_ms=8)
    rec("dropped_contact_admitted_after_lift",
        10 in s.active and 11 in s.active and len(s.active) == 10,
        s.active)
    try:
        validate_event_stream([ev, ev2])
        rec("validator_accepts_exhaustion_stream", True, "")
    except EventError as e:
        rec("validator_accepts_exhaustion_stream", False, e)

    # --- stall expiry (placeholder 200 ms) ---
    s = TouchEventSynthesizer()
    s.frame([C(5, 100, 100)], now_ms=1000)
    rec("tick_at_timeout_no_release", s.tick(1200) == [] and s.active, "")
    ev = s.tick(1201)
    rec("stall_releases_all",
        (ABS_MT_TRACKING_ID, -1) in ev and (BTN_TOUCH, 0) in ev
        and not s.active and s.counters["stall_releases"] == 1, ev)
    rec("tick_idle_noop", s.tick(5000) == [], "")
    ev = s.frame([C(6, 100, 100)], now_ms=5008)
    rec("recovery_after_stall_new_track",
        (ABS_MT_TRACKING_ID, 6) in ev and (BTN_TOUCH, 1) in ev, ev)

    # --- decoder reject / forced release: no frozen contacts ---
    s = TouchEventSynthesizer()
    s.frame([C(5, 100, 100), C(6, 200, 200)], now_ms=0)
    ev = s.reject_frame(now_ms=8)
    rec("decoder_reject_releases_all",
        codes(ev).count(ABS_MT_TRACKING_ID) == 2
        and (BTN_TOUCH, 0) in ev and not s.active, ev)
    rec("release_all_idempotent", s.release_all() == [], "")
    s.frame([C(5, 100, 100)], now_ms=16)
    ev = s.release_all("sigterm")
    rec("forced_release_lifts_once",
        (ABS_MT_TRACKING_ID, -1) in ev and s.release_all() == [], ev)

    # --- invalid frames fail closed ---
    for name, bad in [
            ("duplicate_track_id", [C(5, 1, 1), C(5, 2, 2)]),
            ("negative_track_id", [C(-1, 1, 1)]),
            ("nan_coordinate", [C(5, float("nan"), 1)]),
            ("inf_coordinate", [C(5, 1, float("inf"))]),
            ("bool_track_id", [C(True, 1, 1)])]:
        s = TouchEventSynthesizer()
        s.frame([C(9, 100, 100)], now_ms=0)
        ev = s.frame(bad, now_ms=8)
        rec("invalid_frame_%s_releases_all" % name,
            not s.active and (ABS_MT_TRACKING_ID, -1) in ev
            and (BTN_TOUCH, 0) in ev
            and s.counters["rejected_frames"] == 1, ev)
    s = TouchEventSynthesizer()
    s.frame([C(9, 100, 100)], now_ms=100)
    ev = s.frame([C(9, 100, 100)], now_ms=50)
    rec("backwards_timestamp_releases_all",
        not s.active and (BTN_TOUCH, 0) in ev, ev)

    # --- vocabulary: never fabricated pressure/area/single-touch ---
    s = TouchEventSynthesizer()
    all_ev = []
    all_ev += s.frame([C(1, 10, 10), C(2, 20, 20)], now_ms=0)
    all_ev += s.frame([C(1, 30, 30)], now_ms=8)
    all_ev += s.reject_frame(now_ms=16)
    rec("vocabulary_whitelist_only",
        set(codes(all_ev)) <= ALLOWED_CODES
        and not (set(codes(all_ev)) & FORBIDDEN_CODES), codes(all_ev))

    # --- determinism + order independence of input list ---
    def run(order):
        s = TouchEventSynthesizer()
        out = [s.frame([C(t, t * 10, t * 20) for t in order], now_ms=0),
               s.frame([C(t, t * 10 + 1, t * 20) for t in order], now_ms=8),
               s.frame([], now_ms=16)]
        return out
    rec("deterministic_and_input_order_independent",
        run([3, 1, 2]) == run([1, 2, 3]) == run([3, 1, 2]), "")

    # --- validator mutation checks: it must be able to fail ---
    good = [[(ABS_MT_SLOT, 0), (ABS_MT_TRACKING_ID, 7),
             (ABS_MT_POSITION_X, 1), (ABS_MT_POSITION_Y, 2),
             (BTN_TOUCH, 1), (SYN_REPORT, 0)],
            [(ABS_MT_SLOT, 0), (ABS_MT_TRACKING_ID, -1),
             (BTN_TOUCH, 0), (SYN_REPORT, 0)]]
    mutations = {
        "missing_syn": [good[0][:-1]],
        "press_without_coords": [[(ABS_MT_SLOT, 0),
                                  (ABS_MT_TRACKING_ID, 7),
                                  (BTN_TOUCH, 1), (SYN_REPORT, 0)]],
        "coord_inactive_slot": [[(ABS_MT_SLOT, 3),
                                 (ABS_MT_POSITION_X, 1), (SYN_REPORT, 0)]],
        "lift_inactive_slot": [[(ABS_MT_SLOT, 0),
                                (ABS_MT_TRACKING_ID, -1), (SYN_REPORT, 0)]],
        "btn_disagrees": [[(ABS_MT_SLOT, 0), (ABS_MT_TRACKING_ID, 7),
                           (ABS_MT_POSITION_X, 1), (ABS_MT_POSITION_Y, 2),
                           (SYN_REPORT, 0)]],
        "forbidden_pressure": [[(ABS_MT_SLOT, 0),
                                (ABS_MT_TRACKING_ID, 7),
                                (ABS_MT_POSITION_X, 1),
                                (ABS_MT_POSITION_Y, 2),
                                ("ABS_MT_PRESSURE", 50),
                                (BTN_TOUCH, 1), (SYN_REPORT, 0)]],
        "coord_out_of_domain": [[(ABS_MT_SLOT, 0),
                                 (ABS_MT_TRACKING_ID, 7),
                                 (ABS_MT_POSITION_X, 1280),
                                 (ABS_MT_POSITION_Y, 2),
                                 (BTN_TOUCH, 1), (SYN_REPORT, 0)]],
        "double_press_same_slot": [good[0],
                                   [(ABS_MT_SLOT, 0),
                                    (ABS_MT_TRACKING_ID, 8),
                                    (ABS_MT_POSITION_X, 1),
                                    (ABS_MT_POSITION_Y, 2),
                                    (SYN_REPORT, 0)]],
    }
    for name, stream in mutations.items():
        try:
            validate_event_stream(stream)
            rec("validator_rejects_%s" % name, False, "accepted mutation")
        except EventError:
            rec("validator_rejects_%s" % name, True, "")
    try:
        rec("validator_accepts_good_stream",
            validate_event_stream(good)["btn_touch"] == 0, "")
    except EventError as e:
        rec("validator_accepts_good_stream", False, e)

    # --- config validation ---
    for name, kw in [("zero_slots", {"max_slots": 0}),
                     ("zero_stall", {"stall_timeout_ms": 0}),
                     ("zero_panel", {"panel_w": 0})]:
        try:
            TouchEventSynthesizer(**kw)
            rec("config_rejects_%s" % name, False, "accepted")
        except EventError:
            rec("config_rejects_%s" % name, True, "")

    ok = all(c["ok"] for c in cases)
    return ok, cases


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="touch event-synthesis synthetic tests (UNVERIFIED)")
    ap.add_argument("--json", action="store_true")
    ap.parse_args(argv)
    ok, cases = run_tests()
    print(json.dumps({
        "self_test": "PASS" if ok else "FAIL", "synthetic_only": True,
        "evidence_grade": "host-side synthetic logic test; NOT onyx "
                          "touch/device evidence",
        "note": "Reference model of TOUCH_DAEMON_2026-12-24.md s.4/s.9 "
                "and TOUCH_CALIBRATION_2026-12-24.md s.3; slot count "
                "and stall timeout are placeholders pending G3.",
        "passed": sum(1 for c in cases if c["ok"]), "total": len(cases),
        "cases": cases}, indent=2, ensure_ascii=False))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
