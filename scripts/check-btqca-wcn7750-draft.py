#!/usr/bin/env python3
"""Static checker for the LL/NL btqca WCN7750/orn scheme-C draft.

Host-side only. Verifies: ACK baseline really lacks orn/WCN7750, the
draft diff adds the enum/templates/compatible exactly as registered,
rom_ver derivation maps the inferred orne ROM 0x0100 to suffix 10,
the NL eight-rail vreg table matches the LR downstream-DT audit,
and the load_uA TODO cannot silently disappear.
Never applies the patch, never touches a device.
"""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
ACK = ROOT / "research/ack-kmi/kernel-common"
DRAFT = ROOT / "patches-draft/btqca-wcn7750-orn.md"


def rom_ver(rom_raw: int) -> int:
    # btqca.c qca_uart_setup, non-WCN3988 branch:
    # rom_ver = ((soc_ver & 0xf00) >> 4) | (soc_ver & 0xf)
    return ((rom_raw & 0xF00) >> 4) | (rom_raw & 0xF)


def check(baseline: dict, draft: str) -> list:
    fails = []
    def need(cond, msg):
        if not cond:
            fails.append(msg)
    # 1. Baseline gap is real (KU finding), not already fixed upstream.
    need("ornbtfw" not in baseline["btqca.c"], "baseline btqca.c already has orn")
    need("QCA_WCN7750" not in baseline["btqca.h"], "baseline enum already has WCN7750")
    need("wcn7750-bt" not in baseline["hci_qca.c"], "baseline OF table already has wcn7750")
    need("qca/hmtbtfw%02x.tlv" in baseline["btqca.c"], "baseline hmt template missing")
    # 2. Draft diff additions.
    added = "\n".join(l[1:] for l in draft.splitlines() if l.startswith("+")
                      and not l.startswith("+++"))
    for token in ["QCA_WCN7750,", '"qca/ornbtfw%02x.tlv"',
                  '"qca/ornnv%02x.bin"', '"qcom,wcn7750-bt"',
                  "qca_soc_data_wcn7750", 'soc_name = "wcn7750"',
                  "- qcom,wcn7750-bt"]:
        need(token in added, f"draft missing addition: {token}")
    # 3. No scheme-A disguise, no hmt content reuse.
    need("hmtbtfw10" not in draft and "hmtnv10" not in draft,
         "draft must not use hmt*10 link names (scheme A)")
    need("ornbtfw%02x.mbn" not in draft,
         "draft must use .tlv path, not the unexplained .mbn")
    # 4. Enum appended after WCN7850 (existing values 0..10 unchanged).
    need(re.search(r"\+\s*QCA_WCN7750,", draft) is not None
         and draft.index("QCA_WCN7850,") < draft.index("+	QCA_WCN7750,"),
         "QCA_WCN7750 must be appended after QCA_WCN7850")
    # 5. Branch coverage counts in added lines.
    need(added.count("case QCA_WCN7750:") == 14,
         f"expected 14 added case labels, got {added.count('case QCA_WCN7750:')}")
    # 6. rom_ver math: inferred orne ROM 0x0100 -> suffix 10 (KU inference).
    need(rom_ver(0x0100) == 0x10, "rom_ver(0x0100) != 0x10")
    need("qca/ornbtfw%02x.tlv" % rom_ver(0x0100) == "qca/ornbtfw10.tlv",
         "patch name derivation mismatch")
    need("qca/ornnv%02x.bin" % rom_ver(0x0100) == "qca/ornnv10.bin",
         "NVM name derivation mismatch")
    # 7. NL vreg table: exactly the eight LR-measured rails, load TODO.
    rails = ["vddio", "vddaon", "vddrfacmn", "vdddig", "vddrfa0p8",
             "vddrfa1", "vddrfa2", "vddipa2p2"]
    for r in rails:
        need(f'{{ "{r}", 0 }}' in added, f"vreg rail missing: {r}")
        need(f"- {r}-supply" in added, f"binding required missing: {r}-supply")
    need(".num_vregs = 8" in added, "num_vregs must be 8")
    need("TODO(onyx/NL)" in added,
         "load_uA TODO missing; downstream 0 is not an upstream vote")
    for bad in ['"vddasd"', '"vddbtcxmx"', '"vddrfa1p7"', '"vddrfa1p2"',
                '"vddrfa1p9"', '"vddrfa2p2"']:
        need(bad not in added, f"foreign rail copied into table: {bad}")
    for prop in ["vddrfa1-supply:", "vddrfa2-supply:", "vddipa2p2-supply:"]:
        need(prop in added, f"binding property missing: {prop}")
    return fails


def main() -> int:
    baseline = {n: (ACK / "drivers/bluetooth" / n).read_text()
                for n in ("btqca.c", "btqca.h", "hci_qca.c")}
    draft = DRAFT.read_text()
    if "--self-test" in sys.argv:
        cases = []
        cases.append(("clean", baseline, draft, True))
        cases.append(("baseline-fixed", {**baseline,
                      "btqca.c": baseline["btqca.c"] + "ornbtfw"}, draft, False))
        cases.append(("scheme-A", baseline, draft + "\nhmtbtfw10.tlv\n", False))
        cases.append(("mbn", baseline,
                      draft.replace("ornbtfw%02x.tlv", "ornbtfw%02x.mbn"), False))
        cases.append(("todo-dropped", baseline,
                      draft.replace("TODO(onyx/NL)", "DONE"), False))
        cases.append(("rail-dropped", baseline,
                      draft.replace('+\t\t{ "vddipa2p2", 0 },\n', ""), False))
        cases.append(("asd-copied", baseline,
                      draft.replace('{ "vddipa2p2", 0 }',
                                    '{ "vddasd", 200 }'), False))
        cases.append(("load-invented", baseline,
                      draft.replace('{ "vddio", 0 }',
                                    '{ "vddio", 5000 }'), False))
        cases.append(("case-dropped", baseline,
                      draft.replace("+	case QCA_WCN7750:\n", "", 1), False))
        ok = True
        for name, base, dr, want_pass in cases:
            got_pass = not check(base, dr)
            status = "PASS" if got_pass == want_pass else "FAIL"
            ok &= got_pass == want_pass
            print(f"self-test {name}: {status}")
        print("SELF-TEST", "PASS" if ok else "FAIL")
        return 0 if ok else 1
    fails = check(baseline, draft)
    for f in fails:
        print("FAIL:", f)
    print("PASS_STATIC_ONLY" if not fails else f"{len(fails)} FAIL")
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
