#!/usr/bin/env python3
# UNVERIFIED / HOST-SIDE SYNTHETIC ONLY.
#
# Static + synthetic review of patches-draft/sipolicy-callback.md
# (parallel CN draft, KG review). This checker:
#   * verifies the recorded SecureBootHandler.c baseline (hash, CRLF,
#     call chain, gate order) in the local Mu-Silicium build tree;
#   * extracts the draft unified diff, proves it is a pure insertion
#     against that baseline, and applies it to an in-memory copy only;
#   * compiles the original and patched SetupSecureBoot() bodies with
#     host mocks (no EDK2 build, no EFI binary is run) for
#     ENABLE_SECUREBOOT = 0 / 1 / 2 / undefined, including failure
#     injection on the enroll/create/register steps.
#
# It never writes to the build tree, never touches a device, and a
# PASS here is not a build, boot, or probe-readiness claim. The draft
# remains unapplied and unbuilt; probe NO-GO is unchanged.
#
# Exit codes: 0 PASS_STATIC_SYNTHETIC_ONLY, 2 FAIL, 3 INCOMPLETE
# (an input file is missing, e.g. the research tree is absent).
import argparse
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REL_SOURCE = ("research/Mu-Silicium-build/Silicon/Silicium/SiliciumPkg/"
              "Library/SecureBootHandlerLib/SecureBootHandler.c")
REL_HEADER = ("research/Mu-Silicium-build/Silicon/Silicium/SiliciumPkg/"
              "Library/SecureBootHandlerLib/SecureBootHandler.h")
REL_BOOTMGR = ("research/Mu-Silicium-build/Silicon/Silicium/SiliciumPkg/"
               "Library/BootManagerLib/BootManager.c")
REL_DSC = ("research/Mu-Silicium-build/Silicon/Silicium/SiliciumPkg/"
           "SiliciumPkg.dsc.inc")
REL_DRAFT = "patches-draft/sipolicy-callback.md"
BASELINE_SHA256 = ("0ce824532279a85043b0b2dd33efa78b675320ca566a0f58612f01"
                   "bfaf30a91d")
DIFF_TARGET = ("Silicon/Silicium/SiliciumPkg/Library/"
               "SecureBootHandlerLib/SecureBootHandler.c")


class Results:
    def __init__(self):
        self.items = []

    def check(self, name, cond, detail=""):
        self.items.append((name, bool(cond), detail))
        return bool(cond)

    @property
    def failed(self):
        return [i for i in self.items if not i[1]]


def extract_diff(draft_text):
    m = re.search(r"```diff\n(.*?)```", draft_text, re.S)
    if not m:
        raise ValueError("no ```diff block in draft")
    return m.group(1).rstrip("\n").split("\n")


def apply_pure_insertion(orig_lines, diff_lines):
    """Apply a diff that must contain only context + added lines.

    Returns (patched_lines, added_count). Raises ValueError on any
    deletion, context mismatch, or malformed hunk header.
    """
    patched = []
    added_indices = []
    orig_idx = 0
    added = 0
    i = 0
    targets = []
    while i < len(diff_lines):
        line = diff_lines[i]
        if line.startswith("diff --git "):
            targets.append(line)
            i += 1
            continue
        if line.startswith("--- ") or line.startswith("+++ "):
            targets.append(line)
            i += 1
            continue
        m = re.match(r"@@ -(\d+),(\d+) \+(\d+),(\d+) @@", line)
        if not m:
            raise ValueError(f"unexpected diff line: {line!r}")
        old_start, old_count, _new_start, new_count = (
            int(x) for x in m.groups())
        start = old_start - 1
        if start < orig_idx:
            raise ValueError("overlapping/out-of-order hunks")
        patched.extend(orig_lines[orig_idx:start])
        idx = start
        seen_old = seen_new = 0
        i += 1
        while i < len(diff_lines) and not diff_lines[i].startswith("@@ "):
            body = diff_lines[i]
            if body.startswith("+"):
                added_indices.append(len(patched))
                patched.append(body[1:])
                added += 1
                seen_new += 1
            elif body.startswith("-"):
                raise ValueError("draft must be pure insertion, "
                                 f"found deletion: {body!r}")
            elif body.startswith(" "):
                if idx >= len(orig_lines) or orig_lines[idx] != body[1:]:
                    raise ValueError(
                        f"context mismatch at source line {idx + 1}: "
                        f"{body[1:]!r}")
                patched.append(orig_lines[idx])
                idx += 1
                seen_old += 1
                seen_new += 1
            else:
                raise ValueError(f"malformed diff body line: {body!r}")
            i += 1
        if seen_old != old_count or seen_new != new_count:
            raise ValueError(
                f"hunk count mismatch: header -{old_count} +{new_count}, "
                f"body -{seen_old} +{seen_new}")
        orig_idx = idx
    patched.extend(orig_lines[orig_idx:])
    return patched, added, targets, added_indices


