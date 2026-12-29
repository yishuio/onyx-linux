#!/usr/bin/env python3
"""Static audit for ONYX mainline DTS drafts (host-side only).

This is deliberately NOT a dtc replacement and does not validate bindings,
drivers, register values, or bootability.  It checks the small DTS subset used
by the three draft files: comment/string-aware brace structure, labels and
references, include targets, explicit status/TODO counts, sibling/unit-address
collisions, unit-address vs first reg cell, zero-size reg placeholders, the
stdout-path alias, and panel timing arithmetic/document consistency.

Exit status: 0 = no ERROR findings (WARN/INFO may exist), 1 = ERROR,
2 = usage/input error.  Use --strict to make WARN fail as well.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
from dataclasses import asdict, dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAINLINE = ROOT / "docs" / "kernel" / "mainline"
DEFAULT_FILES = [
    MAINLINE / "sm8735.dtsi",
    MAINLINE / "xiaomi-onyx.dts",
    MAINLINE / "onyx-panel-touch-draft.dtsi",
]

LABEL_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_-]*")
REF_RE = re.compile(r"&([A-Za-z_][A-Za-z0-9_-]*)")
INCLUDE_RE = re.compile(r'^\s*#include\s+"([^"]+)"', re.M)
DTS_V1_RE = re.compile(r"/dts-v1/\s*;")


@dataclass
class Finding:
    level: str  # ERROR, WARN, INFO
    code: str
    file: str
    line: int | None
    message: str


@dataclass
class Node:
    name: str
    path: str
    file: str
    line: int
    label: str | None = None
    parent_path: str = ""
    properties: dict[str, str] = field(default_factory=dict)
    children: list["Node"] = field(default_factory=list)


@dataclass
class FileAudit:
    path: str
    lines: int
    todo_occurrences: int
    todo_lines: int
    nodes: int
    amendments: int
    explicit_disabled: int
    labels: list[str]
    references: list[str]
    includes: list[str]
    dts_v1_lines: list[int]


def strip_comments(text: str) -> str:
    """Remove C/C++ comments while preserving strings and line numbers."""
    out: list[str] = []
    i = 0
    state = "code"  # code, string, line_comment, block_comment
    while i < len(text):
        ch = text[i]
        nxt = text[i + 1] if i + 1 < len(text) else ""
        if state == "code":
            if ch == '"':
                state = "string"
                out.append(ch)
            elif ch == "/" and nxt == "*":
                state = "block_comment"
                out.extend("  ")
                i += 1
            elif ch == "/" and nxt == "/":
                state = "line_comment"
                out.extend("  ")
                i += 1
            else:
                out.append(ch)
        elif state == "string":
            out.append(ch)
            if ch == "\\" and nxt:
                out.append(nxt)
                i += 1
            elif ch == '"':
                state = "code"
        elif state == "line_comment":
            out.append("\n" if ch == "\n" else " ")
            if ch == "\n":
                state = "code"
        elif state == "block_comment":
            if ch == "*" and nxt == "/":
                out.extend("  ")
                i += 1
                state = "code"
            else:
                out.append("\n" if ch == "\n" else " ")
        i += 1
    return "".join(out)


def blank_strings(text: str) -> str:
    """Blank string contents (keeping quotes/newlines) for reference scans."""
    return re.sub(
        r'"(?:\\.|[^"\\])*"',
        lambda m: '"' + "".join("\n" if c == "\n" else " " for c in m.group(0)[1:-1]) + '"',
        text,
        flags=re.S,
    )


class Parser:
    """Recursive parser for the DTS subset used by these drafts."""

    def __init__(self, text: str, filename: str):
        self.text = text
        self.filename = filename
        self.pos = 0
        self.nodes: list[Node] = []
        self.amendments: list[tuple[str, int]] = []
        self.findings: list[Finding] = []

    def line_at(self, pos: int | None = None) -> int:
        return self.text.count("\n", 0, self.pos if pos is None else pos) + 1

    def error(self, message: str, pos: int | None = None) -> None:
        self.findings.append(
            Finding("ERROR", "parse", self.filename, self.line_at(pos), message)
        )

    def skip_ws_and_directives(self) -> None:
        while True:
            while self.pos < len(self.text) and self.text[self.pos].isspace():
                self.pos += 1
            # Preprocessor include lines are recorded separately.
            if self.text.startswith("#include", self.pos):
                nl = self.text.find("\n", self.pos)
                self.pos = len(self.text) if nl < 0 else nl + 1
                continue
            m = DTS_V1_RE.match(self.text, self.pos)
            if m:
                self.pos = m.end()
                continue
            break

    def peek(self) -> str:
        self.skip_ws_and_directives()
        return self.text[self.pos] if self.pos < len(self.text) else ""

    def parse(self) -> None:
        self.parse_items(parent=None, top_level=True)
        self.skip_ws_and_directives()
        if self.pos < len(self.text):
            self.error(f"unexpected trailing text: {self.text[self.pos:self.pos+40]!r}")

    def parse_items(self, parent: Node | None, top_level: bool = False) -> None:
        while True:
            self.skip_ws_and_directives()
            if self.pos >= len(self.text):
                if not top_level:
                    self.error("unexpected EOF: missing closing '}'")
                return
            if self.text[self.pos] == "}":
                if top_level:
                    self.error("unmatched closing '}'")
                    self.pos += 1
                    continue
                return
            self.parse_item(parent)

    def read_name(self) -> tuple[str, int]:
        start = self.pos
        # Node/property names in these drafts: letters, digits, - _ # , . @
        while self.pos < len(self.text) and (
            self.text[self.pos].isalnum() or self.text[self.pos] in "-_#,.@"
        ):
            self.pos += 1
        return self.text[start:self.pos], start

    def parse_item(self, parent: Node | None) -> None:
        self.skip_ws_and_directives()
        start = self.pos
        if start >= len(self.text):
            return

        # Amendment: &label { ... };
        if self.text[self.pos] == "&":
            m = REF_RE.match(self.text, self.pos)
            if not m:
                self.error("malformed label reference")
                self.pos += 1
                return
            label = m.group(1)
            self.pos = m.end()
            self.skip_ws_and_directives()
            if self.peek() != "{":
                self.error(f"amendment &{label} is not followed by '{{'")
                return
            self.amendments.append((label, self.line_at(start)))
            pseudo = Node(
                name=f"&{label}",
                path=(parent.path if parent else "") + f"/&{label}",
                file=self.filename,
                line=self.line_at(start),
                parent_path=parent.path if parent else "",
            )
            self.nodes.append(pseudo)
            self.pos += 1  # {
            self.parse_items(pseudo)
            self.expect_close_and_semicolon(f"&{label}")
            return

        # Root node: / { ... };
        if self.text[self.pos] == "/":
            self.pos += 1
            self.skip_ws_and_directives()
            if self.peek() != "{":
                self.error("root '/' is not followed by '{'")
                return
            node = Node("/", "/", self.filename, self.line_at(start),
                        parent_path=parent.path if parent else "")
            self.register(node, parent)
            self.pos += 1
            self.parse_items(node)
            self.expect_close_and_semicolon("/")
            return

        first, first_pos = self.read_name()
        if not first:
            self.error(f"unexpected character {self.text[self.pos]!r}")
            self.pos += 1
            return

        label: str | None = None
        name = first
        self.skip_ws_and_directives()
        if self.pos < len(self.text) and self.text[self.pos] == ":":
            if not LABEL_RE.fullmatch(first):
                self.error(f"invalid label {first!r}", first_pos)
            label = first
            self.pos += 1
            self.skip_ws_and_directives()
            name, _ = self.read_name()
            if not name:
                self.error(f"label {label}: is not followed by a node name")
                return
            self.skip_ws_and_directives()

        if self.pos < len(self.text) and self.text[self.pos] == "{":
            parent_path = parent.path if parent else ""
            path = ("" if parent_path == "/" else parent_path) + "/" + name
            if parent is None and name != "/":
                path = "/" + name
            node = Node(name, path, self.filename, self.line_at(start),
                        label=label, parent_path=parent_path)
            self.register(node, parent)
            self.pos += 1
            self.parse_items(node)
            self.expect_close_and_semicolon(name)
            return

        # Otherwise: property.  A label before a property is not used in
        # these drafts; flag it rather than silently accepting it.
        if label is not None:
            self.error(f"label {label}: precedes property {name!r}, not a node")
        value = self.read_property_value(name)
        if parent is not None:
            if name in parent.properties:
                self.findings.append(Finding(
                    "WARN", "duplicate-property", self.filename,
                    self.line_at(start),
                    f"{parent.path}: property {name!r} repeated in one node body",
                ))
            parent.properties[name] = value
        elif name:
            self.error(f"property {name!r} outside any node", start)

    def register(self, node: Node, parent: Node | None) -> None:
        self.nodes.append(node)
        if parent is not None:
            parent.children.append(node)

    def expect_close_and_semicolon(self, what: str) -> None:
        self.skip_ws_and_directives()
        if self.pos < len(self.text) and self.text[self.pos] == "}":
            self.pos += 1
        else:
            self.error(f"missing closing '}}' for {what}")
            return
        self.skip_ws_and_directives()
        if self.pos < len(self.text) and self.text[self.pos] == ";":
            self.pos += 1
        else:
            self.error(f"missing ';' after closing '}}' for {what}")

    def read_property_value(self, name: str) -> str:
        self.skip_ws_and_directives()
        if self.pos < len(self.text) and self.text[self.pos] == ";":
            self.pos += 1
            return ""
        if self.pos >= len(self.text) or self.text[self.pos] != "=":
            self.error(f"property {name!r} has neither '=' nor ';'")
            # Resynchronise at the next semicolon/brace.
            while self.pos < len(self.text) and self.text[self.pos] not in ";}":
                self.pos += 1
            if self.pos < len(self.text) and self.text[self.pos] == ";":
                self.pos += 1
            return ""
        self.pos += 1  # =
        start = self.pos
        depth = {"<": 0, "[": 0, "(": 0}
        pairs = {">": "<", "]": "[", ")": "("}
        in_string = False
        while self.pos < len(self.text):
            ch = self.text[self.pos]
            if in_string:
                if ch == "\\":
                    self.pos += 1
                elif ch == '"':
                    in_string = False
            elif ch == '"':
                in_string = True
            elif ch in depth:
                depth[ch] += 1
            elif ch in pairs:
                depth[pairs[ch]] -= 1
            elif ch == ";" and all(v == 0 for v in depth.values()):
                value = self.text[start:self.pos].strip()
                self.pos += 1
                return value
            elif ch == "}" and all(v == 0 for v in depth.values()):
                self.error(f"property {name!r} is missing terminating ';'")
                return self.text[start:self.pos].strip()
            self.pos += 1
        self.error(f"property {name!r} reaches EOF without ';'")
        return self.text[start:self.pos].strip()


def cells(value: str) -> list[int] | None:
    """Parse a simple <int int ...> cell list; None if not that shape."""
    m = re.fullmatch(r"<([^<>]*)>", value.strip(), flags=re.S)
    if not m:
        return None
    out: list[int] = []
    for tok in m.group(1).split():
        if re.fullmatch(r"0[xX][0-9a-fA-F]+", tok):
            out.append(int(tok, 16))
        elif re.fullmatch(r"[0-9]+", tok):
            out.append(int(tok, 10))
        else:
            return None
    return out


def first_string(value: str) -> str | None:
    m = re.search(r'"((?:\\.|[^"\\])*)"', value)
    return m.group(1) if m else None


def audit_files(paths: list[Path]) -> tuple[list[FileAudit], list[Node], list[Finding]]:
    findings: list[Finding] = []
    audits: list[FileAudit] = []
    all_nodes: list[Node] = []

    for path in paths:
        try:
            raw = path.read_text(encoding="utf-8")
        except OSError as exc:
            findings.append(Finding("ERROR", "read", str(path), None, str(exc)))
            continue
        stripped = strip_comments(raw)
        parser = Parser(stripped, str(path))
        parser.parse()
        findings.extend(parser.findings)
        all_nodes.extend(parser.nodes)

        labels = [n.label for n in parser.nodes if n.label]
        refs = REF_RE.findall(blank_strings(stripped))
        includes = INCLUDE_RE.findall(raw)
        for inc in includes:
            if not (path.parent / inc).is_file():
                findings.append(Finding(
                    "ERROR", "include", str(path), None,
                    f'#include "{inc}" does not resolve relative to {path.parent}',
                ))
        disabled = sum(
            1 for n in parser.nodes
            if first_string(n.properties.get("status", "")) == "disabled"
        )
        audits.append(FileAudit(
            path=str(path),
            lines=raw.count("\n") + (0 if raw.endswith("\n") or not raw else 1),
            todo_occurrences=raw.count("TODO"),
            todo_lines=sum(1 for line in raw.splitlines() if "TODO" in line),
            nodes=sum(1 for n in parser.nodes if not n.name.startswith("&")),
            amendments=len(parser.amendments),
            explicit_disabled=disabled,
            labels=labels,
            references=refs,
            includes=includes,
            dts_v1_lines=[raw.count("\n", 0, m.start()) + 1
                          for m in DTS_V1_RE.finditer(stripped)],
        ))

    # Duplicate labels across the combined hypothetical tree.
    seen: dict[str, Node] = {}
    for node in all_nodes:
        if node.label:
            if node.label in seen:
                findings.append(Finding(
                    "ERROR", "duplicate-label", node.file, node.line,
                    f"label {node.label!r} also defined at "
                    f"{seen[node.label].file}:{seen[node.label].line}",
                ))
            else:
                seen[node.label] = node

    # Undefined references (combined set).  &dsi0 is an intentional
    # placeholder in the panel draft, so this is WARN, not ERROR.
    for audit in audits:
        for ref in sorted(set(audit.references)):
            if ref not in seen:
                findings.append(Finding(
                    "WARN", "undefined-reference", audit.path, None,
                    f"&{ref} is referenced but no node defines that label "
                    f"in the audited file set",
                ))

    referenced = {ref for a in audits for ref in a.references}
    for label, node in sorted(seen.items()):
        if label not in referenced:
            findings.append(Finding(
                "INFO", "unused-label", node.file, node.line,
                f"label {label!r} ({node.path}) is defined but never "
                f"referenced in the audited file set (future consumer TBD)",
            ))

    # /dts-v1/ in an included .dtsi duplicates the including .dts header.
    included = {inc for a in audits for inc in a.includes}
    for audit in audits:
        if Path(audit.path).name in included and audit.dts_v1_lines:
            findings.append(Finding(
                "WARN", "dts-v1-in-include", audit.path, audit.dts_v1_lines[0],
                "/dts-v1/; appears in a file that another audited file "
                "#includes; dtc normally expects it once at the top of the "
                "translation unit (unverified here: no dtc on this host)",
            ))

    findings.extend(structural_checks(all_nodes))
    findings.extend(alias_and_timing_checks(all_nodes, paths))
    return audits, all_nodes, findings


def structural_checks(nodes: list[Node]) -> list[Finding]:
    findings: list[Finding] = []
    by_path: dict[str, Node] = {}
    for node in nodes:
        by_path.setdefault(node.path, node)

    # Sibling collisions + unit-address checks.  Same-path nodes in
    # *different* files are normal DTS merge semantics (board root/chosen
    # merging into the SoC skeleton), so only flag repeats within one file.
    siblings: dict[tuple[str, str], list[Node]] = {}
    for node in nodes:
        if node.name.startswith("&"):
            continue
        siblings.setdefault((node.file, node.parent_path), []).append(node)
    for (_file, parent_path), kids in siblings.items():
        names: dict[str, Node] = {}
        units: dict[str, Node] = {}
        for kid in kids:
            if kid.name in names:
                findings.append(Finding(
                    "WARN", "duplicate-sibling", kid.file, kid.line,
                    f"sibling node name {kid.name!r} repeats under "
                    f"{parent_path or '/'} (first at line {names[kid.name].line}); "
                    f"in one translation unit dtc merges same-path nodes",
                ))
            else:
                names[kid.name] = kid
            if "@" in kid.name:
                unit = kid.name.rsplit("@", 1)[1].lower()
                if unit in units:
                    findings.append(Finding(
                        "WARN", "duplicate-unit-address", kid.file, kid.line,
                        f"unit address @{unit} repeats under {parent_path or '/'} "
                        f"({units[unit].name} line {units[unit].line} and "
                        f"{kid.name}); placeholder collision, not a real map",
                    ))
                else:
                    units[unit] = kid

    for node in nodes:
        if node.name.startswith("&") or "@" not in node.name:
            continue
        unit_s = node.name.rsplit("@", 1)[1]
        try:
            unit = int(unit_s, 16)
        except ValueError:
            findings.append(Finding(
                "WARN", "unit-address", node.file, node.line,
                f"{node.path}: unit address @{unit_s} is not hexadecimal",
            ))
            continue
        reg = cells(node.properties.get("reg", ""))
        if reg is None:
            continue
        parent = by_path.get(node.parent_path)
        addr_cells = 2
        size_cells = 1
        if parent is not None:
            ac = cells(parent.properties.get("#address-cells", ""))
            sc = cells(parent.properties.get("#size-cells", ""))
            if ac:
                addr_cells = ac[0]
            if sc:
                size_cells = sc[0]
        if len(reg) < addr_cells:
            findings.append(Finding(
                "WARN", "reg-cells", node.file, node.line,
                f"{node.path}: reg has {len(reg)} cells, fewer than parent "
                f"#address-cells={addr_cells}",
            ))
            continue
        addr = 0
        for c in reg[:addr_cells]:
            addr = (addr << 32) | c
        if addr != unit:
            findings.append(Finding(
                "WARN", "unit-vs-reg", node.file, node.line,
                f"{node.path}: unit address 0x{unit:x} != first reg address "
                f"0x{addr:x} (dtc unit_address_vs_reg class)",
            ))
        if size_cells and len(reg) >= addr_cells + size_cells:
            size = 0
            for c in reg[addr_cells:addr_cells + size_cells]:
                size = (size << 32) | c
            if size == 0:
                findings.append(Finding(
                    "INFO", "zero-size-reg", node.file, node.line,
                    f"{node.path}: reg size is 0 (placeholder; must be filled "
                    f"from M0 FDT before any enablement)",
                ))
    return findings


def alias_and_timing_checks(nodes: list[Node], paths: list[Path]) -> list[Finding]:
    findings: list[Finding] = []
    aliases: set[str] = set()
    stdout_path: tuple[str, Node] | None = None
    for node in nodes:
        if node.name == "aliases":
            aliases.update(node.properties.keys())
        if node.name == "chosen" and "stdout-path" in node.properties:
            val = first_string(node.properties["stdout-path"])
            if val:
                stdout_path = (val, node)
    if stdout_path:
        val, node = stdout_path
        alias = val.split(":", 1)[0]
        if alias not in aliases:
            findings.append(Finding(
                "WARN", "stdout-alias", node.file, node.line,
                f'chosen/stdout-path references alias {alias!r} but the '
                f"aliases node defines {sorted(aliases) or 'nothing'}",
            ))

    # Panel timing arithmetic + companion-doc clock consistency.
    clocks: set[int] = set()
    for node in nodes:
        if not node.name.startswith("timing-"):
            continue
        def prop(name: str) -> int | None:
            v = cells(node.properties.get(name, ""))
            return v[0] if v else None
        vals = {k: prop(k) for k in (
            "clock-frequency", "hactive", "hfront-porch", "hback-porch",
            "hsync-len", "vactive", "vfront-porch", "vback-porch", "vsync-len")}
        if any(v is None for v in vals.values()):
            findings.append(Finding(
                "WARN", "timing-incomplete", node.file, node.line,
                f"{node.path}: missing timing properties "
                f"{[k for k, v in vals.items() if v is None]}",
            ))
            continue
        htotal = vals["hactive"] + vals["hfront-porch"] + vals["hback-porch"] + vals["hsync-len"]
        vtotal = vals["vactive"] + vals["vfront-porch"] + vals["vback-porch"] + vals["vsync-len"]
        clocks.add(vals["clock-frequency"])
        if vals["clock-frequency"] % (htotal * vtotal) != 0:
            findings.append(Finding(
                "WARN", "timing-clock", node.file, node.line,
                f"{node.path}: clock {vals['clock-frequency']} is not an "
                f"integer multiple of frame total {htotal}x{vtotal}",
            ))
        else:
            findings.append(Finding(
                "INFO", "timing-clock", node.file, node.line,
                f"{node.path}: {htotal}x{vtotal} totals, clock "
                f"{vals['clock-frequency']} = {vals['clock-frequency'] // (htotal * vtotal)} Hz exactly",
            ))
    for path in paths:
        doc = path.parent / "ONYX_PANEL_TOUCH_DRAFT.md"
        if path.name == "onyx-panel-touch-draft.dtsi" and doc.is_file() and clocks:
            for m in re.finditer(r"clock-frequency\s*=\s*<([0-9]+)>",
                                 doc.read_text(encoding="utf-8")):
                doc_clock = int(m.group(1))
                if doc_clock not in clocks:
                    findings.append(Finding(
                        "WARN", "doc-clock-mismatch", str(doc), None,
                        f"companion doc states clock-frequency <{doc_clock}> "
                        f"but the .dtsi timings use {sorted(clocks)}",
                    ))
    return findings


def self_test() -> int:
    """Synthetic checks: parser accepts a good tree, flags known defects."""
    good = """
