#!/usr/bin/env python3
# ONYX-LINUX authorized-keys L1 source validator (UNVERIFIED, host-side).
#
# Implements layer L1 of docs/nixos/KEY_INJECTION_2026-12-24.md
# section 4: validate the single source of truth
# (proposed nixos/hosts/onyx-minimal/authorized-keys.txt) before any
# assembly, closing the "prefix checked, key body never parsed" gap
# in the existing L2 flake assertion and L4 stage1 runtime gate.
#
# Pure standard library by design (BD section 4): no ssh-keygen
# dependency, because its availability in the build environment is
# unverified. Validation is structural: strict canonical base64,
# OpenSSH wire-format parsing (first string must equal the line
# type), per-type field lengths, ECDSA point-on-curve, duplicate
# detection. Fingerprints are computed here in ssh-keygen -lf
# format (SHA256:<base64-no-padding> over the decoded blob) for
# the build manifest (BD section 5).
#
# Fail-closed: empty/comment-only source, options prefixes,
# ssh-rsa, certificate types, placeholder keys, malformed blobs
# and duplicates are all REJECTED with line numbers. A PASS proves
# only that the source is structurally well-formed; it does not
# prove the private key exists, that dropbear reads the derived
# file, or that login works. Real key injection is a user action;
# until then every image stays unloginable by design.
import argparse
import base64
import binascii
import hashlib
import json
import struct
import sys
from pathlib import Path

SCHEMA = "onyx-authorized-keys-l1/1"
MAX_FILE_BYTES = 64 * 1024
MAX_KEYS = 16
MAX_COMMENT_CHARS = 128

ALLOWED_TYPES = (
    "ssh-ed25519",
    "sk-ssh-ed25519@openssh.com",
    "ecdsa-sha2-nistp256",
    "ecdsa-sha2-nistp384",
    "ecdsa-sha2-nistp521",
    "sk-ecdsa-sha2-nistp256@openssh.com",
)
# NIST prime curves: name -> (bits, p, b, point_len). a = p - 3 for all.
CURVES = {
    "nistp256": (256,
                 (1 << 256) - (1 << 224) + (1 << 192) + (1 << 96) - 1,
                 0x5ac635d8aa3a93e7b3ebbd55769886bc651d06b0cc53b0f63bce3c3e27d2604b,
                 65),
    "nistp384": (384,
                 (1 << 384) - (1 << 128) - (1 << 96) + (1 << 32) - 1,
                 0xb3312fa7e23ee7e4988e056be3f82d19181d9c6efe8141120314088f5013875ac656398d8a2ed19d2a85c8edd3ec2aef,
                 97),
    "nistp521": (521,
                 (1 << 521) - 1,
                 0x0051953eb9618e1c9a1f929a21a0b68540eea2da725b99b315f3b8b489918ef109e156193951ec7e937b1652c0bd3bb1bf073573df883d2c34f1ef451fd46b503f00,
                 133),
}
PLACEHOLDER_MARKERS = ("...", "placeholder", "example", "replace-me",
                       "replace_me", "your-key", "your_key", "changeme",
                       "todo", "xxxx")
OPTION_WORDS = ("restrict", "no-pty", "no-port-forwarding",
                "no-agent-forwarding", "no-x11-forwarding",
                "no-touch-required", "verify-required", "cert-authority",
                "principals", "tunnel", "expiry-time")


def fingerprint(blob):
    digest = hashlib.sha256(blob).digest()
    return "SHA256:" + base64.b64encode(digest).decode("ascii").rstrip("=")


class WireError(Exception):
    pass


def read_string(buf, off):
    if off + 4 > len(buf):
        raise WireError("truncated string length")
    (n,) = struct.unpack(">I", buf[off:off + 4])
    off += 4
    if n > len(buf) - off:
        raise WireError("truncated string body")
    return buf[off:off + n], off + n


