#!/usr/bin/env python3
"""Read-only offline parser for onyx dtbo.img panel/touch parameters.

Usage: parse-dtbo-panel-touch.py <dtbo.img>
Prints a JSON summary. Does not write files, contact a device, or emit
proprietary DCS command payloads (only lengths + SHA256 of command blobs).
Standard library only (host has no dtc).
"""
import hashlib
import json
import struct
import sys


def parse_fdt(data):
    magic, total, off_struct, off_strings, _rsv, ver, _compat, _cpu, size_strings, size_struct = struct.unpack_from(">10I", data, 0)
    if magic != 0xD00DFEED:
        raise ValueError(f"bad FDT magic {magic:#x}")
    strings = data[off_strings:off_strings + size_strings]

    def string(off):
        end = strings.find(b"\x00", off)
        return strings[off:end].decode("utf-8", "replace")

    nodes, stack, pos, end = [], [], off_struct, off_struct + size_struct
    while pos < end:
        token, = struct.unpack_from(">I", data, pos)
        pos += 4
        if token == 1:
            e = data.find(b"\x00", pos)
            name = data[pos:e].decode("utf-8", "replace")
            pos = (e + 4) & ~3
            path = "/" + "/".join(x for x in stack + [name] if x)
            nodes.append({"path": path if path != "/" else "/", "props": {}})
            stack.append(name)
        elif token == 2:
            if stack:
                stack.pop()
        elif token == 3:
            length, nameoff = struct.unpack_from(">II", data, pos)
            pos += 8
            nodes[-1]["props"][string(nameoff)] = data[pos:pos + length]
            pos += (length + 3) & ~3
        elif token == 9:
            break
        elif token != 4:
            raise ValueError(f"bad token {token} at {pos}")
    return total, nodes


def cells(v):
    return list(struct.unpack(">%dI" % (len(v) // 4), v)) if v and len(v) % 4 == 0 else None


def text(v):
    return v.rstrip(b"\x00").decode("utf-8", "replace") if v else None


def main():
    data = open(sys.argv[1], "rb").read()
    magic, total, hdr, esz, cnt, eoff, page, ver = struct.unpack_from(">8I", data, 0)
    if magic != 0xD7B7AB1E:
        raise ValueError(f"bad dtbo magic {magic:#x}")
    out = {"dtbo_img_bytes": len(data), "dtbo_img_sha256": hashlib.sha256(data).hexdigest(),
           "table": {"total": total, "header_size": hdr, "entry_size": esz,
                     "entry_count": cnt, "page_size": page, "version": ver},
           "entries": []}
    for i in range(cnt):
        size, off, dt_id, rev = struct.unpack_from(">4I", data, eoff + i * esz)
        blob = data[off:off + size]
        fdt_total, nodes = parse_fdt(blob)
        by_path = {n["path"]: n["props"] for n in nodes}
        entry = {"index": i, "size": size, "offset": off, "id": dt_id, "rev": rev,
                 "sha256": hashlib.sha256(blob).hexdigest(),
                 "fdt_total": fdt_total, "node_count": len(nodes),
                 "root_model": text(nodes[0]["props"].get("model", b"")),
                 "panels": [], "touch": {}}
        for path, props in by_path.items():
            if "mdss_dsi_o10u" in path and "timings" not in path and not path.startswith("/__local_fixups__"):
                timing = by_path.get(path + "/qcom,mdss-dsi-display-timings/timing@0", {})
                def c(d, k):
                    v = cells(d.get(k, b""))
                    return v[0] if v else None
                on = timing.get("qcom,mdss-dsi-on-command", b"")
                off_cmd = timing.get("qcom,mdss-dsi-off-command", b"")
                entry["panels"].append({
                    "path": path,
                    "name": text(props.get("qcom,mdss-dsi-panel-name", b"")),
                    "panel_id_cells": cells(props.get("mi,panel-id", b"")),
                    "type": text(props.get("qcom,mdss-dsi-panel-type", b"")),
                    "bpp": c(props, "qcom,mdss-dsi-bpp"),
                    "dfps": cells(props.get("qcom,dsi-supported-dfps-list", b"")),
                    "reset_gpio": cells(props.get("qcom,platform-reset-gpio", b"")),
                    "esd_irq_gpio": cells(props.get("mi,esd-err-irq-gpio", b"")),
                    "bl_control": text(props.get("qcom,mdss-dsi-bl-pmic-control-type", b"")),
                    "bl_max": c(props, "qcom,mdss-dsi-bl-max-level"),
                    "bl_min": c(props, "qcom,mdss-dsi-bl-min-level"),
                    "physical_0p1mm": [c(props, "qcom,mdss-pan-physical-width-dimension"),
                                       c(props, "qcom,mdss-pan-physical-height-dimension")],
                    "timing": {k: c(timing, "qcom,mdss-dsi-" + k) for k in
                               ("panel-width", "panel-height", "panel-framerate", "panel-clockrate",
                                "h-front-porch", "h-back-porch", "h-pulse-width",
                                "v-front-porch", "v-back-porch", "v-pulse-width")},
                    "dsc": {k: c(timing, "qcom,mdss-dsc-" + k) for k in
                            ("version", "slice-width", "slice-height", "slice-per-pkt",
                             "bit-per-pixel", "bit-per-component")},
                    "on_command": {"bytes": len(on), "sha256": hashlib.sha256(on).hexdigest()},
                    "off_command": {"bytes": len(off_cmd), "sha256": hashlib.sha256(off_cmd).hexdigest()},
                })
            if path.endswith("/novatek@0") and "compatible" in props:
                entry["touch"]["novatek"] = {
                    "path": path,
                    "compatible": text(props["compatible"]),
                    "spi_max_frequency": (cells(props.get("spi-max-frequency", b"")) or [None])[0],
                    "irq_gpio": cells(props.get("novatek,irq-gpio", b"")),
                    "lcd_id_gpio1": cells(props.get("novatek,lcd_id-gpio1", b"")),
                    "lcd_id_gpio2": cells(props.get("novatek,lcd_id-gpio2", b"")),
                }
            if "novatek-mp-criteria" in path and "PS_Config_Lmt_Open_Mutual_P" in props:
                entry["touch"].setdefault("mp_criteria", []).append({
                    "path": path,
                    "mutual_cells": len(props["PS_Config_Lmt_Open_Mutual_P"]) // 4,
                    "self_tx_cells": len(props["PS_Config_Lmt_Open_SelfTX_P"]) // 4,
                    "self_rx_cells": len(props["PS_Config_Lmt_Open_SelfRX_P"]) // 4,
                })
        out["entries"].append(entry)
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