def extract_setup(lines):
    for i in range(len(lines) - 1):
        if lines[i].strip() == "EFI_STATUS" and \
                lines[i + 1].strip() == "SetupSecureBoot ()":
            return lines[i:]
    raise ValueError("SetupSecureBoot definition not found")


HARNESS_PRELUDE = r"""
#include <stdio.h>
#include <stddef.h>
typedef long EFI_STATUS;
typedef void *EFI_EVENT;
#define EFI_SUCCESS 0
#define EFI_D_ERROR 0
#define EFI_ERROR(s) ((s) != EFI_SUCCESS)
#define DEBUG(x) do { } while (0)
#define EVT_NOTIFY_SIGNAL 0x00000200
#define TPL_CALLBACK 8
#ifndef FAIL_STAGE
#define FAIL_STAGE 0
#endif
static int n_enroll, n_create, n_register, n_signal, arg_ok = 1;
static int g_guid;
static void *RegisteredSfsProtocol __attribute__((unused));
static void FileSystemCallback(void *Event, void *Context)
{ (void)Event; (void)Context; }
typedef void (*NotifyFn)(void *, void *);
static EFI_STATUS MockCreateEvent(unsigned Type, unsigned Tpl,
                                  NotifyFn Fn, void *Ctx,
                                  EFI_EVENT *Event)
{
  n_create++;
  if (Type != EVT_NOTIFY_SIGNAL || Tpl != TPL_CALLBACK ||
      Fn != FileSystemCallback || Ctx != NULL) arg_ok = 0;
  if (FAIL_STAGE == 2) return 5;
  *Event = (void *)0x1;
  return EFI_SUCCESS;
}
static EFI_STATUS MockRegister(void *Guid, EFI_EVENT Event, void **Reg)
{
  n_register++;
  if (Guid != (void *)&g_guid || Event != (void *)0x1) arg_ok = 0;
  if (FAIL_STAGE == 3) return 5;
  *Reg = (void *)0x2;
  return EFI_SUCCESS;
}
static void MockSignal(EFI_EVENT Event)
{
  n_signal++;
  if (Event != (void *)0x1) arg_ok = 0;
}
struct MockBS {
  EFI_STATUS (*CreateEvent)(unsigned, unsigned, NotifyFn, void *,
                            EFI_EVENT *);
  EFI_STATUS (*RegisterProtocolNotify)(void *, EFI_EVENT, void **);
  void (*SignalEvent)(EFI_EVENT);
};
static struct MockBS mock_bs = { MockCreateEvent, MockRegister,
                                 MockSignal };
static struct MockBS *gBS __attribute__((unused)) = &mock_bs;
#define gEfiSimpleFileSystemProtocolGuid g_guid
static EFI_STATUS __attribute__((unused)) SetSecureBootConfig(int Mode)
{
  n_enroll++;
  if (Mode != 0) arg_ok = 0;
  if (FAIL_STAGE == 1) return 5;
  return EFI_SUCCESS;
}
"""

HARNESS_MAIN = r"""
int main(void)
{
  EFI_STATUS rc = SetupSecureBoot();
  printf("rc=%ld enroll=%d create=%d register=%d signal=%d arg_ok=%d\n",
         rc, n_enroll, n_create, n_register, n_signal, arg_ok);
  return 0;
}
"""


