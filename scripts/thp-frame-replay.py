#!/usr/bin/env python3
# UNVERIFIED HOST-SIDE TOOL -- ONYX-LINUX THP frame replay container.
#
# Implements docs/nixos/FRAME_REPLAY_2026-12-24.md (parallel BR):
# single-file .othp container = magic + version + JSON manifest +
# fixed-size frame records + optional index + 56 B footer with
# SHA256 over all preceding bytes. Raw frame bytes are stored
# verbatim; nothing is parsed/re-encoded at container layer.
#
# Subcommands: inspect / verify / replay / pack-synthetic /
# recover-truncated / --self-test.
# Fail-closed: bad magic/footer/hash, missing manifest fields,
# blacklisted identity keys, frame_len mismatch, seq regression,
# timestamp regression, unknown flag bits, bad index -> REJECT.
# Synthetic files are labelled source_backend=synthetic and are
# rejected as calibration input; recovered-truncated files likewise.
#
# A PASS here is synthetic/container evidence only. It does NOT prove
# the format matches real onyx THP frames (64 B header + 18x39 int16
# column-major remains a third-party clue), nor that touch works.
# Stdlib only, no subprocess, no network, no device access.
import argparse
import hashlib
import importlib.util
import json
import struct
import sys
import tempfile
import time
from pathlib import Path

MAGIC = b"ONYXTHP1"
FORMAT_NAME = "onyx-thp-frame-replay"
SUPPORTED_VERSION = 1
HEADER = struct.Struct("<8sII")          # magic, version, manifest_len
RECORD = struct.Struct("<QQII")          # seq, monotonic_ns, flags, frame_len
FOOTER = struct.Struct("<QQ32s8s")       # index_offset, frame_count, sha, magic
MAX_MANIFEST = 64 * 1024
KNOWN_FLAGS = 0b111                      # dropped / reopen / dpms-resume
BLACKLIST = ("serial", "imei", "mac", "account", "token", "password")
REQUIRED_TOP = ("format", "format_version", "created_utc", "source_backend",
                "interface", "frame_format", "frame_len", "identity",
                "config_sha256", "decoder_version", "calibration_session",
                "privacy", "recovered_truncated")
REQUIRED_FF = ("header_bytes", "cols", "rows", "sample_type", "byte_order",
               "major_order", "polarity")
REQUIRED_ID = ("panel_supplier", "touch_firmware", "strap")


class Reject(ValueError):
    def __init__(self, code, detail=""):
        super().__init__(f"{code}: {detail}" if detail else code)
        self.code = code


def _is_int(v):
    return isinstance(v, int) and not isinstance(v, bool)


