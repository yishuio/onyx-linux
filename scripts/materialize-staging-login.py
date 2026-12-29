#!/usr/bin/env python3
# UNVERIFIED / HOST-SIDE ONLY. Materializes the stage1 staging login
# template (nixos/stage1/staging-login/, T1) into a caller-provided
# staging tree, implementing STAGING_TEMPLATE_2026-12-24.md (line DL)
# section 3, batch T2. Never touches a device, never calls
# adb/fastboot, never generates or injects keys, never creates
# bin/sh, shadow, or host keys, and never writes outside the
# MANIFEST.tsv entry set under --dest.
#
# Usage:
#   materialize-staging-login.py --dest <staging> [--template <dir>]
#   materialize-staging-login.py --check-only [--template <dir>]
#   materialize-staging-login.py --self-test
#
# --template defaults to ../nixos/stage1/staging-login relative to
# this script. Output is JSON (verdict MATERIALIZED_UNVERIFIED /
# CHECK_PASS / REJECT, per-entry path/type/mode/sha256/action, and
# the MANIFEST.tsv SHA256). Exit codes: 0 success, 2 policy/conflict
# rejection, 1 corrupt/unreadable input or mid-write I/O failure.
# --self-test prints PASS/FAIL lines plus a "self-test: N/N PASS"
# summary, matching the other host-side checkers, and uses only
# synthetic templates in a temp dir (no repo input dependency).
#
# Semantics (DL section 3.2, fail-closed):
#   * Full precheck before any write: strict MANIFEST parsing,
#     source regular-file/size/SHA256 verification, template
#     extra-entry rejection, and destination conflict checks.
#   * Pre-existing destination entries are accepted only when type,
#     mode, and (for files) bytes exactly match the manifest
#     (already_present_identical, idempotent rerun). A pre-existing
#     directory with the wrong mode (e.g. etc 0775) is rejected,
#     never silently chmodded.
#   * New directories/files are created then immediately chmodded
#     to the manifest mode (umask-independent) and re-read for
#     mode/hash verification. Ownership is not chowned: staging
#     ownership is not the contract surface (the packaging script
#     normalizes newc uid/gid to 0 and L3 checks the artifact).
#   * Mid-write failure rolls back only paths created by this run,
#     in reverse order; pre-existing paths are never touched.
#   * Symlinks are never followed: template root, sources, dest
#     root, and any pre-existing destination entry that is a
#     symlink are rejected.
#
# A MATERIALIZED_UNVERIFIED / CHECK_PASS verdict proves only that
# the login segment matches the template contract on this host. It
# does not prove dropbear login works, does not substitute for the
# packaging script's login-prerequisite assertions, and produces no
# device authorization. Probe remains NO-GO; artifacts UNVERIFIED.
import argparse
import hashlib
import json
import os
import re
import stat
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

HEADER = "installed_path\ttype\tmode\tsize\tsha256\tsource"
META_FILES = {"README.md", "MANIFEST.tsv", ".gitattributes"}
FORBIDDEN_BASENAMES = {"authorized_keys", "shadow", "gshadow"}
MODE_RE = re.compile(r"^0[0-7]{3}$")
SHA_RE = re.compile(r"^[0-9a-f]{64}$")
SIZE_RE = re.compile(r"^(0|[1-9][0-9]*)$")
COMPONENT_RE = re.compile(r"^[A-Za-z0-9._-]+$")


class Reject(Exception):
    def __init__(self, code, detail, exit_code=2):
        super().__init__(detail)
        self.code = code
        self.detail = detail
        self.exit_code = exit_code


@dataclass
class Entry:
    path: str
    type: str
    mode: int
    mode_text: str
    size: object  # int for files, None for dirs
    sha256: object  # str for files, None for dirs
    source: object  # str for files, None for dirs


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def validate_rel(path, what):
    if (not path or path.startswith("/") or "\\" in path
            or path.endswith("/")):
        raise Reject("bad_path", f"{what} is not a clean relative "
                                 f"path: {path!r}")
    parts = path.split("/")
    for part in parts:
        if part in ("", ".", "..") or not COMPONENT_RE.match(part):
            raise Reject("bad_path", f"{what} has an unsafe "
                                     f"component: {path!r}")
    return parts


