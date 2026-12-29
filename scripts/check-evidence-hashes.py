#!/usr/bin/env python3
# ONYX-LINUX CI evidence-hash checker (UNVERIFIED, host-side, read-only).
#
# Verifies that SHA256 values cited in EVIDENCE_INDEX.md still match the
# files they claim to describe, and that every entry in artifacts/**/
# SHA256SUMS.txt still matches its file. This catches silent drift when a
# document/artifact is appended to after its hash was registered.
#
# Boundaries: never touches a device, never writes, never networks.
# Files larger than --max-bytes (default 256 MiB, e.g. the 10.7 GB
# firmware package) are reported SKIP-LARGE, never PASS; pass
# --include-large to hash them too, or --strict to fail on any skip.
# Truncated hashes (e.g. git commits "96d84def...") are not SHA256
# citations and are ignored. A cited hash that cannot be bound to a
# file is a FAIL, not a silent pass.
# Passing proves only that cited hashes match current file bytes --
# not build, boot, KMI, recovery, or on-device validity.
import argparse
import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HASH_RE = re.compile(r"^[0-9a-f]{64}$")
BACKTICK_RE = re.compile(r"`([^`]+)`")
PATH_RE = re.compile(r"^[\w.+~/@-]+$")
DEFAULT_MAX_BYTES = 256 * 1024 * 1024

RESULTS = []  # (status, name, detail); status in PASS/FAIL/SKIP
QUIET = False  # suppress per-check printing inside synthetic self-test
_hash_cache = {}


def record(status, name, detail=""):
    RESULTS.append((status, name, detail))
    if not QUIET:
        print(f"[{status}] {name}" + (f" -- {detail}" if detail else ""))


def sha256_of(path):
    key = str(path)
    if key not in _hash_cache:
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                h.update(chunk)
        _hash_cache[key] = h.hexdigest()
    return _hash_cache[key]


def is_path_token(tok):
    if HASH_RE.match(tok) or not PATH_RE.match(tok):
        return False
    if "*" in tok or tok.startswith("~"):
        return False
    return "/" in tok or "." in tok.rsplit("/", 1)[-1]


def resolve(tok, root, row_dirs, row_files):
    """Resolve a cited path token to a filesystem path, or None."""
    p = root / tok
    if p.exists():
        return p
    if "/" not in tok:  # bare filename: try row directories / siblings
        for d in row_dirs:
            q = root / d / tok
            if q.exists():
                return q
        for f in row_files:
            q = (root / f).parent / tok
            if q.exists():
                return q
    return None


def bind_row(line, root):
    """Return [(cited_hash, bound_path_or_None, how)] for one index line."""
    cells = line.split("|")
    # Path tokens anywhere in the row, for bare-filename resolution.
    row_dirs, row_files = [], []
    for tok in BACKTICK_RE.findall(line):
        tok = tok.strip()
        if is_path_token(tok):
            (row_dirs if tok.endswith("/") else row_files).append(tok)
    bindings = []
    for cell in cells:
        toks = [(m.group(1).strip(), m.start(), m.end())
                for m in BACKTICK_RE.finditer(cell)]
        for i, (tok, start, _end) in enumerate(toks):
            if not HASH_RE.match(tok):
                continue
            before = cell[:start]
            prev_paths = [t for t, _, _ in toks[:i] if is_path_token(t)]
            bound, how = None, "unresolved"
            # Rule 1: "FD SHA256 `h`" / "img `h`" label + row directory.
            label = re.search(r"\b(FD|img)\b[^`]*$", before)
            if label and row_dirs:
                ext = ".fd" if label.group(1) == "FD" else ".img"
                cands = sorted(p for p in (root / row_dirs[0]).glob("*")
                               if p.is_file() and p.suffix == ext)
                if len(cands) == 1:
                    bound, how = cands[0], f"label-{label.group(1)}"
                elif cands:  # several: bind only if one actually matches
                    for c in cands:
                        if sha256_of(c) == tok:
                            bound, how = c, f"label-{label.group(1)}-match"
                            break
                    if bound is None:
                        how = f"label-{label.group(1)}-no-match-in-{row_dirs[0]}"
            # Rule 2: nearest preceding path token, SHA256 mentioned
            # between it and the hash (parenthetical or inline form).
            if bound is None and prev_paths:
                prev = prev_paths[-1]
                prev_end = max(e for t, _, e in toks[:i] if t == prev)
                between = cell[prev_end:start]
                if "SHA256" in between or between.strip() in ("（", "(", ""):
                    bound = resolve(prev, root, row_dirs, row_files)
                    how = f"preceding-path:{prev}" if bound else \
                        f"preceding-path-missing:{prev}"
            # Rule 3: search row directory files for the cited hash.
            if bound is None and row_dirs:
                for d in row_dirs:
                    for c in sorted((root / d).glob("*")):
                        if c.is_file() and c.stat().st_size <= DEFAULT_MAX_BYTES \
                                and sha256_of(c) == tok:
                            bound, how = c, f"dir-search:{d}"
                            break
                    if bound:
                        break
            bindings.append((tok, bound, how))
    return bindings


def verify(cited, path, how, name, max_bytes, include_large):
    if path is None:
        record("FAIL", name, f"cited {cited[:12]}... unbound ({how})")
        return
    if not path.is_file():
        record("FAIL", name, f"bound path not a file: {path} ({how})")
        return
    size = path.stat().st_size
    if size > max_bytes and not include_large:
        record("SKIP", name,
               f"SKIP-LARGE {size} B > {max_bytes} B: {path} ({how}); "
               "use --include-large to verify")
        return
    actual = sha256_of(path)
    if actual == cited:
        record("PASS", name, f"{path} ({how})")
    else:
        record("FAIL", name,
               f"{path} cited {cited[:12]}... actual {actual[:12]}... "
               f"({how}) -- file drifted since registration or citation wrong")