def check_ecdsa_point(curve, q):
    bits, p, b, point_len = CURVES[curve]
    if len(q) != point_len:
        raise WireError(f"EC point length {len(q)} != {point_len} for {curve}")
    if q[0] != 0x04:
        raise WireError("EC point is not uncompressed (0x04); "
                        "compressed/hybrid forms rejected")
    coord = (point_len - 1) // 2
    x = int.from_bytes(q[1:1 + coord], "big")
    y = int.from_bytes(q[1 + coord:], "big")
    if x >= p or y >= p:
        raise WireError("EC coordinate out of field range")
    if (y * y - (x * x * x - 3 * x + b)) % p != 0:
        raise WireError("EC point is not on the curve")
    return bits


def parse_blob(key_type, blob):
    """Return (bits, warnings) or raise WireError."""
    warnings = []
    inner, off = read_string(blob, 0)
    if inner != key_type.encode("ascii"):
        raise WireError(
            f"wire type {inner!r} != line type {key_type!r}")
    if key_type in ("ssh-ed25519", "sk-ssh-ed25519@openssh.com"):
        pub, off = read_string(blob, off)
        if len(pub) != 32:
            raise WireError(f"ed25519 public key length {len(pub)} != 32")
        if len(set(pub)) == 1:
            raise WireError("ed25519 public key is a repeated-byte "
                            "placeholder pattern")
        bits = 256
    else:
        curve = key_type.rsplit("-", 1)[-1].split("@")[0]
        if key_type.startswith("sk-"):
            curve = "nistp256"
        name, off = read_string(blob, off)
        if name != curve.encode("ascii"):
            raise WireError(f"wire curve {name!r} != {curve!r}")
        q, off = read_string(blob, off)
        bits = check_ecdsa_point(curve, q)
    if key_type.startswith("sk-"):
        app, off = read_string(blob, off)
        if not app or any(c < 0x20 or c > 0x7E for c in app):
            raise WireError("sk application string empty/non-printable")
        if app != b"ssh:":
            warnings.append(f"sk application {app!r} != b'ssh:' "
                            "(custom application; dropbear support unverified)")
    if off != len(blob):
        raise WireError(f"{len(blob) - off} trailing byte(s) after key fields")
    return bits, warnings