def parse_manifest(raw):
    try:
        text = raw.decode("ascii")
    except UnicodeDecodeError:
        raise Reject("manifest_not_ascii", "MANIFEST.tsv is not ASCII",
                     exit_code=1)
    if "\r" in text:
        raise Reject("manifest_crlf", "MANIFEST.tsv contains CR",
                     exit_code=1)
    if not text.endswith("\n"):
        raise Reject("manifest_no_trailing_lf",
                     "MANIFEST.tsv lacks a trailing LF", exit_code=1)
    lines = text[:-1].split("\n")
    if not lines or lines[0] != HEADER:
        raise Reject("manifest_header",
                     "MANIFEST.tsv header is not verbatim", exit_code=1)
    if len(lines) < 2:
        raise Reject("manifest_empty", "MANIFEST.tsv has no entries",
                     exit_code=1)
    entries = []
    seen_paths = set()
    seen_sources = set()
    dir_paths = set()
    for lineno, line in enumerate(lines[1:], start=2):
        if not line:
            raise Reject("manifest_blank_line",
                         f"MANIFEST.tsv line {lineno} is blank",
                         exit_code=1)
        cols = line.split("\t")
        if len(cols) != 6:
            raise Reject("manifest_columns",
                         f"MANIFEST.tsv line {lineno} has "
                         f"{len(cols)} columns, expected 6", exit_code=1)
        path, typ, mode_text, size_text, sha_text, source = cols
        parts = validate_rel(path, "installed_path")
        if parts[-1] in FORBIDDEN_BASENAMES or ".ssh" in parts:
            raise Reject("forbidden_path",
                         f"installed_path is on the DL 2.3 red "
                         f"list: {path}")
        if path in META_FILES:
            raise Reject("forbidden_path",
                         f"template meta file must not be "
                         f"installed: {path}")
        if path in seen_paths:
            raise Reject("duplicate_path",
                         f"duplicate installed_path: {path}")
        seen_paths.add(path)
        if typ not in ("dir", "file"):
            raise Reject("unknown_type",
                         f"unknown type for {path}: {typ!r}")
        if not MODE_RE.match(mode_text):
            raise Reject("bad_mode",
                         f"mode for {path} is not four-digit "
                         f"octal: {mode_text!r}")
        mode = int(mode_text, 8)
        if len(parts) > 1 and "/".join(parts[:-1]) not in dir_paths:
            raise Reject("parent_not_declared",
                         f"parent directory of {path} is not an "
                         f"earlier dir entry")
        if typ == "dir":
            if size_text != "-" or sha_text != "-" or source != "-":
                raise Reject("dir_row_fields",
                             f"dir row for {path} must use '-' for "
                             f"size/sha256/source")
            entries.append(Entry(path, typ, mode, mode_text,
                                 None, None, None))
            dir_paths.add(path)
        else:
            if not SIZE_RE.match(size_text):
                raise Reject("bad_size",
                             f"size for {path} is not a plain "
                             f"decimal: {size_text!r}")
            if not SHA_RE.match(sha_text):
                raise Reject("bad_sha256",
                             f"sha256 for {path} is not 64 lower-"
                             f"case hex")
            validate_rel(source, "source")
            if source in META_FILES:
                raise Reject("bad_source",
                             f"source for {path} is a template "
                             f"meta file: {source}")
            if source in seen_sources:
                raise Reject("duplicate_source",
                             f"duplicate source: {source}")
            seen_sources.add(source)
            entries.append(Entry(path, typ, mode, mode_text,
                                 int(size_text), sha_text, source))
    return entries


def lstat_or_none(path):
    try:
        return os.lstat(path)
    except FileNotFoundError:
        return None


