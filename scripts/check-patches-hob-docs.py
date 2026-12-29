#!/usr/bin/env python3
# ONYX-LINUX CI enhancement (UNVERIFIED, host-side, non-destructive):
# patch-format validation, SEC<->DXE HOB consistency, enhanced doc-link
# checks. Never touches a device, firmware/, or the network. Passing is
# text/static evidence only -- not build, boot, KMI or recovery proof.
# Synthetic negative cases prove the checkers can actually fail.
import json
import os
import re
import sys
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXCLUDE_DIRS = {"backups", "research", "firmware", "__pycache__"}
RESULTS = []


def record(ok, name, detail=""):
    RESULTS.append((bool(ok), name, detail))
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" -- {detail}" if detail else ""))


# ------------------------------------------------------------ patches
HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")
FILE_HDR = re.compile(r"^(diff --git |--- |\+\+\+ |rename from |rename to |new file mode|deleted file mode)")


def validate_patch_text(text):
    """Return list of format errors in one patch file's text."""
    errs = []
    lines = text.splitlines()
    if not any(l.startswith("Subject:") for l in lines[:3]):
        errs.append("missing Subject: in first 3 lines")
    if not any(l.startswith(("diff --git ", "--- ")) for l in lines):
        errs.append("no diff --git / --- file header")
    draft = "DRAFT" in text[:600] and "DO NOT APPLY" in text[:600]
    i = 0
    hunks = 0
    while i < len(lines):
        m = HUNK.match(lines[i])
        if lines[i].startswith("@@") and not m:
            # Anchor-draft patches (0004/0005) intentionally use
            # "@@ <anchor description> @@" and must self-mark DRAFT /
            # DO NOT APPLY; anything else is a format error.
            if not (draft and lines[i].rstrip().endswith("@@")):
                errs.append(f"line {i+1}: malformed hunk header")
            i += 1
            continue
        if not m:
            i += 1
            continue
        hunks += 1
        want_old = int(m.group(2)) if m.group(2) is not None else 1
        want_new = int(m.group(4)) if m.group(4) is not None else 1
        got_old = got_new = 0
        i += 1
        while i < len(lines):
            l = lines[i]
            if l.startswith("\\"):  # "\ No newline at end of file"
                i += 1
                continue
            if got_old >= want_old and got_new >= want_new:
                break
            if l.startswith("+") and not l.startswith("+++"):
                got_new += 1
            elif l.startswith("-") and not l.startswith("---"):
                got_old += 1
            elif l.startswith(" ") or l == "":
                got_old += 1
                got_new += 1
            else:
                break
            i += 1
        if (got_old, got_new) != (want_old, want_new):
            errs.append(f"hunk {hunks}: header -{want_old}/+{want_new} "
                        f"but body -{got_old}/+{got_new}")
    return errs


def check_patches():
    patches = sorted((ROOT / "patches").glob("*.patch"))
    nums = []
    for p in patches:
        m = re.match(r"(\d{4})-", p.name)
        nums.append(int(m.group(1)) if m else -1)
    record(nums == list(range(1, len(patches) + 1)), "patches:numbering-contiguous",
           f"numbers={nums}")
    readme = (ROOT / "patches/README.md").read_text(errors="ignore") + \
        (ROOT / "patches/SEC_ARG0_PATCH_NOTES.md").read_text(errors="ignore")
    for p in patches:
        errs = validate_patch_text(p.read_text(errors="ignore"))
        record(not errs, f"patches:format:{p.name}",
               "; ".join(errs) if errs else "Subject/file-headers/hunk-counts ok")
        record(p.name in readme, f"patches:readme-or-notes-lists:{p.name}")