def validate_bytes(data, source="<bytes>"):
    errors, warnings, keys = [], [], []

    def err(line, code, message):
        errors.append({"line": line, "code": code, "message": message})

    result = {"schema": SCHEMA, "source": source,
              "source_sha256": hashlib.sha256(data).hexdigest(),
              "status": "FAIL", "key_count": 0, "keys": keys,
              "errors": errors, "warnings": warnings,
              "evidence_grade": "structural L1 validation only; does not "
                                "prove private-key possession, dropbear "
                                "read path, or login success"}
    if len(data) > MAX_FILE_BYTES:
        err(0, "file_too_large", f"{len(data)} B > {MAX_FILE_BYTES} B cap")
        return result
    if data.startswith(b"\xef\xbb\xbf"):
        err(0, "bom", "UTF-8 BOM present; source must be plain ASCII/UTF-8")
        return result
    if b"\x00" in data:
        err(0, "nul_byte", "NUL byte in source")
        return result
    if b"\r" in data:
        err(0, "crlf", "CR/CRLF line endings rejected (byte-equal "
                       "derivation discipline); use LF")
        return result
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as e:
        err(0, "not_utf8", f"source is not valid UTF-8: {e}")
        return result
    if text and not text.endswith("\n"):
        warnings.append("no trailing newline at end of source")

    seen = {}
    for lineno, raw in enumerate(text.split("\n"), 1):
        if raw == "" or raw.startswith("#"):
            continue
        if "PRIVATE KEY" in raw:
            err(lineno, "private_key_material",
                "private key material must never enter the source/repo")
            continue
        if raw != raw.strip():
            err(lineno, "leading_or_trailing_whitespace",
                "key line must start exactly with the key type, "
                "no leading/trailing whitespace")
            continue
        if "\t" in raw or "  " in raw:
            err(lineno, "noncanonical_spacing",
                "fields must be separated by single spaces")
            continue
        parts = raw.split(" ", 2)
        key_type = parts[0]
        if key_type not in ALLOWED_TYPES:
            low = key_type.lower()
            if "=" in key_type or low in OPTION_WORDS or \
                    low.startswith(("no-", "command", "from",
                                    "environment", "permit", "expiry")):
                err(lineno, "options_prefix",
                    f"options prefix {key_type!r} forbidden: source "
                    "expresses who may log in, never what runs")
            elif "cert" in low:
                err(lineno, "cert_type_rejected",
                    f"certificate type {key_type!r} rejected "
                    "(CA trust model not designed, BD section 2)")
            elif "rsa" in low:
                err(lineno, "rsa_rejected",
                    f"{key_type!r} rejected by default (BD section 2)")
            else:
                err(lineno, "unknown_type",
                    f"key type {key_type!r} not in whitelist "
                    f"{list(ALLOWED_TYPES)}")
            continue
        if len(parts) < 2:
            err(lineno, "missing_blob", "key line has no base64 blob")
            continue
        b64 = parts[1]
        comment = parts[2] if len(parts) == 3 else ""
        if len(comment) > MAX_COMMENT_CHARS or \
                any(ord(c) < 0x20 or ord(c) > 0x7E for c in comment):
            err(lineno, "bad_comment",
                "comment must be printable ASCII, "
                f"<= {MAX_COMMENT_CHARS} chars")
            continue
        lowered = (b64 + " " + comment).lower()
        if any(m in lowered for m in PLACEHOLDER_MARKERS):
            err(lineno, "placeholder",
                "placeholder/example key material rejected; "
                "inject a real public key")
            continue
        try:
            blob = base64.b64decode(b64, validate=True)
        except (binascii.Error, ValueError) as e:
            # Missing padding is a canonicality defect, not garbage:
            # if re-padding decodes, say so precisely.
            try:
                base64.b64decode(b64 + "=" * (-len(b64) % 4),
                                 validate=True)
            except (binascii.Error, ValueError):
                err(lineno, "bad_base64", f"base64 does not decode: {e}")
            else:
                err(lineno, "noncanonical_base64",
                    "base64 padding missing/stripped; copy the .pub "
                    "line verbatim")
            continue
        if base64.b64encode(blob).decode("ascii") != b64:
            err(lineno, "noncanonical_base64",
                "base64 is not canonical (padding/encoding); "
                "re-encode from the .pub file verbatim")
            continue
        try:
            bits, blob_warnings = parse_blob(key_type, blob)
        except WireError as e:
            err(lineno, "bad_wire_format", str(e))
            continue
        for w in blob_warnings:
            warnings.append(f"line {lineno}: {w}")
        fp = fingerprint(blob)
        if fp in seen:
            err(lineno, "duplicate_key",
                f"same key as line {seen[fp]} (fingerprint {fp})")
            continue
        seen[fp] = lineno
        if not comment:
            warnings.append(f"line {lineno}: no comment "
                            "(user@host recommended for manifest)")
        keys.append({"line": lineno, "type": key_type, "bits": bits,
                     "comment": comment, "fingerprint": fp})

    result["key_count"] = len(keys)
    if not keys and not errors:
        err(0, "empty_source",
            "no public keys: empty source is fail-closed by design; "
            "inject a real key before assembly")
    if len(keys) > MAX_KEYS:
        err(0, "too_many_keys", f"{len(keys)} keys > {MAX_KEYS} cap")
    if len(keys) == 1:
        warnings.append("single key: BD section 2 recommends 2 "
                        "(daily + offline backup); loss = rebuild")
    if not errors:
        result["status"] = "PASS"
    return result