def load_template(template):
    """Validate template + MANIFEST; return (entries, manifest_sha,
    {installed_path: source_bytes}). Raises Reject; writes nothing."""
    template = Path(template)
    st = lstat_or_none(template)
    if st is None or stat.S_ISLNK(st.st_mode) \
            or not stat.S_ISDIR(st.st_mode):
        raise Reject("template_not_dir",
                     "template must be an existing real directory",
                     exit_code=1)
    manifest_path = template / "MANIFEST.tsv"
    st = lstat_or_none(manifest_path)
    if st is None or stat.S_ISLNK(st.st_mode) \
            or not stat.S_ISREG(st.st_mode):
        raise Reject("manifest_missing",
                     "template MANIFEST.tsv missing or not a "
                     "regular file", exit_code=1)
    try:
        raw = manifest_path.read_bytes()
    except OSError as exc:
        raise Reject("manifest_unreadable", str(exc), exit_code=1)
    entries = parse_manifest(raw)
    manifest_sha = sha256_bytes(raw)

    # Source verification: regular file, no symlink, no exec bit,
    # exact size + SHA256.
    source_bytes = {}
    for entry in entries:
        if entry.type != "file":
            continue
        src = template.joinpath(*entry.source.split("/"))
        st = lstat_or_none(src)
        if st is None:
            raise Reject("source_missing",
                         f"template source missing: {entry.source}")
        if stat.S_ISLNK(st.st_mode) or not stat.S_ISREG(st.st_mode):
            raise Reject("source_not_regular",
                         f"template source is not a regular "
                         f"file: {entry.source}")
        if st.st_mode & 0o111:
            raise Reject("source_executable",
                         f"template source carries an exec bit: "
                         f"{entry.source}")
        try:
            data = src.read_bytes()
        except OSError as exc:
            raise Reject("source_unreadable",
                         f"{entry.source}: {exc}", exit_code=1)
        if len(data) != entry.size:
            raise Reject("source_size_mismatch",
                         f"{entry.source}: size {len(data)} != "
                         f"manifest {entry.size}")
        if sha256_bytes(data) != entry.sha256:
            raise Reject("source_sha_mismatch",
                         f"{entry.source}: SHA256 does not match "
                         f"MANIFEST.tsv")
        source_bytes[entry.path] = data

    # Template must not grow a second staging tree: every entry on
    # disk is a meta file, a declared source, or an ancestor
    # directory of a declared source.
    allowed_files = set(META_FILES) | {e.source for e in entries
                                       if e.type == "file"}
    allowed_dirs = set()
    for rel in allowed_files:
        parts = rel.split("/")
        for i in range(1, len(parts)):
            allowed_dirs.add("/".join(parts[:i]))
    for dirpath, dirnames, filenames in os.walk(template,
                                                followlinks=False):
        dirnames.sort()
        for name in sorted(dirnames):
            p = Path(dirpath) / name
            rel = p.relative_to(template).as_posix()
            if p.is_symlink():
                raise Reject("template_symlink",
                             f"symlink in template: {rel}")
            if rel not in allowed_dirs:
                raise Reject("template_extra_dir",
                             f"undeclared directory in template: "
                             f"{rel}")
        for name in sorted(filenames):
            p = Path(dirpath) / name
            rel = p.relative_to(template).as_posix()
            st = os.lstat(p)
            if stat.S_ISLNK(st.st_mode) \
                    or not stat.S_ISREG(st.st_mode):
                raise Reject("template_not_regular",
                             f"non-regular file in template: {rel}")
            if rel not in allowed_files:
                raise Reject("template_extra_file",
                             f"undeclared file in template: {rel}")
    return entries, manifest_sha, source_bytes


def mode_of(st):
    return stat.S_IMODE(st.st_mode)


def precheck_dest(dest, entries, source_bytes):
    """Return {path: action} after checking every destination
    conflict. Writes nothing."""
    dest = Path(dest)
    st = lstat_or_none(dest)
    if st is None or stat.S_ISLNK(st.st_mode) \
            or not stat.S_ISDIR(st.st_mode):
        raise Reject("dest_not_dir",
                     "--dest must be an existing real directory "
                     "(staging root is created by the caller)")
    actions = {}
    for entry in entries:
        target = dest.joinpath(*entry.path.split("/"))
        st = lstat_or_none(target)
        if st is None:
            actions[entry.path] = "created"
            continue
        if stat.S_ISLNK(st.st_mode):
            raise Reject("dest_symlink",
                         f"destination entry is a symlink: "
                         f"{entry.path}")
        if entry.type == "dir":
            if not stat.S_ISDIR(st.st_mode):
                raise Reject("dest_type_mismatch",
                             f"destination {entry.path} exists "
                             f"and is not a directory")
            if mode_of(st) != entry.mode:
                raise Reject("dest_dir_mode_mismatch",
                             f"destination directory {entry.path} "
                             f"mode {mode_of(st):04o} != manifest "
                             f"{entry.mode_text}; refusing to "
                             f"silently chmod, fix staging first")
        else:
            if not stat.S_ISREG(st.st_mode):
                raise Reject("dest_type_mismatch",
                             f"destination {entry.path} exists "
                             f"and is not a regular file")
            if mode_of(st) != entry.mode:
                raise Reject("dest_file_mode_mismatch",
                             f"destination file {entry.path} mode "
                             f"{mode_of(st):04o} != manifest "
                             f"{entry.mode_text}")
            try:
                data = target.read_bytes()
            except OSError as exc:
                raise Reject("dest_unreadable",
                             f"{entry.path}: {exc}", exit_code=1)
            if data != source_bytes[entry.path]:
                raise Reject("dest_file_bytes_mismatch",
                             f"destination file {entry.path} "
                             f"bytes differ from the template")
        actions[entry.path] = "already_present_identical"
    return actions


