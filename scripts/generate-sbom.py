#!/usr/bin/env python3
"""Generate a deterministic CycloneDX 1.5 SBOM for ONYX-LINUX (host-side).

Inputs (all optional, at least one required):
  --flake-lock PATH   Nix flake.lock: each locked node -> component
  --manifest PATH     JSON list of {name, version?, license?, source?,
                      sha256? | file?} entries (file is hashed)
  --file PATH         extra artifact file to hash as a component (repeatable)

Output is sorted and timestamp-free unless --timestamp is given, so the
same inputs produce byte-identical output (CI-diff friendly).
UNVERIFIED tooling: an SBOM entry records declared inputs, it does not
prove provenance, license compliance, or build reproducibility.
"""
import argparse, hashlib, json, re, sys, tempfile
from pathlib import Path

def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def comp(name, version=None, license_=None, source=None, sha256=None, ctype="library",
         properties=None):
    if sha256 is not None and not re.fullmatch(r"[0-9a-f]{64}", sha256):
        raise ValueError(f"sha256 must be 64 lowercase hex: {name} {sha256!r}")
    c = {"type": ctype, "name": name, "bom-ref": f"{name}@{version or 'unknown'}"}
    if version: c["version"] = version
    if license_: c["licenses"] = [{"license": {"name": license_}}]
    if source: c["externalReferences"] = [{"type": "distribution", "url": source}]
    if sha256: c["hashes"] = [{"alg": "SHA-256", "content": sha256}]
    if properties:
        props = []
        for p in properties:
            if not isinstance(p, dict) or not p.get("name") or "value" not in p:
                raise ValueError(f"bad property on {name}: {p!r}")
            props.append({"name": str(p["name"]), "value": str(p["value"])})
        c["properties"] = sorted(props, key=lambda p: (p["name"], p["value"]))
    return c

def from_flake_lock(path: Path):
    data = json.loads(path.read_text())
    out = []
    for name, node in sorted(data.get("nodes", {}).items()):
        locked = node.get("locked")
        if not locked:
            continue
        rev = locked.get("rev", "")
        src = None
        if locked.get("type") == "github":
            src = f"https://github.com/{locked.get('owner')}/{locked.get('repo')}"
        out.append(comp(name, version=rev[:12] or None, source=src,
                        sha256=None))
        if locked.get("narHash"):
            out[-1]["properties"] = [{"name": "nix:narHash", "value": locked["narHash"]}]
    return out

def from_manifest(path: Path):
    entries = json.loads(path.read_text())
    if not isinstance(entries, list):
        raise ValueError("manifest must be a JSON list")
    out = []
    for e in entries:
        if not isinstance(e, dict) or not e.get("name"):
            raise ValueError(f"manifest entry missing name: {e!r}")
        digest = e.get("sha256")
        if e.get("file"):
            digest = sha256_file(Path(e["file"]))
        out.append(comp(e["name"], e.get("version"), e.get("license"),
                        e.get("source"), digest, e.get("type", "library"),
                        e.get("properties")))
    return out

def build(components, timestamp=None):
    seen, uniq = set(), []
    for c in sorted(components, key=lambda c: c["bom-ref"]):
        if c["bom-ref"] in seen:
            continue
        seen.add(c["bom-ref"]); uniq.append(c)
    doc = {"bomFormat": "CycloneDX", "specVersion": "1.5", "version": 1,
           "metadata": {"component": {"type": "operating-system",
                                      "name": "ONYX-LINUX", "bom-ref": "onyx-linux"}},
           "components": uniq}
    if timestamp:
        doc["metadata"]["timestamp"] = timestamp
    return doc