def validate_path(path):
    p = Path(path)
    if p.is_symlink():
        r = validate_bytes(b"", str(p))
        r["errors"] = [{"line": 0, "code": "symlink_refused",
                        "message": "source must be a regular file, "
                                   "not a symlink"}]
        r["source_sha256"] = None
        return r
    if not p.is_file():
        r = validate_bytes(b"", str(p))
        r["errors"] = [{"line": 0, "code": "missing_source",
                        "message": "source file does not exist; "
                                   "fail-closed (no key, no image)"}]
        r["source_sha256"] = None
        return r
    return validate_bytes(p.read_bytes(), str(p))


# ---------------------------------------------------------------- self-test
def _s(b):
    return struct.pack(">I", len(b)) + b


def _line(key_type, blob, comment="user@host"):
    return (f"{key_type} {base64.b64encode(blob).decode('ascii')}"
            + (f" {comment}" if comment else "") + "\n").encode("ascii")


def _ed_blob(seed=1, key_type=b"ssh-ed25519", pub=None, app=None):
    blob = _s(key_type) + _s(pub if pub is not None
                             else bytes((seed + i) % 251 + 1
                                        for i in range(32)))
    if app is not None:
        blob += _s(app)
    return blob


# Generator points (public standard constants) as known-on-curve keys.
_GENERATORS = {
    "nistp256": (0x6b17d1f2e12c4247f8bce6e563a440f277037d812deb33a0f4a13945d898c296,
                 0x4fe342e2fe1a7f9b8ee7eb4a7c0f9e162bce33576b315ececbb6406837bf51f5),
    "nistp384": (0xaa87ca22be8b05378eb1c71ef320ad746e1d3b628ba79b9859f741e082542a385502f25dbf55296c3a545e3872760ab7,
                 0x3617de4a96262c6f5d9e98bf9292dc29f8f41dbd289a147ce9da3113b5f0b8c00a60b1ce1d7e819d7a431d7c90ea0e5f),
    "nistp521": (0x00c6858e06b70404e9cd9e3ecb662395b4429c648139053fb521f828af606b4d3dbaa14b5e77efe75928fe1dc127a2ffa8de3348b3c1856a429bf97e7e31c2e5bd66,
                 0x011839296a789a3bc0045c8a5fb42c7d1bd998f54449579b446817afbd17273e662c97ee72995ef42640c550b9013fad0761353c7086a272c24088be94769fd16650),
}


def _ec_blob(curve="nistp256", key_type=None, app=None, flip_y=False,
             prefix=0x04, wire_curve=None):
    bits, _p, _b, point_len = CURVES[curve]
    coord = (point_len - 1) // 2
    gx, gy = _GENERATORS[curve]
    if flip_y:
        gy ^= 1
    q = bytes([prefix]) + gx.to_bytes(coord, "big") + gy.to_bytes(coord, "big")
    kt = key_type or f"ecdsa-sha2-{curve}"
    blob = _s(kt.encode()) + _s((wire_curve or curve).encode()) + _s(q)
    if app is not None:
        blob += _s(app)
    return blob