def verify_entry(dest, entry, source_bytes):
    target = Path(dest).joinpath(*entry.path.split("/"))
    st = os.lstat(target)
    if mode_of(st) != entry.mode:
        raise Reject("post_mode_mismatch",
                     f"{entry.path} mode {mode_of(st):04o} != "
                     f"{entry.mode_text} after materialize",
                     exit_code=1)
    if entry.type == "file":
        if sha256_bytes(target.read_bytes()) != entry.sha256:
            raise Reject("post_sha_mismatch",
                         f"{entry.path} SHA256 mismatch after "
                         f"materialize", exit_code=1)


def materialize(template, dest):
    entries, manifest_sha, source_bytes = load_template(template)
    actions = precheck_dest(dest, entries, source_bytes)
    dest = Path(dest)
    created = []  # (path, type) in creation order, for rollback
    try:
        for entry in entries:
            if actions[entry.path] != "created":
                continue
            target = dest.joinpath(*entry.path.split("/"))
            if entry.type == "dir":
                os.mkdir(target, 0o700)
                created.append((target, "dir"))
                os.chmod(target, entry.mode)
            else:
                fd = os.open(target,
                             os.O_WRONLY | os.O_CREAT | os.O_EXCL
                             | getattr(os, "O_NOFOLLOW", 0), 0o600)
                created.append((target, "file"))
                try:
                    os.write(fd, source_bytes[entry.path])
                    os.fchmod(fd, entry.mode)
                finally:
                    os.close(fd)
            verify_entry(dest, entry, source_bytes)
        for entry in entries:
            verify_entry(dest, entry, source_bytes)
    except Reject:
        _rollback(created)
        raise
    except OSError as exc:
        _rollback(created)
        raise Reject("io_failure",
                     f"mid-write failure, rolled back "
                     f"{len(created)} created path(s): {exc}",
                     exit_code=1)
    items = [{"path": e.path, "type": e.type, "mode": e.mode_text,
              "sha256": e.sha256, "action": actions[e.path]}
             for e in entries]
    return {"verdict": "MATERIALIZED_UNVERIFIED",
            "manifest_sha256": manifest_sha, "entries": items}


def _rollback(created):
    for target, typ in reversed(created):
        try:
            if typ == "dir":
                os.rmdir(target)
            else:
                os.unlink(target)
        except OSError:
            pass  # best effort; original failure is what is reported


def check_only(template):
    entries, manifest_sha, _ = load_template(template)
    items = [{"path": e.path, "type": e.type, "mode": e.mode_text,
              "sha256": e.sha256, "action": "checked"}
             for e in entries]
    return {"verdict": "CHECK_PASS",
            "manifest_sha256": manifest_sha, "entries": items}


def default_template():
    return (Path(__file__).resolve().parent.parent
            / "nixos" / "stage1" / "staging-login")


# ------------------------------------------------------------------
# Self-test: synthetic template mirroring the T1 contract bytes.
# ------------------------------------------------------------------
SYNTH_FILES = {
    "etc/passwd": b"root:x:0:0:root:/root:/bin/sh\n",
    "etc/shells": b"/bin/sh\n",
    "etc/group": b"root:x:0:\n",
}
SYNTH_DIRS = [("etc", "0755"), ("etc/onyx", "0755"),
              ("root", "0700")]