/dts-v1/;
/ {
    #address-cells = <1>; #size-cells = <1>;
    aliases { serial0 = &uart; };
    chosen { stdout-path = "serial0:115200n8"; };
    soc {
        #address-cells = <1>; #size-cells = <1>;
        uart: serial@1000 { reg = <0x1000 0x100>; status = "disabled"; };
    };
};
"""
    bad = """
/ {
    #address-cells = <1>; #size-cells = <1>;
    a: node@0 { reg = <0x0 0x0>; status = "disabled"; };
    b: other@0 { reg = <0x0 0x0>; };
    c: panel@1 { reg = <0>; };
};
&missing { status = "disabled"; };
"""
    with tempfile.TemporaryDirectory() as td:
        gp, bp = Path(td) / "good.dts", Path(td) / "bad.dtsi"
        gp.write_text(good)
        bp.write_text(bad)
        _, _, good_findings = audit_files([gp])
        _, _, bad_findings = audit_files([bp])
    good_errors = [f for f in good_findings if f.level == "ERROR"]
    bad_codes = {f.code for f in bad_findings}
    expected = {"undefined-reference", "duplicate-unit-address", "unit-vs-reg"}
    ok = not good_errors and expected <= bad_codes
    print(f"self-test: good_errors={len(good_errors)} "
          f"bad_codes={sorted(bad_codes)} -> {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("files", nargs="*", type=Path,
                    help="DTS files (default: the three ONYX mainline drafts)")
    ap.add_argument("--json", action="store_true", help="emit JSON")
    ap.add_argument("--strict", action="store_true", help="WARN also fails")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args(argv)
    if args.self_test:
        return self_test()
    paths = args.files or DEFAULT_FILES
    audits, _nodes, findings = audit_files(paths)
    errors = sum(1 for f in findings if f.level == "ERROR")
    warns = sum(1 for f in findings if f.level == "WARN")
    if args.json:
        print(json.dumps({
            "files": [asdict(a) for a in audits],
            "findings": [asdict(f) for f in findings],
            "summary": {"errors": errors, "warnings": warns,
                        "info": sum(1 for f in findings if f.level == "INFO")},
        }, indent=2, ensure_ascii=False))
    else:
        for a in audits:
            print(f"{a.path}: lines={a.lines} nodes={a.nodes} "
                  f"amendments={a.amendments} disabled={a.explicit_disabled} "
                  f"TODO={a.todo_occurrences} ({a.todo_lines} lines) "
                  f"labels={len(a.labels)} refs={len(a.references)} "
                  f"includes={a.includes} dts-v1@{a.dts_v1_lines}")
        for f in findings:
            loc = f"{f.file}:{f.line}" if f.line else f.file
            print(f"{f.level} [{f.code}] {loc}: {f.message}")
        print(f"summary: {errors} ERROR, {warns} WARN, "
              f"{sum(1 for f in findings if f.level == 'INFO')} INFO")
    if errors or (args.strict and warns):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