def self_test():
    ed = _line("ssh-ed25519", _ed_blob(1))
    ed2 = _line("ssh-ed25519", _ed_blob(7), "backup@offline")
    ec256 = _line("ecdsa-sha2-nistp256", _ec_blob("nistp256"))
    cases = []

    def case(name, data, want_status, want_code=None):
        cases.append((name, data, want_status, want_code))

    # Positives
    case("single-ed25519", ed, "PASS")
    case("two-keys-dual", ed + ed2, "PASS")
    case("comments-and-blanks", b"# daily key\n\n" + ed + b"# end\n", "PASS")
    case("ecdsa256", ec256, "PASS")
    case("ecdsa384", _line("ecdsa-sha2-nistp384", _ec_blob("nistp384")), "PASS")
    case("ecdsa521", _line("ecdsa-sha2-nistp521", _ec_blob("nistp521")), "PASS")
    case("sk-ed25519", _line("sk-ssh-ed25519@openssh.com",
                             _ed_blob(3, b"sk-ssh-ed25519@openssh.com",
                                      app=b"ssh:")), "PASS")
    case("sk-ecdsa", _line("sk-ecdsa-sha2-nistp256@openssh.com",
                           _ec_blob("nistp256",
                                    "sk-ecdsa-sha2-nistp256@openssh.com",
                                    app=b"ssh:")), "PASS")
    case("mixed-ed-plus-ec", ed + ec256, "PASS")
    # Negatives: emptiness / placeholder / private material
    case("empty", b"", "FAIL", "empty_source")
    case("only-comments", b"# nothing here\n\n", "FAIL", "empty_source")
    case("placeholder-aaaa", b"ssh-ed25519 AAAA... user@host\n",
         "FAIL", "placeholder")
    case("placeholder-comment",
         _line("ssh-ed25519", _ed_blob(1), "placeholder"), "FAIL", "placeholder")
    case("private-key", b"-----BEGIN OPENSSH PRIVATE KEY-----\n",
         "FAIL", "private_key_material")
    # Negatives: type policy
    case("options-command", b'command="id" ' + ed, "FAIL", "options_prefix")
    case("options-from", b'from="10.0.0.0/8" ' + ed, "FAIL", "options_prefix")
    case("options-no-pty", b"no-pty " + ed, "FAIL", "options_prefix")
    case("rsa", _line("ssh-rsa", _s(b"ssh-rsa") + _s(b"\x01\x00\x01")
                      + _s(b"\x00" + bytes(range(1, 65)))),
         "FAIL", "rsa_rejected")
    case("cert", _line("ssh-ed25519-cert-v01@openssh.com", _ed_blob(1)),
         "FAIL", "cert_type_rejected")
    case("unknown-type", _line("ssh-dss", _s(b"ssh-dss")), "FAIL", "unknown_type")
    # Negatives: encoding / wire structure
    case("bad-base64-chars", b"ssh-ed25519 AAAA!!!! user@host\n",
         "FAIL", "bad_base64")
    # ecdsa256 blob is 104 B -> base64 carries one '=' pad to strip;
    # (ed25519 blob is 51 B, divisible by 3, no padding exists)
    good_b64 = base64.b64encode(_ec_blob("nistp256")).decode()
    assert good_b64.endswith("=")
    case("noncanonical-base64",
         f"ecdsa-sha2-nistp256 {good_b64.rstrip('=')} user@host\n".encode(),
         "FAIL", "noncanonical_base64")
    _alpha = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
    _mut = good_b64[:-2] + _alpha[_alpha.index(good_b64[-2]) + 1] + "="
    case("noncanonical-pad-bits",
         f"ecdsa-sha2-nistp256 {_mut} user@host\n".encode(),
         "FAIL", "noncanonical_base64")
    case("wire-type-mismatch",
         _line("ssh-ed25519", _ed_blob(1, b"ecdsa-sha2-nistp256")),
         "FAIL", "bad_wire_format")
    case("truncated-blob", _line("ssh-ed25519", _ed_blob(1)[:20]),
         "FAIL", "bad_wire_format")
    case("trailing-data", _line("ssh-ed25519", _ed_blob(1) + b"\x00"),
         "FAIL", "bad_wire_format")
    case("ed-wrong-length",
         _line("ssh-ed25519", _ed_blob(1, pub=bytes(range(1, 32)))),
         "FAIL", "bad_wire_format")
    case("ed-all-zero",
         _line("ssh-ed25519", _ed_blob(1, pub=bytes(32))),
         "FAIL", "bad_wire_format")
    case("ec-wrong-curve-name",
         _line("ecdsa-sha2-nistp256",
               _ec_blob("nistp256", wire_curve="nistp384")),
         "FAIL", "bad_wire_format")
    case("ec-point-off-curve",
         _line("ecdsa-sha2-nistp256", _ec_blob("nistp256", flip_y=True)),
         "FAIL", "bad_wire_format")
    case("ec-compressed-point",
         _line("ecdsa-sha2-nistp256", _ec_blob("nistp256", prefix=0x02)),
         "FAIL", "bad_wire_format")
    case("duplicate-key", ed + _line("ssh-ed25519", _ed_blob(1), "other@host"),
         "FAIL", "duplicate_key")
    # Negatives: file/line hygiene
    case("crlf", ed.replace(b"\n", b"\r\n"), "FAIL", "crlf")
    case("bom", b"\xef\xbb\xbf" + ed, "FAIL", "bom")
    case("leading-space", b" " + ed, "FAIL", "leading_or_trailing_whitespace")
    case("tab-separator", ed.replace(b" ", b"\t", 1),
         "FAIL", "noncanonical_spacing")
    case("double-space", ed.replace(b" ", b"  ", 1),
         "FAIL", "noncanonical_spacing")
    case("missing-blob", b"ssh-ed25519\n", "FAIL", "missing_blob")
    case("nonascii-comment",
         _line("ssh-ed25519", _ed_blob(1), "user@host")[:-1]
         + "é\n".encode("utf-8"), "FAIL", "bad_comment")
    case("too-many-keys",
         b"".join(_line("ssh-ed25519", _ed_blob(i + 1), f"u{i}@h")
                  for i in range(MAX_KEYS + 1)),
         "FAIL", "too_many_keys")

    results = []
    for name, data, want_status, want_code in cases:
        r = validate_bytes(data, f"<synthetic:{name}>")
        codes = [e["code"] for e in r["errors"]]
        ok = r["status"] == want_status and \
            (want_code is None or want_code in codes)
        results.append({"case": name, "pass": ok,
                        "status": r["status"], "codes": codes})
    # Fingerprint cross-check against the ssh-keygen definition,
    # recomputed independently here from the raw blob.
    blob = _ed_blob(1)
    expect = "SHA256:" + base64.b64encode(
        hashlib.sha256(blob).digest()).decode().rstrip("=")
    r = validate_bytes(ed)
    results.append({"case": "fingerprint-format",
                    "pass": r["keys"][0]["fingerprint"] == expect
                    and "=" not in expect.split(":", 1)[1],
                    "status": r["status"], "codes": []})
    results.append({"case": "source-hash-present",
                    "pass": r["source_sha256"]
                    == hashlib.sha256(ed).hexdigest(),
                    "status": r["status"], "codes": []})
    results.append({"case": "single-key-warning",
                    "pass": any("single key" in w for w in r["warnings"]),
                    "status": r["status"], "codes": []})

    passed = sum(1 for x in results if x["pass"])
    print(json.dumps({"self_test": "PASS" if passed == len(results) else "FAIL",
                      "passed": passed, "total": len(results),
                      "results": results,
                      "evidence_grade": "synthetic structural tests only; "
                                        "not login/device evidence"},
                     indent=2, ensure_ascii=False))
    return 0 if passed == len(results) else 1


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="ONYX authorized-keys L1 source validator (BD section 4)")
    ap.add_argument("path", nargs="?",
                    help="authorized-keys.txt source to validate")
    ap.add_argument("--self-test", action="store_true",
                    help="run synthetic positive/negative cases")
    ap.add_argument("--text", action="store_true",
                    help="human-readable output instead of JSON")
    args = ap.parse_args(argv)
    if args.self_test:
        return self_test()
    if not args.path:
        ap.error("path required (or --self-test)")
    r = validate_path(args.path)
    if args.text:
        print(f"{r['status']} {r['source']} keys={r['key_count']} "
              f"sha256={r['source_sha256']}")
        for k in r["keys"]:
            print(f"  line {k['line']}: {k['type']} {k['bits']} "
                  f"{k['fingerprint']} {k['comment']}")
        for e in r["errors"]:
            print(f"  ERROR line {e['line']} [{e['code']}] {e['message']}")
        for w in r["warnings"]:
            print(f"  WARN {w}")
    else:
        print(json.dumps(r, indent=2, ensure_ascii=False))
    return 0 if r["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