def synth_manifest(files=None, extra_rows=(), mutate=None):
    files = SYNTH_FILES if files is None else files
    rows = [HEADER]
    rows.append("etc\tdir\t0755\t-\t-\t-")
    rows.append("etc/onyx\tdir\t0755\t-\t-\t-")
    for path in ("etc/passwd", "etc/shells", "etc/group"):
        if path in files:
            data = files[path]
            rows.append(f"{path}\tfile\t0644\t{len(data)}\t"
                        f"{sha256_bytes(data)}\t{path}")
    rows.append("root\tdir\t0700\t-\t-\t-")
    rows.extend(extra_rows)
    text = "\n".join(rows) + "\n"
    if mutate is not None:
        text = mutate(text)
    return text


def make_template(root, files=None, manifest=None, extra=None):
    files = SYNTH_FILES if files is None else files
    tpl = Path(root) / "template"
    (tpl / "etc").mkdir(parents=True)
    for rel, data in files.items():
        p = tpl.joinpath(*rel.split("/"))
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
    (tpl / "README.md").write_text("synthetic\n")
    (tpl / ".gitattributes").write_text("etc/* text eol=lf\n")
    (tpl / "MANIFEST.tsv").write_text(
        synth_manifest(files) if manifest is None else manifest)
    if extra is not None:
        extra(tpl)
    return tpl


def snapshot_tree(root):
    root = Path(root)
    out = {}
    for dirpath, dirnames, filenames in os.walk(root):
        for name in dirnames + filenames:
            p = Path(dirpath) / name
            rel = p.relative_to(root).as_posix()
            st = os.lstat(p)
            out[rel] = (mode_of(st),
                        sha256_bytes(p.read_bytes())
                        if stat.S_ISREG(st.st_mode) else None)
    return out


def expect_reject(fn, code=None):
    try:
        fn()
    except Reject as exc:
        return code is None or exc.code == code
    return False