def compile_and_run(cc, tmp, tag, func_lines, macro, fail_stage=0):
    src = Path(tmp) / f"{tag}.c"
    exe = Path(tmp) / f"{tag}.exe"
    src.write_text(HARNESS_PRELUDE + "\n".join(func_lines) + "\n" +
                   HARNESS_MAIN)
    cmd = [cc, "-std=c11", "-Wall", "-Wextra", "-Werror",
           f"-DFAIL_STAGE={fail_stage}"]
    if macro is not None:
        cmd.append(f"-DENABLE_SECUREBOOT={macro}")
    cmd += [str(src), "-o", str(exe)]
    build = subprocess.run(cmd, capture_output=True, text=True)
    if build.returncode != 0:
        return None, build.stderr.strip()
    run = subprocess.run([str(exe)], capture_output=True, text=True)
    if run.returncode != 0:
        return None, f"exit {run.returncode}: {run.stderr.strip()}"
    out = dict(kv.split("=") for kv in run.stdout.split())
    return {k: int(v) for k, v in out.items()}, ""


def preprocess_tokens(cc, tmp, tag, func_lines, macro):
    src = Path(tmp) / f"{tag}.c"
    src.write_text(HARNESS_PRELUDE + "\n".join(func_lines) + "\n")
    cmd = [cc, "-E", "-P"]
    if macro is not None:
        cmd.append(f"-DENABLE_SECUREBOOT={macro}")
    cmd.append(str(src))
    out = subprocess.run(cmd, capture_output=True, text=True)
    if out.returncode != 0:
        raise ValueError(out.stderr.strip())
    # Keep only the SetupSecureBoot body: from its signature to EOF.
    text = out.stdout
    pos = text.rfind("SetupSecureBoot")
    return re.findall(r"[A-Za-z_][A-Za-z0-9_]*|\d+|[^\sA-Za-z0-9_]",
                      text[pos:])