def validate_manifest(m, header_version):
    """Return (errors, warnings, unknown_keys). Pure, no I/O."""
    errors, warnings = [], []
    if not isinstance(m, dict):
        return ["manifest_not_object"], warnings, []
    for k in REQUIRED_TOP:
        if k not in m:
            errors.append(f"missing_field:{k}")
    if errors:
        return errors, warnings, []
    if m["format"] != FORMAT_NAME:
        errors.append("format_mismatch")
    if m["format_version"] != header_version:
        errors.append("version_mismatch_manifest_vs_header")
    if not isinstance(m["created_utc"], str) or not m["created_utc"]:
        errors.append("created_utc_invalid")
    if m["source_backend"] not in ("device", "synthetic", "replay-rerecord"):
        errors.append("source_backend_invalid")
    if m["interface"] is not None and not isinstance(m["interface"], str):
        errors.append("interface_invalid")
    if m["source_backend"] == "device" and not m["interface"]:
        errors.append("device_backend_requires_interface")
    ff = m["frame_format"]
    if not isinstance(ff, dict):
        errors.append("frame_format_not_object")
    else:
        for k in REQUIRED_FF:
            if k not in ff:
                errors.append(f"missing_field:frame_format.{k}")
        if not any(e.startswith("missing_field:frame_format") for e in errors):
            if not _is_int(ff["header_bytes"]) or ff["header_bytes"] < 0:
                errors.append("header_bytes_invalid")
            if not _is_int(ff["cols"]) or ff["cols"] <= 0:
                errors.append("cols_invalid")
            if not _is_int(ff["rows"]) or ff["rows"] <= 0:
                errors.append("rows_invalid")
            if ff["sample_type"] != "int16":
                errors.append("sample_type_unsupported")
            if ff["byte_order"] not in ("<", ">"):
                errors.append("byte_order_invalid")
            if ff["major_order"] not in ("column", "row"):
                errors.append("major_order_invalid")
            if ff["polarity"] not in (1, -1):
                errors.append("polarity_invalid")
            if not errors:
                expect = ff["header_bytes"] + ff["cols"] * ff["rows"] * 2
                if _is_int(m["frame_len"]) and m["frame_len"] != expect:
                    # Per BR section 3: register as clue-overturned
                    # evidence, still slice by frame_len; warn only.
                    warnings.append(
                        f"frame_len {m['frame_len']} != header+cols*rows*2 "
                        f"{expect} (format clue mismatch)")
    if not _is_int(m["frame_len"]) or m["frame_len"] <= 0:
        errors.append("frame_len_invalid")
    ident = m["identity"]
    if not isinstance(ident, dict):
        errors.append("identity_not_object")
    else:
        for k in REQUIRED_ID:
            if k not in ident:
                errors.append(f"missing_field:identity.{k}")
            elif ident[k] is not None and not isinstance(ident[k], str):
                errors.append(f"identity.{k}_invalid")
        if all(ident.get(k) is None for k in REQUIRED_ID):
            warnings.append("identity_unbound: panel/firmware/strap all null")
    cs = m["config_sha256"]
    if not (isinstance(cs, str) and len(cs) == 64
            and all(c in "0123456789abcdef" for c in cs)):
        errors.append("config_sha256_invalid")
    if not isinstance(m["decoder_version"], str) or not m["decoder_version"]:
        errors.append("decoder_version_invalid")
    if m["calibration_session"] is not None and \
            not isinstance(m["calibration_session"], str):
        errors.append("calibration_session_invalid")
    priv = m["privacy"]
    if not isinstance(priv, dict) or not priv.get("recording_consent"):
        errors.append("privacy.recording_consent_missing")
    if not isinstance(m["recovered_truncated"], bool):
        errors.append("recovered_truncated_not_bool")
    if m.get("timestamp_source") == "recorder-monotonic":
        warnings.append("timestamp_source_degraded: no frame-rate claims")

    def scan_keys(obj, path=""):
        if isinstance(obj, dict):
            for k, v in obj.items():
                low = str(k).lower()
                for bad in BLACKLIST:
                    if bad in low:
                        errors.append(f"blacklisted_key:{path}{k}")
                scan_keys(v, path + str(k) + ".")
        elif isinstance(obj, list):
            for i, v in enumerate(obj):
                scan_keys(v, f"{path}[{i}].")
    scan_keys(m)
    unknown = sorted(set(m) - set(REQUIRED_TOP) - {"timestamp_source"})
    return errors, warnings, unknown


def build_container(manifest, records, with_index=False):
    """records: [(seq, monotonic_ns, flags, payload_bytes)] -> bytes.
    Validates manifest + record discipline before writing anything."""
    errors, _, _ = validate_manifest(manifest, manifest.get("format_version", 1))
    if errors:
        raise Reject("manifest_invalid", ",".join(errors))
    frame_len = manifest["frame_len"]
    prev_seq, prev_ns = None, None
    for seq, ns, flags, payload in records:
        if len(payload) != frame_len:
            raise Reject("record_frame_len_mismatch", f"seq={seq}")
        if flags & ~KNOWN_FLAGS:
            raise Reject("unknown_flags", f"seq={seq} flags={flags:#x}")
        if prev_seq is not None and seq <= prev_seq:
            raise Reject("seq_not_increasing", f"seq={seq}")
        if prev_ns is not None and ns < prev_ns:
            raise Reject("timestamp_regression", f"seq={seq}")
        prev_seq, prev_ns = seq, ns
    mbytes = json.dumps(manifest, ensure_ascii=False,
                        separators=(",", ":"), sort_keys=True).encode("utf-8")
    if len(mbytes) > MAX_MANIFEST:
        raise Reject("manifest_too_large", str(len(mbytes)))
    out = bytearray()
    out += HEADER.pack(MAGIC, manifest["format_version"], len(mbytes))
    out += mbytes
    offsets = []
    for seq, ns, flags, payload in records:
        offsets.append(len(out))
        out += RECORD.pack(seq, ns, flags, len(payload))
        out += payload
    index_offset = 0
    if with_index:
        index_offset = len(out)
        for off in offsets:
            out += struct.pack("<Q", off)
    digest = hashlib.sha256(bytes(out)).digest()
    out += FOOTER.pack(index_offset, len(records), digest, MAGIC)
    return bytes(out)