def cmd_self_test(_args):
    results = []

    def record(name, ok):
        results.append((name, bool(ok)))

    with tempfile.TemporaryDirectory(
            prefix="onyx-staging-login-") as td:
        td = Path(td)

        def fresh(name, **kw):
            base = td / name
            base.mkdir()
            tpl = make_template(base, **kw)
            dest = base / "staging"
            dest.mkdir()
            return tpl, dest

        # 1-2: umask independence, exact modes, no red-list files.
        for label, mask in (("umask0077", 0o077), ("umask0022", 0o022)):
            tpl, dest = fresh(label)
            old = os.umask(mask)
            try:
                out = materialize(tpl, dest)
            finally:
                os.umask(old)
            modes = {rel: mode_of(os.lstat(dest / rel))
                     for rel in ("etc", "etc/onyx", "etc/passwd",
                                 "etc/shells", "etc/group", "root")}
            record(f"{label}-exact-modes",
                   out["verdict"] == "MATERIALIZED_UNVERIFIED"
                   and modes == {"etc": 0o755, "etc/onyx": 0o755,
                                 "etc/passwd": 0o644,
                                 "etc/shells": 0o644,
                                 "etc/group": 0o644, "root": 0o700}
                   and all(i["action"] == "created"
                           for i in out["entries"]))
            if label == "umask0077":
                record("no-red-list-or-meta-installed",
                       not (dest / "etc/onyx/authorized_keys").exists()
                       and not (dest / "etc/shadow").exists()
                       and not (dest / "MANIFEST.tsv").exists()
                       and not (dest / "README.md").exists())

        # 3: idempotent rerun.
        tpl, dest = fresh("idem")
        materialize(tpl, dest)
        before = snapshot_tree(dest)
        out = materialize(tpl, dest)
        record("idempotent-rerun",
               all(i["action"] == "already_present_identical"
                   for i in out["entries"])
               and snapshot_tree(dest) == before)

        # 4: check-only passes and writes nothing.
        tpl, dest = fresh("checkonly")
        before = snapshot_tree(tpl)
        out = check_only(tpl)
        record("check-only-zero-writes",
               out["verdict"] == "CHECK_PASS"
               and snapshot_tree(tpl) == before
               and not any(dest.iterdir()))

        # 5: CRLF-tampered template file rejected by hash gate.
        crlf = dict(SYNTH_FILES)
        crlf["etc/passwd"] = SYNTH_FILES["etc/passwd"].replace(
            b"\n", b"\r\n")
        # Manifest still records the LF originals.
        tpl, dest = fresh("crlf", files=crlf,
                          manifest=synth_manifest(SYNTH_FILES))
        record("crlf-template-rejected",
               expect_reject(lambda: materialize(tpl, dest),
                             "source_size_mismatch")
               and not any(dest.iterdir()))

        # 6: missing source.
        tpl, dest = fresh(
            "missing",
            extra=lambda t: (t / "etc/group").unlink())
        record("missing-source-rejected",
               expect_reject(lambda: materialize(tpl, dest),
                             "source_missing"))

        # 7: extra undeclared template file.
        tpl, dest = fresh(
            "extrafile",
            extra=lambda t: (t / "etc/shadow").write_text("x\n"))
        record("extra-template-file-rejected",
               expect_reject(lambda: materialize(tpl, dest),
                             "template_extra_file"))

        # 8: extra empty template directory.
        tpl, dest = fresh(
            "extradir",
            extra=lambda t: (t / "bin").mkdir())
        record("extra-template-dir-rejected",
               expect_reject(lambda: materialize(tpl, dest),
                             "template_extra_dir"))

        # 9: symlink source.
        def symlink_source(t):
            (t / "etc/shells").unlink()
            os.symlink("passwd", t / "etc/shells")
        tpl, dest = fresh("symlinksrc", extra=symlink_source)
        record("symlink-source-rejected",
               expect_reject(lambda: materialize(tpl, dest),
                             "source_not_regular"))

        # 10: duplicate manifest row.
        tpl, dest = fresh(
            "dup",
            manifest=synth_manifest(
                extra_rows=("etc\tdir\t0755\t-\t-\t-",)))
        record("duplicate-row-rejected",
               expect_reject(lambda: materialize(tpl, dest),
                             "duplicate_path"))

        # 11: path traversal / absolute / backslash.
        for label, bad in (("traversal", "../etc/passwd"),
                           ("absolute", "/etc/passwd"),
                           ("backslash", "etc\\passwd")):
            tpl, dest = fresh(
                label,
                manifest=synth_manifest(mutate=lambda s, b=bad:
                                        s.replace("etc/passwd\tfile",
                                                  f"{b}\tfile", 1)))
            record(f"{label}-path-rejected",
                   expect_reject(lambda: materialize(tpl, dest),
                                 "bad_path"))

        # 12: unknown type, bad mode, bad header.
        tpl, dest = fresh(
            "unktype",
            manifest=synth_manifest(mutate=lambda s:
                                    s.replace("etc\tdir",
                                              "etc\tlink", 1)))
        record("unknown-type-rejected",
               expect_reject(lambda: materialize(tpl, dest),
                             "unknown_type"))
        tpl, dest = fresh(
            "badmode",
            manifest=synth_manifest(mutate=lambda s:
                                    s.replace("etc\tdir\t0755",
                                              "etc\tdir\t755", 1)))
        record("bad-mode-rejected",
               expect_reject(lambda: materialize(tpl, dest),
                             "bad_mode"))
        tpl, dest = fresh(
            "badheader",
            manifest=synth_manifest(mutate=lambda s:
                                    s.replace("installed_path",
                                              "path", 1)))
        record("bad-header-rejected",
               expect_reject(lambda: materialize(tpl, dest),
                             "manifest_header"))

        # 13: manifest trying to install a red-list path.
        tpl, dest = fresh(
            "redlist",
            manifest=synth_manifest(
                extra_rows=("etc/shadow\tfile\t0600\t2\t"
                            + sha256_bytes(b"x\n")
                            + "\tetc/shadow",)))
        record("red-list-row-rejected",
               expect_reject(lambda: materialize(tpl, dest),
                             "forbidden_path"))

        # 14: pre-existing etc 0775 rejected, not chmodded, and
        # precheck failure means zero writes elsewhere.
        tpl, dest = fresh("etc0775")
        (dest / "etc").mkdir()
        os.chmod(dest / "etc", 0o775)
        record("preexisting-etc-0775-rejected-unchanged",
               expect_reject(lambda: materialize(tpl, dest),
                             "dest_dir_mode_mismatch")
               and mode_of(os.lstat(dest / "etc")) == 0o775
               and not (dest / "root").exists())

        # 15: pre-existing different-bytes passwd rejected.
        tpl, dest = fresh("diffpasswd")
        (dest / "etc").mkdir()
        os.chmod(dest / "etc", 0o755)
        (dest / "etc/passwd").write_bytes(b"root::0:0::/:/bin/sh\n")
        os.chmod(dest / "etc/passwd", 0o644)
        record("preexisting-diff-passwd-rejected",
               expect_reject(lambda: materialize(tpl, dest),
                             "dest_file_bytes_mismatch")
               and (dest / "etc/passwd").read_bytes()
               == b"root::0:0::/:/bin/sh\n"
               and not (dest / "root").exists())

        # 16: pre-existing identical file, wrong mode rejected.
        tpl, dest = fresh("wrongmode")
        (dest / "etc").mkdir()
        os.chmod(dest / "etc", 0o755)
        (dest / "etc/passwd").write_bytes(SYNTH_FILES["etc/passwd"])
        os.chmod(dest / "etc/passwd", 0o600)
        record("preexisting-wrong-file-mode-rejected",
               expect_reject(lambda: materialize(tpl, dest),
                             "dest_file_mode_mismatch"))

        # 17: pre-existing symlink at a destination entry.
        tpl, dest = fresh("destsymlink")
        os.symlink("/tmp", dest / "etc")
        record("dest-symlink-rejected",
               expect_reject(lambda: materialize(tpl, dest),
                             "dest_symlink"))

        # 18: dest missing / dest is a file.
        tpl, dest = fresh("destmissing")
        record("dest-missing-rejected",
               expect_reject(
                   lambda: materialize(tpl, dest / "nope"),
                   "dest_not_dir"))
        record("dest-file-rejected",
               expect_reject(
                   lambda: materialize(tpl, tpl / "README.md"),
                   "dest_not_dir"))

        # 19: mid-write failure rolls back only newly created
        # paths; a pre-existing identical entry survives.
        tpl, dest = fresh("rollback")
        (dest / "etc").mkdir()
        os.chmod(dest / "etc", 0o755)
        (dest / "etc/passwd").write_bytes(SYNTH_FILES["etc/passwd"])
        os.chmod(dest / "etc/passwd", 0o644)
        real_fchmod = os.fchmod

        def failing_fchmod(fd, mode):
            # Fail when chmodding the first newly created file
            # (etc/shells; etc/passwd pre-exists), after etc/onyx
            # was already created by this run.
            if mode == 0o644:
                raise OSError("synthetic mid-write failure")
            return real_fchmod(fd, mode)

        os.fchmod = failing_fchmod
        try:
            rejected = expect_reject(
                lambda: materialize(tpl, dest), "io_failure")
        finally:
            os.fchmod = real_fchmod
        record("mid-write-rollback-only-created",
               rejected
               and (dest / "etc/passwd").read_bytes()
               == SYNTH_FILES["etc/passwd"]
               and mode_of(os.lstat(dest / "etc")) == 0o755
               and not (dest / "etc/onyx").exists()
               and not (dest / "etc/shells").exists()
               and not (dest / "etc/group").exists()
               and not (dest / "root").exists())

        # 20: manifest SHA in output matches the manifest bytes.
        tpl, dest = fresh("manifestsha")
        out = check_only(tpl)
        record("manifest-sha-reported",
               out["manifest_sha256"]
               == sha256_bytes((tpl / "MANIFEST.tsv").read_bytes()))

    failed = [name for name, ok in results if not ok]
    for name, ok in results:
        print(f"{'PASS' if ok else 'FAIL'} {name}")
    print(f"self-test: {len(results) - len(failed)}/"
          f"{len(results)} PASS")
    return 0 if not failed else 1


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Materialize the stage1 staging login template "
                    "(host-side, UNVERIFIED).")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--dest", metavar="STAGING",
                       help="existing staging directory to fill")
    group.add_argument("--check-only", action="store_true",
                       help="validate template+MANIFEST, write "
                            "nothing")
    group.add_argument("--self-test", action="store_true",
                       help="synthetic tests in a temp dir")
    parser.add_argument("--template", metavar="DIR",
                        help="template dir (default: repo "
                             "nixos/stage1/staging-login)")
    args = parser.parse_args(argv)
    if args.self_test:
        return cmd_self_test(args)
    template = args.template or str(default_template())
    try:
        if args.check_only:
            out = check_only(template)
        else:
            out = materialize(template, args.dest)
    except Reject as exc:
        print(json.dumps(
            {"verdict": "REJECT",
             "errors": [{"code": exc.code, "detail": exc.detail}]},
            indent=2, sort_keys=True))
        return exc.exit_code
    print(json.dumps(out, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