def run_checks(paths, cc):
    res = Results()
    for label, p in paths.items():
        if not Path(p).is_file():
            res.check(f"input-{label}-present", False, f"missing: {p}")
    if res.failed:
        return res, True  # incomplete

    src_bytes = Path(paths["source"]).read_bytes()
    src_text = src_bytes.decode("ascii")
    lines = src_text.split("\r\n")
    if lines and lines[-1] == "":
        lines = lines[:-1]
    header = Path(paths["header"]).read_text()
    bootmgr = Path(paths["bootmgr"]).read_text()
    dsc = Path(paths["dsc"]).read_text()
    draft = Path(paths["draft"]).read_text()

    # --- Baseline identity -------------------------------------------
    res.check("baseline-sha256",
              hashlib.sha256(src_bytes).hexdigest() == BASELINE_SHA256)
    res.check("baseline-size-lines",
              len(src_bytes) == 9573 and len(lines) == 334,
              f"{len(src_bytes)} B / {len(lines)} lines")
    res.check("baseline-crlf-only",
              src_bytes.count(b"\r\n") == src_bytes.count(b"\n") == 334)

    # --- Call chain / gate order (source text) -----------------------
    res.check("paths-exact",
              r'L"\\EFI\\Microsoft\\Boot\\bootmgfw.efi"' in header and
              r'L"\\EFI\\Microsoft\\Boot\\SiPolicy.p7b"' in header)
    res.check("bootmgr-single-caller",
              bootmgr.count("SetupSecureBoot ()") == 1 and
              "ASSERT_EFI_ERROR (Status);" in bootmgr)
    res.check("dsc-macro-and-library",
              dsc.count("-D ENABLE_SECUREBOOT=$(ENABLE_SECUREBOOT)") == 1
              and dsc.count("SecureBootHandlerLib|SiliciumPkg/Library/"
                            "SecureBootHandlerLib/"
                            "SecureBootHandlerLib.inf") == 1)
    for token in ("FsVolume->Delete (File)",
                  "gBS->CreateEvent", "gBS->RegisterProtocolNotify",
                  "gBS->SignalEvent", "SetSecureBootConfig (0)"):
        res.check(f"single-{token.split('(')[0].split('->')[-1]}",
                  src_text.count(token) == 1,
                  f"count={src_text.count(token)}")
    order = [src_text.index(t) for t in (
        "EFI_BOOTMGFW_FILE_PATH, EFI_FILE_MODE_READ",
        "FsVolume->Close (BootmgfwFile)",
        "EFI_SIPOLICY_FILE_PATH, EFI_FILE_MODE_READ | EFI_FILE_MODE_WRITE, 0",
        "ManageSiPolicy (FsVolume, SiPolicyFile)")]
    res.check("process-gate-order", order == sorted(order))
    order = [src_text.index(t) for t in (
        "LocateHandleBuffer (ByRegisterNotify",
        "SfsProtocol->OpenVolume",
        "ProcessFileSystem (FsVolume)",
        "FsVolume->Close (FsVolume)")]
    res.check("callback-order", order == sorted(order))
    setup_at = src_text.index("SetupSecureBoot ()")
    res.check("registration-outside-conditional-baseline",
              src_text.index("#if ENABLE_SECUREBOOT == 1", setup_at)
              < src_text.index("SetSecureBootConfig (0)")
              < src_text.index("#endif", setup_at)
              < src_text.index("gBS->CreateEvent"))

    # --- Draft diff: pure insertion against baseline -----------------
    res.check("draft-marked-unapplied-unbuilt",
              "未应用、未构建" in draft)
    try:
        diff_lines = extract_diff(draft)
        patched, added, targets, added_idx = apply_pure_insertion(lines, diff_lines)
        res.check("diff-pure-insertion-applies", True)
    except ValueError as exc:
        res.check("diff-pure-insertion-applies", False, str(exc))
        return res, False
    res.check("diff-target-single-file",
              any(DIFF_TARGET in t for t in targets) and
              sum(t.startswith("diff --git") for t in targets) == 1)
    res.check("diff-added-17-lines", added == 17, f"added={added}")
    res.check("patched-line-count", len(patched) == 351)
    # Removing the inserted lines must reproduce the baseline exactly:
    # guaranteed by construction, asserted to pin the invariant.
    res.check("patched-minus-insertions-is-baseline",
              [l for i, l in enumerate(patched) if i not in set(added_idx)]
              == lines)

    orig_func = extract_setup(lines)
    patched_func = extract_setup(patched)

    with tempfile.TemporaryDirectory() as tmp:
        # --- Preprocessor shape --------------------------------------
        try:
            tok0 = preprocess_tokens(cc, tmp, "pp-patched-0",
                                     patched_func, 0)
            res.check("patched-eq0-body-is-return-only",
                      tok0 == ["SetupSecureBoot", "(", ")", "{",
                               "return", "0", ";", "}"],
                      " ".join(tok0))
            tok_orig1 = preprocess_tokens(cc, tmp, "pp-orig-1",
                                          orig_func, 1)
            tok_pat1 = preprocess_tokens(cc, tmp, "pp-patched-1",
                                         patched_func, 1)
            res.check("patched-eq1-token-identical-to-original",
                      tok_orig1 == tok_pat1)
        except ValueError as exc:
            res.check("preprocessor-shape", False, str(exc))

        # --- Mock execution matrix ------------------------------------
        # (variant, macro, expected enroll/create/register/signal)
        matrix = []
        for macro in (0, 1, 2, None):
            on = 1 if macro == 1 else 0
            matrix.append(("orig", orig_func, macro, (on, 1, 1, 1)))
            matrix.append(("patched", patched_func, macro,
                           (on, on, on, on)))
        for variant, func, macro, expect in matrix:
            tag = f"{variant}-{'undef' if macro is None else macro}"
            out, err = compile_and_run(cc, tmp, tag, func, macro)
            got = None if out is None else (
                out["enroll"], out["create"], out["register"],
                out["signal"])
            res.check(f"mock-{tag}",
                      out is not None and out["rc"] == 0 and
                      out["arg_ok"] == 1 and got == expect,
                      err or f"got={got} expect={expect}")

        # --- Failure injection ----------------------------------------
        # Patched =0 must not depend on any of the three steps.
        for stage in (1, 2, 3):
            out, err = compile_and_run(cc, tmp, f"patched-0-fail{stage}",
                                       patched_func, 0, stage)
            res.check(f"mock-patched-0-failstage{stage}-immune",
                      out is not None and out["rc"] == 0 and
                      out["enroll"] == out["create"] ==
                      out["register"] == out["signal"] == 0,
                      err or str(out))
        # Patched =1 keeps upstream failure propagation, step by step.
        expect_fail = {1: (1, 0, 0, 0), 2: (1, 1, 0, 0),
                       3: (1, 1, 1, 0)}
        for stage, expect in expect_fail.items():
            out, err = compile_and_run(cc, tmp, f"patched-1-fail{stage}",
                                       patched_func, 1, stage)
            got = None if out is None else (
                out["enroll"], out["create"], out["register"],
                out["signal"])
            res.check(f"mock-patched-1-failstage{stage}-propagates",
                      out is not None and out["rc"] != 0 and
                      got == expect,
                      err or f"got={got} expect={expect}")
    return res, False