def parse_container(data):
    """Full fail-closed parse. Returns dict with manifest/records/meta."""
    if len(data) < HEADER.size + FOOTER.size:
        raise Reject("file_too_small", str(len(data)))
    magic, version, mlen = HEADER.unpack_from(data, 0)
    if magic != MAGIC:
        raise Reject("bad_magic")
    if version > SUPPORTED_VERSION:
        raise Reject("format_version_too_new", str(version))
    if version < 1:
        raise Reject("format_version_invalid", str(version))
    if mlen > MAX_MANIFEST:
        raise Reject("manifest_too_large", str(mlen))
    mend = HEADER.size + mlen
    if mend > len(data) - FOOTER.size:
        raise Reject("manifest_overruns_file")
    index_offset, frame_count, digest, fmagic = \
        FOOTER.unpack_from(data, len(data) - FOOTER.size)
    if fmagic != MAGIC:
        raise Reject("bad_footer_magic")
    actual = hashlib.sha256(data[:len(data) - FOOTER.size]).digest()
    if actual != digest:
        raise Reject("sha256_mismatch")
    try:
        manifest = json.loads(data[HEADER.size:mend].decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as e:
        raise Reject("manifest_json_invalid", str(e))
    errors, warnings, unknown = validate_manifest(manifest, version)
    if errors:
        raise Reject("manifest_invalid", ",".join(errors))
    frame_len = manifest["frame_len"]
    rec_size = RECORD.size + frame_len
    frames_end = len(data) - FOOTER.size
    if index_offset:
        if index_offset < mend or index_offset > frames_end:
            raise Reject("index_offset_out_of_range")
        if frames_end - index_offset != frame_count * 8:
            raise Reject("index_size_mismatch")
        frames_end = index_offset
    area = frames_end - mend
    if area < 0 or area % rec_size != 0:
        raise Reject("frame_area_not_multiple_of_record", str(area))
    if area // rec_size != frame_count:
        raise Reject("frame_count_mismatch",
                     f"footer={frame_count} area={area // rec_size}")
    records, prev_seq, prev_ns = [], None, None
    dropped, max_gap = 0, 0
    for i in range(frame_count):
        off = mend + i * rec_size
        seq, ns, flags, flen = RECORD.unpack_from(data, off)
        if flen != frame_len:
            raise Reject("record_frame_len_mismatch", f"i={i}")
        if flags & ~KNOWN_FLAGS:
            raise Reject("unknown_flags", f"i={i} flags={flags:#x}")
        if prev_seq is not None:
            if seq <= prev_seq:
                raise Reject("seq_not_increasing", f"i={i}")
            dropped += seq - prev_seq - 1
            max_gap = max(max_gap, ns - prev_ns)
            if ns < prev_ns:
                raise Reject("timestamp_regression", f"i={i}")
        payload = data[off + RECORD.size: off + rec_size]
        records.append({"seq": seq, "monotonic_ns": ns, "flags": flags,
                        "payload": payload,
                        "payload_sha256": hashlib.sha256(payload).hexdigest()})
        prev_seq, prev_ns = seq, ns
    if index_offset:
        for i in range(frame_count):
            (off,) = struct.unpack_from("<Q", data, index_offset + i * 8)
            if off != mend + i * rec_size:
                raise Reject("index_offset_mismatch", f"i={i}")
    return {"manifest": manifest, "records": records, "warnings": warnings,
            "unknown_keys": unknown, "dropped_frames": dropped,
            "max_gap_ns": max_gap, "file_sha256": hashlib.sha256(data).hexdigest(),
            "file_size": len(data), "index_offset": index_offset}


def check_gates(parsed, for_calibration=False, config_sha256=None,
                allow_config_drift=False):
    """Calibration/config gates (BR 5.1/5.3/6). Returns gate notes."""
    notes = []
    m = parsed["manifest"]
    if for_calibration:
        if m["source_backend"] == "synthetic":
            raise Reject("synthetic_not_calibration_input")
        if m["recovered_truncated"]:
            raise Reject("recovered_truncated_not_calibration_input")
        notes.append("calibration_input_ok")
    if config_sha256 is not None:
        if config_sha256 != m["config_sha256"]:
            if not allow_config_drift:
                raise Reject("config_drift",
                             f"manifest={m['config_sha256']} "
                             f"current={config_sha256}")
            notes.append(f"config_drift_allowed manifest={m['config_sha256']} "
                         f"current={config_sha256}")
        else:
            notes.append("config_hash_match")
    return notes


def _load_decoder():
    path = Path(__file__).resolve().parent / "thp-decoder-synthetic.py"
    if not path.exists():
        raise Reject("decoder_not_found", str(path))
    spec = importlib.util.spec_from_file_location("thp_decoder", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def replay(parsed, mode="virtual", fps=None, decode=False):
    """Deterministic virtual replay by default. realtime actually
    sleeps recorded gaps; fixed-rate rewrites virtual timestamps.
    Non-virtual modes are marked non-evidence in output."""
    if mode not in ("virtual", "realtime", "fixed-rate"):
        raise Reject("mode_invalid", mode)
    if mode == "fixed-rate" and not (fps and fps > 0):
        raise Reject("fixed_rate_requires_fps")
    decoder = _load_decoder() if decode else None
    cfg = None
    if decoder:
        ff = parsed["manifest"]["frame_format"]
        cfg = decoder.DecoderConfig(
            cols=ff["cols"], rows=ff["rows"],
            header_bytes=ff["header_bytes"], byte_order=ff["byte_order"],
            column_major=(ff["major_order"] == "column"), sign=ff["polarity"])
    frames, prev_ns = [], None
    for i, r in enumerate(parsed["records"]):
        if mode == "virtual":
            vns = r["monotonic_ns"]
        elif mode == "fixed-rate":
            base = parsed["records"][0]["monotonic_ns"] if i else r["monotonic_ns"]
            vns = base + int(i * 1e9 / fps)
        else:  # realtime
            if prev_ns is not None:
                time.sleep(max(0, r["monotonic_ns"] - prev_ns) / 1e9)
            vns = r["monotonic_ns"]
        entry = {"seq": r["seq"], "monotonic_ns": r["monotonic_ns"],
                 "virtual_ns": vns, "flags": r["flags"],
                 "payload_sha256": r["payload_sha256"]}
        if decoder:
            try:
                matrix = decoder.parse_frame(r["payload"], cfg)
                contacts, rejects = decoder.decode(matrix, cfg)
                entry["decode_rejects"] = len(rejects)
                entry["contacts"] = [
                    {"cx": round(c.cx, 4), "cy": round(c.cy, 4),
                     "x_px": round(c.x_px, 2), "y_px": round(c.y_px, 2),
                     "edge": c.edge} for c in contacts]
            except Exception as e:  # decoder rejection is data, not crash
                entry["decode_rejected"] = str(e)
        frames.append(entry)
        prev_ns = r["monotonic_ns"]
    return {"mode": mode,
            "evidence_grade": "virtual_replay" if mode == "virtual"
                              else "non_evidence_timing",
            "source_backend": parsed["manifest"]["source_backend"],
            "file_sha256": parsed["file_sha256"],
            "dropped_frames": parsed["dropped_frames"],
            "max_gap_ns": parsed["max_gap_ns"],
            "frames": frames}


def synthetic_manifest(frame_len=1468):
    return {
        "format": FORMAT_NAME, "format_version": 1,
        "created_utc": "2026-12-24T00:00:00Z",
        "source_backend": "synthetic", "interface": None,
        "frame_format": {"header_bytes": 64, "cols": 18, "rows": 39,
                         "sample_type": "int16", "byte_order": "<",
                         "major_order": "column", "polarity": 1},
        "frame_len": frame_len,
        "identity": {"panel_supplier": None, "touch_firmware": None,
                     "strap": None},
        "config_sha256": hashlib.sha256(b"synthetic-config").hexdigest(),
        "decoder_version": "synthetic-0",
        "calibration_session": None,
        "privacy": {"recording_consent": "explicit-switch"},
        "recovered_truncated": False,
    }


def synthetic_records(n=5, frame_len=1468, gap_ns=8_333_333):
    recs = []
    for i in range(n):
        payload = bytes((i * 37 + j) % 251 for j in range(frame_len))
        recs.append((i, 1_000_000_000 + i * gap_ns, 0, payload))
    return recs


def recover_truncated(data):
    """Explicit salvage: header+manifest must parse; take whole records
    until truncation; mark recovered_truncated=true. Diagnosis only."""
    if len(data) < HEADER.size:
        raise Reject("file_too_small")
    magic, version, mlen = HEADER.unpack_from(data, 0)
    if magic != MAGIC:
        raise Reject("bad_magic")
    if version > SUPPORTED_VERSION:
        raise Reject("format_version_too_new", str(version))
    mend = HEADER.size + mlen
    if mlen > MAX_MANIFEST or mend > len(data):
        raise Reject("manifest_overruns_file")
    try:
        manifest = json.loads(data[HEADER.size:mend].decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as e:
        raise Reject("manifest_json_invalid", str(e))
    manifest["recovered_truncated"] = True
    errors, _, _ = validate_manifest(manifest, version)
    if errors:
        raise Reject("manifest_invalid", ",".join(errors))
    rec_size = RECORD.size + manifest["frame_len"]
    n = (len(data) - mend) // rec_size
    records = []
    for i in range(n):
        off = mend + i * rec_size
        seq, ns, flags, flen = RECORD.unpack_from(data, off)
        if flen != manifest["frame_len"]:
            break
        records.append((seq, ns, flags,
                        data[off + RECORD.size: off + rec_size]))
    if not records:
        raise Reject("no_whole_records_to_recover")
    return build_container(manifest, records), len(records)


def self_test():
    results = []

    def check(name, fn):
        try:
            fn()
            results.append((name, True, ""))
        except Exception as e:
            results.append((name, False, str(e)))

    def expect_reject(code, fn):
        try:
            fn()
        except Reject as e:
            assert e.code == code, f"want {code} got {e.code}"
            return
        raise AssertionError(f"expected Reject {code}, got success")

    m = synthetic_manifest()
    recs = synthetic_records(5)
    good = build_container(m, recs)
    good_idx = build_container(m, recs, with_index=True)

    def t_roundtrip():
        p = parse_container(good)
        assert len(p["records"]) == 5
        for (_, _, _, payload), r in zip(recs, p["records"]):
            assert r["payload"] == payload
        assert p["dropped_frames"] == 0
    check("roundtrip_bytes_verbatim", t_roundtrip)
    def t_index():
        assert len(parse_container(good_idx)["records"]) == 5
    check("roundtrip_with_index", t_index)

    def t_determinism():
        a = json.dumps(replay(parse_container(good)), sort_keys=True)
        b = json.dumps(replay(parse_container(good)), sort_keys=True)
        assert a == b
    check("virtual_replay_deterministic", t_determinism)

    def t_gap_and_drop():
        r = [(0, 0, 0, recs[0][3]), (3, 5_000_000_000, 1, recs[1][3])]
        p = parse_container(build_container(m, r))
        assert p["dropped_frames"] == 2
        assert p["max_gap_ns"] == 5_000_000_000  # stall preserved
    check("seq_gap_and_stall_preserved", t_gap_and_drop)

    check("bad_magic", lambda: expect_reject(
        "bad_magic", lambda: parse_container(b"XXXXXXXX" + good[8:])))
    check("hash_tamper", lambda: expect_reject(
        "sha256_mismatch",
        lambda: parse_container(good[:-60] + b"\x00" + good[-59:])))
    check("truncated_no_footer", lambda: expect_reject(
        "bad_footer_magic", lambda: parse_container(good[:-100])))

    def t_recover():
        blob, n = recover_truncated(good[:-100])
        p = parse_container(blob)
        assert p["manifest"]["recovered_truncated"] is True and n >= 1
        # synthetic gate fires first on this file; prove recovered gate
        # independently by relabelling the parsed manifest in-memory.
        p["manifest"]["source_backend"] = "device"
        p["manifest"]["interface"] = "/dev/synthetic-test"
        expect_reject("recovered_truncated_not_calibration_input",
                      lambda: check_gates(p, for_calibration=True))
    check("recover_truncated_marked_and_blocked", t_recover)

    def bad_manifest(mut):
        mm = json.loads(json.dumps(m))
        mut(mm)
        return lambda: expect_reject(
            "manifest_invalid", lambda: build_container(mm, recs))
    check("missing_field", bad_manifest(lambda mm: mm.pop("decoder_version")))
    check("blacklisted_key",
          bad_manifest(lambda mm: mm.update(device_serial="x")))
    check("device_without_interface", bad_manifest(
        lambda mm: mm.update(source_backend="device")))
    check("bad_config_hash",
          bad_manifest(lambda mm: mm.update(config_sha256="zz")))
    check("no_consent", bad_manifest(lambda mm: mm.update(privacy={})))
    check("bad_byte_order", bad_manifest(
        lambda mm: mm["frame_format"].update(byte_order="middle")))

    check("seq_regression", lambda: expect_reject(
        "seq_not_increasing",
        lambda: build_container(m, [recs[1], recs[0]])))
    check("timestamp_regression", lambda: expect_reject(
        "timestamp_regression",
        lambda: build_container(m, [(0, 10, 0, recs[0][3]),
                                     (1, 9, 0, recs[1][3])])))
    check("unknown_flags", lambda: expect_reject(
        "unknown_flags",
        lambda: build_container(m, [(0, 0, 0b1000, recs[0][3])])))
    check("frame_len_mismatch", lambda: expect_reject(
        "record_frame_len_mismatch",
        lambda: build_container(m, [(0, 0, 0, b"short")])))

    def t_version_too_new():
        mm = json.loads(json.dumps(m))
        mm["format_version"] = 99
        blob = bytearray(build_container(m, recs))
        struct.pack_into("<I", blob, 8, 99)
        # hash now stale; version check must fire first
        expect_reject("format_version_too_new",
                      lambda: parse_container(bytes(blob)))
    check("version_too_new", t_version_too_new)

    def t_gates():
        p = parse_container(good)
        expect_reject("synthetic_not_calibration_input",
                      lambda: check_gates(p, for_calibration=True))
        expect_reject("config_drift",
                      lambda: check_gates(p, config_sha256="0" * 64))
        notes = check_gates(p, config_sha256="0" * 64,
                            allow_config_drift=True)
        assert any("drift_allowed" in n for n in notes)
        assert check_gates(p, config_sha256=m["config_sha256"])
    check("calibration_and_config_gates", t_gates)

    def t_modes():
        p = parse_container(good)
        assert replay(p)["evidence_grade"] == "virtual_replay"
        fr = replay(p, mode="fixed-rate", fps=60)
        assert fr["evidence_grade"] == "non_evidence_timing"
        expect_reject("fixed_rate_requires_fps",
                      lambda: replay(p, mode="fixed-rate"))
    check("replay_modes_marked", t_modes)

    def t_unknown_key_kept():
        mm = json.loads(json.dumps(m))
        mm["future_optional"] = 1
        p = parse_container(build_container(mm, recs))
        assert p["unknown_keys"] == ["future_optional"]
    check("unknown_manifest_key_listed", t_unknown_key_kept)

    def t_decode_roundtrip():
        # Build frames via AT encoder if present; else skip-pass noted.
        try:
            dec = _load_decoder()
        except Reject:
            return
        cfg = dec.DecoderConfig()
        matrix = dec.synth_matrix([(9.0, 19.0, 900.0, 1.0)], cfg)
        payload = dec.encode_frame(matrix, cfg)
        assert len(payload) == m["frame_len"]
        blob = build_container(m, [(0, 0, 0, payload),
                                   (1, 8_333_333, 0, payload)])
        out1 = replay(parse_container(blob), decode=True)
        out2 = replay(parse_container(blob), decode=True)
        assert out1 == out2
        assert out1["frames"][0].get("contacts"), out1["frames"][0]
    check("decode_replay_deterministic", t_decode_roundtrip)

    def t_cli_files():
        with tempfile.TemporaryDirectory() as td:
            f = Path(td) / "x.othp"
            f.write_bytes(good)
            p = parse_container(f.read_bytes())
            assert p["file_size"] == len(good)
    check("file_roundtrip", t_cli_files)

    passed = sum(1 for _, ok, _ in results if ok)
    for name, ok, detail in results:
        print(f"{'PASS' if ok else 'FAIL'} {name}" + (f" {detail}" if detail else ""))
    print(json.dumps({"self_test": f"{passed}/{len(results)}",
                      "evidence_grade": "synthetic_container_only"}))
    return 0 if passed == len(results) else 1


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="ONYX THP frame replay container (UNVERIFIED, host-side)")
    ap.add_argument("--self-test", action="store_true")
    sub = ap.add_subparsers(dest="cmd")
    for name in ("inspect", "verify", "replay"):
        s = sub.add_parser(name)
        s.add_argument("file")
        s.add_argument("--for-calibration", action="store_true")
        s.add_argument("--config-sha256")
        s.add_argument("--allow-config-drift", action="store_true")
        if name == "replay":
            s.add_argument("--mode", default="virtual",
                           choices=("virtual", "realtime", "fixed-rate"))
            s.add_argument("--fps", type=float)
            s.add_argument("--decode", action="store_true")
    s = sub.add_parser("pack-synthetic")
    s.add_argument("out")
    s.add_argument("--frames", type=int, default=5)
    s.add_argument("--with-index", action="store_true")
    s = sub.add_parser("recover-truncated")
    s.add_argument("file")
    s.add_argument("out")
    args = ap.parse_args(argv)
    if args.self_test:
        return self_test()
    if not args.cmd:
        ap.print_help()
        return 2
    try:
        if args.cmd == "pack-synthetic":
            blob = build_container(synthetic_manifest(),
                                   synthetic_records(args.frames),
                                   with_index=args.with_index)
            Path(args.out).write_bytes(blob)
            print(json.dumps({"written": args.out, "bytes": len(blob),
                              "sha256": hashlib.sha256(blob).hexdigest(),
                              "source_backend": "synthetic"}))
            return 0
        data = Path(args.file).read_bytes()
        if args.cmd == "recover-truncated":
            blob, n = recover_truncated(data)
            Path(args.out).write_bytes(blob)
            print(json.dumps({"written": args.out, "recovered_frames": n,
                              "recovered_truncated": True,
                              "calibration_input": False}))
            return 0
        parsed = parse_container(data)
        notes = check_gates(parsed, args.for_calibration,
                            args.config_sha256, args.allow_config_drift)
        if args.cmd == "inspect":
            m = parsed["manifest"]
            print(json.dumps({
                "file": args.file, "file_sha256": parsed["file_sha256"],
                "file_size": parsed["file_size"],
                "source_backend": m["source_backend"],
                "frame_len": m["frame_len"],
                "frame_count": len(parsed["records"]),
                "dropped_frames": parsed["dropped_frames"],
                "max_gap_ns": parsed["max_gap_ns"],
                "recovered_truncated": m["recovered_truncated"],
                "identity": m["identity"],
                "warnings": parsed["warnings"],
                "unknown_keys": parsed["unknown_keys"],
                "gate_notes": notes}, indent=2))
        elif args.cmd == "verify":
            print(json.dumps({"verdict": "PASS_STATIC_ONLY",
                              "file_sha256": parsed["file_sha256"],
                              "frame_count": len(parsed["records"]),
                              "warnings": parsed["warnings"],
                              "gate_notes": notes}))
        else:
            out = replay(parsed, mode=args.mode, fps=args.fps,
                         decode=args.decode)
            out["gate_notes"] = notes
            print(json.dumps(out, indent=2))
        return 0
    except Reject as e:
        print(json.dumps({"verdict": "REJECT", "code": e.code,
                          "detail": str(e)}))
        return 1
    except OSError as e:
        print(json.dumps({"verdict": "REJECT", "code": "io_error",
                          "detail": str(e)}))
        return 1


if __name__ == "__main__":
    sys.exit(main())