def check_index(root, max_bytes, include_large):
    index = root / "EVIDENCE_INDEX.md"
    seen = set()
    for lineno, line in enumerate(index.read_text(errors="ignore").splitlines(), 1):
        if not re.search(r"[0-9a-f]{64}", line):
            continue
        for cited, bound, how in bind_row(line, root):
            key = (cited, str(bound))
            if key in seen:
                continue
            seen.add(key)
            verify(cited, bound, how,
                   f"index:L{lineno}:{cited[:12]}", max_bytes, include_large)


def check_sums_files(root, max_bytes, include_large):
    for sums in sorted((root / "artifacts").rglob("SHA256SUMS.txt")):
        for line in sums.read_text(errors="ignore").splitlines():
            m = re.match(r"^([0-9a-f]{64})[ *]+(.+)$", line.strip())
            if not m:
                if line.strip():
                    record("FAIL", f"sums:{sums.relative_to(root)}",
                           f"unparseable line: {line[:80]}")
                continue
            cited, rel = m.group(1), m.group(2).strip()
            verify(cited, sums.parent / rel, "sha256sums-entry",
                   f"sums:{sums.parent.name}:{rel}", max_bytes, include_large)


# ---------------------------------------------------------- self-test
def self_test():
    """Synthetic cases in a temp tree; proves the checker can fail."""
    global RESULTS, QUIET
    saved, RESULTS = RESULTS, []
    saved_quiet, QUIET = QUIET, True
    ok = True
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        (root / "artifacts/demo-UNVERIFIED").mkdir(parents=True)
        (root / "docs").mkdir()
        doc = root / "docs/NOTE.md"
        doc.write_text("hello\n")
        fd = root / "artifacts/demo-UNVERIFIED/x.fd"
        fd.write_bytes(b"FD-BYTES")
        img = root / "artifacts/demo-UNVERIFIED/x.img"
        img.write_bytes(b"IMG-BYTES")
        h_doc, h_fd, h_img = sha256_of(doc), sha256_of(fd), sha256_of(img)
        (root / "EVIDENCE_INDEX.md").write_text(
            f"| note | `docs/NOTE.md`（SHA256 `{h_doc}`） | x |\n"
            f"| fd/img | `artifacts/demo-UNVERIFIED/` | FD SHA256 `{h_fd}`，img `{h_img}` |\n"
            f"| ghost | `docs/MISSING.md`（SHA256 `{'0' * 64}`） | x |\n"
            f"| unbound | no path here | SHA256 `{'1' * 64}` |\n")
        (root / "artifacts/demo-UNVERIFIED/SHA256SUMS.txt").write_text(
            f"{h_fd}  x.fd\n{'2' * 64}  x.img\n")
        check_index(root, DEFAULT_MAX_BYTES, False)
        check_sums_files(root, DEFAULT_MAX_BYTES, False)
        got = {(s, n.split(":")[0]) for s, n, _ in RESULTS}
        expect_pass = sum(1 for s, _, _ in RESULTS if s == "PASS")
        expect_fail = sum(1 for s, _, _ in RESULTS if s == "FAIL")
        # PASS: note, FD, img, sums x.fd = 4. FAIL: ghost, unbound,
        # sums x.img (wrong hash) = 3.
        ok = (expect_pass, expect_fail) == (4, 3)
        for s, n, d in RESULTS:
            print(f"  self-test [{s}] {n} -- {d}")
        # Large-file skip: threshold below doc size.
        RESULTS = []
        verify(h_doc, doc, "synthetic", "synthetic:large-skip", 1, False)
        ok = ok and RESULTS[0][0] == "SKIP"
        print(f"  self-test [{RESULTS[0][0]}] synthetic:large-skip")
    RESULTS, QUIET = saved, saved_quiet
    record("PASS" if ok else "FAIL", "synthetic:self-test",
           "4 PASS / 3 FAIL expected on synthetic tree + large-skip")
    return ok


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--max-bytes", type=int, default=DEFAULT_MAX_BYTES)
    ap.add_argument("--include-large", action="store_true",
                    help="hash files over --max-bytes too (slow: firmware pkg)")
    ap.add_argument("--strict", action="store_true",
                    help="treat SKIP-LARGE as failure")
    ap.add_argument("--self-test", action="store_true",
                    help="run synthetic self-test only")
    args = ap.parse_args()

    if args.self_test:
        ok = self_test()
    else:
        root = Path(args.root)
        check_index(root, args.max_bytes, args.include_large)
        check_sums_files(root, args.max_bytes, args.include_large)
        self_test()
        ok = not any(s == "FAIL" for s, _, _ in RESULTS)
        if args.strict and any(s == "SKIP" for s, _, _ in RESULTS):
            ok = False
    counts = {s: sum(1 for x, _, _ in RESULTS if x == s)
              for s in ("PASS", "FAIL", "SKIP")}
    print(json.dumps({"evidence_hash_check": "PASS" if ok else "FAIL",
                      **counts, "total": len(RESULTS)}))
    print("NOTE: hash-match PASS only; not build/boot/KMI/recovery "
          "or on-device verification. SKIP-LARGE is not a pass.")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