def self_test() -> int:
    checks = []
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        (td / "flake.lock").write_text(json.dumps({"nodes": {
            "root": {"inputs": {"nixpkgs": "nixpkgs"}},
            "nixpkgs": {"locked": {"type": "github", "owner": "NixOS",
                                   "repo": "nixpkgs", "rev": "b0447f79" + "0" * 32,
                                   "narHash": "sha256-fake"}}}}))
        blob = td / "blob.bin"; blob.write_bytes(b"onyx")
        (td / "manifest.json").write_text(json.dumps([
            {"name": "busybox", "version": "1.37.0", "license": "GPL-2.0-only",
             "file": str(blob)},
            {"name": "busybox", "version": "1.37.0"}]))  # duplicate ref
        comps = from_flake_lock(td / "flake.lock") + from_manifest(td / "manifest.json")
        doc = build(comps)
        names = [c["name"] for c in doc["components"]]
        checks.append(("flake node parsed, root skipped", names == ["busybox", "nixpkgs"]))
        checks.append(("duplicate bom-ref deduped", len(doc["components"]) == 2))
        bb = doc["components"][0]
        checks.append(("file hashed", bb["hashes"][0]["content"] == hashlib.sha256(b"onyx").hexdigest()))
        checks.append(("deterministic", json.dumps(build(comps), sort_keys=True)
                       == json.dumps(doc, sort_keys=True)))
        checks.append(("no timestamp by default", "timestamp" not in doc["metadata"]))
        try:
            from_manifest(td / "bad.json") if False else None
            (td / "bad.json").write_text('[{"version": "1"}]')
            from_manifest(td / "bad.json"); checks.append(("nameless entry rejected", False))
        except ValueError:
            checks.append(("nameless entry rejected", True))
        (td / "props.json").write_text(json.dumps([
            {"name": "zeta", "version": "1", "properties": [
                {"name": "onyx:note", "value": "no license read"},
                {"name": "onyx:evidence-grade", "value": "D"}]},
            {"name": "alpha", "version": "2",
             "sha256": hashlib.sha256(b"a").hexdigest()}]))
        pdoc = build(from_manifest(td / "props.json"))
        checks.append(("components sorted by bom-ref",
                       [c["name"] for c in pdoc["components"]] == ["alpha", "zeta"]))
        checks.append(("properties passthrough sorted",
                       pdoc["components"][1]["properties"] == [
                           {"name": "onyx:evidence-grade", "value": "D"},
                           {"name": "onyx:note", "value": "no license read"}]))
        checks.append(("no license invented when absent",
                       "licenses" not in pdoc["components"][1]))
        for label, payload in [
                ("bad sha256 rejected",
                 [{"name": "x", "sha256": "deadbeef"}]),
                ("uppercase sha256 rejected",
                 [{"name": "x", "sha256": "A" * 64}]),
                ("bad property rejected",
                 [{"name": "x", "properties": [{"value": "v"}]}])]:
            (td / "bad2.json").write_text(json.dumps(payload))
            try:
                from_manifest(td / "bad2.json"); checks.append((label, False))
            except ValueError:
                checks.append((label, True))
        (td / "bad3.json").write_text('{"name": "x"}')
        try:
            from_manifest(td / "bad3.json")
            checks.append(("non-list manifest rejected", False))
        except ValueError:
            checks.append(("non-list manifest rejected", True))
    for name, ok in checks:
        print(f"{'PASS' if ok else 'FAIL'} {name}")
    passed = sum(ok for _, ok in checks)
    print(f"{passed}/{len(checks)} PASS")
    return 0 if passed == len(checks) else 1

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--flake-lock"); ap.add_argument("--manifest")
    ap.add_argument("--file", action="append", default=[])
    ap.add_argument("--timestamp"); ap.add_argument("--output", "-o")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    comps = []
    if a.flake_lock: comps += from_flake_lock(Path(a.flake_lock))
    if a.manifest: comps += from_manifest(Path(a.manifest))
    for f in a.file:
        p = Path(f)
        comps.append(comp(p.name, sha256=sha256_file(p), ctype="file"))
    if not comps:
        ap.error("no inputs: give --flake-lock, --manifest or --file")
    text = json.dumps(build(comps, a.timestamp), indent=2, sort_keys=True) + "\n"
    if a.output:
        Path(a.output).write_text(text)
        print(f"wrote {a.output}: {len(comps)} components")
    else:
        sys.stdout.write(text)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