def self_test(paths, cc):
    """Mutation checks: the checker must be able to fail."""
    res = Results()
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        mutated = {}
        for label, p in paths.items():
            dst = tmp / Path(p).name
            shutil.copyfile(p, dst)
            mutated[label] = str(dst)

        # 1. Draft context corrupted -> diff must not apply.
        draft = Path(mutated["draft"]).read_text()
        Path(mutated["draft"]).write_text(
            draft.replace(" EFI_EVENT   CallbackEvent;",
                          " EFI_EVENT   CallbackEventX;", 1))
        r, _ = run_checks(mutated, cc)
        res.check("mutation-context-detected",
                  any(n == "diff-pure-insertion-applies" and not ok
                      for n, ok, _d in r.items))

        # 2. Draft =0 branch returns an error -> mock matrix must fail.
        shutil.copyfile(paths["draft"], mutated["draft"])
        draft = Path(mutated["draft"]).read_text()
        # Only the added #else return (last occurrence in the diff).
        idx = draft.rfind("+  return EFI_SUCCESS;")
        Path(mutated["draft"]).write_text(
            draft[:idx] + "+  return 5;" +
            draft[idx + len("+  return EFI_SUCCESS;"):])
        r, _ = run_checks(mutated, cc)
        res.check("mutation-return-value-detected",
                  any(n == "mock-patched-0" and not ok
                      for n, ok, _d in r.items))

        # 3. Source Delete removed -> baseline hash must fail.
        shutil.copyfile(paths["draft"], mutated["draft"])
        src = Path(mutated["source"]).read_bytes().replace(
            b"FsVolume->Delete (File)", b"FsVolume->Close (File)")
        Path(mutated["source"]).write_bytes(src)
        r, _ = run_checks(mutated, cc)
        res.check("mutation-source-detected",
                  any(n == "baseline-sha256" and not ok
                      for n, ok, _d in r.items))
    return res


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="SiPolicy callback draft static/synthetic check "
                    "(host-only; draft unapplied/unbuilt)")
    ap.add_argument("--source", default=str(ROOT / REL_SOURCE))
    ap.add_argument("--header", default=str(ROOT / REL_HEADER))
    ap.add_argument("--bootmgr", default=str(ROOT / REL_BOOTMGR))
    ap.add_argument("--dsc", default=str(ROOT / REL_DSC))
    ap.add_argument("--draft", default=str(ROOT / REL_DRAFT))
    ap.add_argument("--cc", default=os.environ.get("CC", "gcc"))
    ap.add_argument("--self-test", action="store_true",
                    help="also run mutation checks (checker can fail)")
    args = ap.parse_args(argv)
    paths = {k: getattr(args, k)
             for k in ("source", "header", "bootmgr", "dsc", "draft")}
    if shutil.which(args.cc) is None:
        print(f"INCOMPLETE: compiler not found: {args.cc}")
        return 3
    res, incomplete = run_checks(paths, args.cc)
    if args.self_test and not incomplete and not res.failed:
        mut = self_test(paths, args.cc)
        res.items.extend(mut.items)
    for name, ok, detail in res.items:
        print(f"{'PASS' if ok else 'FAIL'} {name}"
              + (f" {detail}" if detail and not ok else ""))
    total = len(res.items)
    passed = total - len(res.failed)
    if incomplete:
        print(f"INCOMPLETE {passed}/{total} (missing input; "
              "not a PASS)")
        return 3
    verdict = ("PASS_STATIC_SYNTHETIC_ONLY" if not res.failed
               else "FAIL")
    print(f"{verdict} {passed}/{total} "
          "(draft unapplied/unbuilt; not EDK2 build or device "
          "evidence; probe NO-GO unchanged)")
    return 0 if not res.failed else 2


if __name__ == "__main__":
    sys.exit(main())