# ---------------------------------------------------------------- HOB
def parse_header(path):
    t = path.read_text(errors="ignore")
    guid = re.search(r"\{\s*(0x[0-9a-fA-F]+),\s*(0x[0-9a-fA-F]+),\s*(0x[0-9a-fA-F]+),\s*"
                     r"\{\s*([^}]+)\}\s*\}", t)
    guid_norm = None
    if guid:
        parts = [guid.group(1), guid.group(2), guid.group(3)] + \
                [x.strip() for x in guid.group(4).split(",")]
        guid_norm = tuple(int(x, 16) for x in parts)
    defines = dict(re.findall(r"#define\s+(ONYX_FDT_\w+)\s+\(?\s*([0-9]+U?(?:\s*\*\s*[0-9]+U?)*)",
                              t))
    defines = {k: re.sub(r"\s+", "", v) for k, v in defines.items()
               if k != "ONYX_FDT_HANDOFF_HOB_GUID"}
    struct = re.search(r"typedef struct \{(.*?)\} ONYX_FDT_HANDOFF_HOB;", t, re.S)
    fields = []
    if struct:
        body = re.sub(r"//[^\n]*|/\*.*?\*/", "", struct.group(1), flags=re.S)
        fields = re.findall(r"\b(UINT32|UINT64|INT32)\s+(\w+)\s*;", body)
    size_assert = bool(re.search(r"sizeof\s*\(ONYX_FDT_HANDOFF_HOB\)\s*==\s*48", t))
    return guid_norm, defines, fields, size_assert


def check_hob():
    prod = ROOT / "edk2/SecOnyxHandoff/OnyxHandoff.h"
    cons = ROOT / "edk2/OnyxDtPublishDxe/OnyxDtPublishDxe.h"
    pg, pd_, pf, pa = parse_header(prod)
    cg, cd, cf, ca = parse_header(cons)
    record(pg is not None and pg == cg, "hob:guid-producer-eq-consumer",
           f"producer={pg} consumer={cg}")
    shared = sorted(set(pd_) & set(cd))
    record(bool(shared) and all(pd_[k] == cd[k] for k in shared),
           "hob:shared-defines-equal", f"shared={shared}")
    record(pf == cf and len(pf) == 8, "hob:struct-fields-identical",
           f"fields={pf}")
    # 48B layout: 4x4B header words + 4x8B addresses, no padding needed.
    sizes = {"UINT32": 4, "INT32": 4, "UINT64": 8}
    total = sum(sizes[t] for t, _ in pf)
    record(total == 48, "hob:struct-size-48", f"computed={total}B")
    record(pa and ca, "hob:size-assert-both-sides",
           f"producer={pa} consumer={ca}")
    # Voided draft GUID must not reappear in code/patches/scripts.
    hits = []
    for base in ("edk2", "patches", "scripts"):
        for f in (ROOT / base).rglob("*"):
            if f.is_file() and f.suffix in (".c", ".h", ".patch", ".py", ".inf"):
                if "abd034" + "f3" in f.read_text(errors="ignore").lower():
                    hits.append(str(f.relative_to(ROOT)))
    record(not hits, "hob:voided-guid-absent", f"hits={hits}")


# ------------------------------------------------------------ doc links
def iter_md():
    # Prune excluded trees at the top level: ROOT.rglob traverses
    # firmware/research/backups (26 GB) before filtering, which under
    # parallel load exceeded the regression's 120 s subprocess timeout
    # (2026-12-24, lines AF/AU). Same file set, no descent.
    for dirpath, dirnames, filenames in os.walk(ROOT):
        if Path(dirpath) == ROOT:
            dirnames[:] = [d for d in dirnames if d not in EXCLUDE_DIRS]
        if Path(dirpath) == ROOT / "tools":
            # Extracted third-party toolchain trees (tools/nix-kv,
            # 2026-12-24) are not project docs; prune narrowly,
            # same rule as run-static-checks.py iter_md_files.
            dirnames[:] = [d for d in dirnames if d != "nix-kv"]
        if Path(dirpath) == ROOT / "artifacts" / \
                "dropbear-pin-2026-12-24-UNVERIFIED":
            # Extracted upstream dropbear source tree (KV route-A
            # acquisition, 2026-12-24) is not project docs; its
            # internal upstream links (DEVELOPING.md ->
            # ./localoptions.h) are not this project's to fix.
            # Narrow prune, artifacts/ itself stays scanned.
            dirnames[:] = [d for d in dirnames if d != "src-tree"]
        if Path(dirpath) == ROOT / "artifacts" / \
                "rootfs-closure-UNVERIFIED":
            # Imported Nix store tree: .md symlinks resolve in
            # rootfs namespace, not host. Narrow prune.
            dirnames[:] = [d for d in dirnames if d != "rootfs"]
        dirnames.sort()
        for name in sorted(filenames):
            if name.endswith(".md"):
                yield Path(dirpath) / name


def check_doc_links():
    bad, anchors_bad, total, sandbox_total = [], [], 0, 0
    heading_cache = {}

    def anchors(path):
        if path not in heading_cache:
            hs = set()
            for line in path.read_text(errors="ignore").splitlines():
                m = re.match(r"#{1,6}\s+(.*)", line)
                if m:
                    slug = re.sub(r"[^\w\- ]", "", m.group(1).strip().lower())
                    hs.add(re.sub(r"\s+", "-", slug))
            heading_cache[path] = hs
        return heading_cache[path]

    for p in iter_md():
        text = re.sub(r"```.*?```", "", p.read_text(errors="ignore"), flags=re.S)
        for m in re.finditer(r"\[[^\]]*\]\(([^)]+)\)", text):
            u = m.group(1).strip().strip("<>").split()[0]
            if u.startswith("sandbox://workspace/"):
                sandbox_total += 1
                total += 1
                target = ROOT.parent / u[len("sandbox://workspace/"):]
                if not target.exists():
                    bad.append(f"{p.relative_to(ROOT)} -> {u}")
                continue
            if re.match(r"^[a-z][a-z0-9+.-]*://|^mailto:", u):
                continue
            path_part, _, frag = u.partition("#")
            total += 1
            if path_part:
                target = (p.parent / urllib.parse.unquote(path_part)).resolve()
                if not target.exists():
                    bad.append(f"{p.relative_to(ROOT)} -> {u}")
                    continue
            else:
                target = p
            if frag and target.suffix == ".md":
                if urllib.parse.unquote(frag).lower() not in anchors(target):
                    anchors_bad.append(f"{p.relative_to(ROOT)} -> {u}")
    record(not bad, "docs:links-enhanced",
           f"{total} links ({sandbox_total} sandbox://), {len(bad)} broken"
           + ("; " + "; ".join(bad[:10]) if bad else ""))
    record(not anchors_bad, "docs:anchors",
           f"{len(anchors_bad)} bad anchors"
           + ("; " + "; ".join(anchors_bad[:10]) if anchors_bad else ""))


# -------------------------------------------------- synthetic negatives
def check_synthetic_negatives():
    good = ("Subject: x\n\ndiff --git a/f b/f\n--- a/f\n+++ b/f\n"
            "@@ -1,2 +1,2 @@\n ctx\n-old\n+new\n")
    record(validate_patch_text(good) == [], "synthetic:patch-good-accepted")
    bad_count = good.replace("@@ -1,2 +1,2 @@", "@@ -1,3 +1,2 @@")
    record(bool(validate_patch_text(bad_count)), "synthetic:patch-hunk-count-mismatch-rejected")
    record(bool(validate_patch_text("no subject, no diff\n")),
           "synthetic:patch-garbage-rejected")
    record(bool(validate_patch_text(good.replace("@@ -1,2 +1,2 @@", "@@ broken @@"))),
           "synthetic:patch-malformed-hunk-rejected")


def main():
    check_patches()
    check_hob()
    check_doc_links()
    check_synthetic_negatives()
    passed = sum(1 for ok, _, _ in RESULTS if ok)
    print(json.dumps({"self_test": "PASS" if passed == len(RESULTS) else "FAIL",
                      "passed": passed, "total": len(RESULTS)}))
    print("NOTE: static/text PASS only; not build/boot/KMI/recovery verification.")
    return 0 if passed == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main())
