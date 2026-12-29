#!/usr/bin/env python3
"""Read-only offline parser for onyx dtbo.img sensor/haptic/NFC/fingerprint nodes.

Usage: parse-dtbo-sensors.py <dtbo.img>
Prints a JSON summary. Does not write files or contact a device.
Long calibration blobs are reported as lengths only. Standard library only.
"""
import hashlib
import json
import re
import struct
import sys


def parse_fdt(data):
    magic, total, off_struct, off_strings, _rsv, _ver, _compat, _cpu, size_strings, size_struct = struct.unpack_from(">10I", data, 0)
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


def summarize(props, keys):
    out = {}
    for k in keys:
        if k not in props:
            continue
        v = props[k]
        if len(v) > 80:
            out[k] = {"bytes": len(v)}
        elif v and all(32 <= c < 127 or c == 0 for c in v) and sum(32 <= c < 127 for c in v) > len(v) // 2 and (len(v) % 4 != 0 or b"\x00" in v[1:-1] or v[0] >= 32):
            out[k] = text(v).split("\x00") if b"\x00" in v[1:] else text(v)
        else:
            out[k] = cells(v) if v else True
    return out


def main():
    data = open(sys.argv[1], "rb").read()
    magic, total, hdr, esz, cnt, eoff, page, ver = struct.unpack_from(">8I", data, 0)
    if magic != 0xD7B7AB1E:
        raise ValueError(f"bad dtbo magic {magic:#x}")
    size, off, dt_id, rev = struct.unpack_from(">4I", data, eoff)
    blob = data[off:off + size]
    _ft, nodes = parse_fdt(blob)
    by_path = {n["path"]: n["props"] for n in nodes}

    # fragment -> target label via __fixups__
    targets = {}
    for label, v in by_path.get("/__fixups__", {}).items():
        for loc in re.split(r"[\x00\n]", text(v)):
            m = re.match(r"(/fragment@\d+):target:0", loc)
            if m:
                targets[m.group(1)] = label

    def node(path, keys):
        props = by_path.get(path, {})
        frag = "/" + path.split("/")[1]
        return {"path": path, "fragment_target": targets.get(frag),
                "compatible": text(props.get("compatible", b"")),
                "status": text(props.get("status", b"")),
                "props": summarize(props, keys)}

    # AP-side motion/environment sensor negative search (path + compatible)
    pats = ["lsm", "icm", "bmi", "ak099", "mmc5", "als", "proxim", "hall",
            "tof", "baro", "magnet", "gyro", "accel", "ssc", "slpi"]
    negative = {}
    for p in pats:
        negative[p] = sum(
            1 for n in nodes
            if not n["path"].startswith("/__")
            and p in (n["path"] + " " + (text(n["props"].get("compatible", b"")) or "")).lower())

    thermal = [n["path"].split("/")[-1] for n in nodes
               if n["path"].startswith("/fragment@45/__overlay__/")
               and n["path"].count("/") == 3]

    out = {
        "dtbo_img_bytes": len(data),
        "dtbo_img_sha256": hashlib.sha256(data).hexdigest(),
        "overlay_sha256": hashlib.sha256(blob).hexdigest(),
        "node_count": len(nodes),
        "fingerprint": node("/fragment@26/__overlay__/xiaomi_fingerprint",
                            ["xiaomi,gpio_irq", "xiaomi,vendor_names",
                             "netlink-event", "pinctrl-names"]),
        "nfc": node("/fragment@36/__overlay__/nq@28",
                    ["reg", "qcom,sn-irq", "qcom,sn-ven", "qcom,sn-clkreq",
                     "qcom,sn-szone", "interrupts", "interrupt-names",
                     "pinctrl-names"]),
        "haptic_sih": node("/fragment@61/__overlay__/sih6887_haptic@6B",
                           ["reg", "reset-gpio", "irq-gpio", "lra_name",
                            "vib_f0_pre", "vib_effect_max",
                            "vib_effect_id_boundary", "vib_bst_vol_default"]),
        "haptic_aw": node("/fragment@61/__overlay__/aw8697_haptic@5A",
                          ["reg", "reset-gpio", "irq-gpio", "vib_effect_max",
                           "vib_effect_id_boundary", "aw8697_vib_f0_pre",
                           "aw86927_vib_f0_pre", "vib_rtp_time"]),
        "haptic_aw_waveforms": [
            summarize(by_path.get(f"/fragment@61/__overlay__/aw8697_haptic@5A/wf_{i}", {}),
                      ["qcom,effect-id", "qcom,wf-vmax-mv", "qcom,wf-play-rate-us"])
            for i in range(10)],
        "pmic_vibrator": node(
            "/fragment@0/__overlay__/qcom,pm7550ba@7/qcom,vibrator@df00",
            ["reg", "qcom,vib-ldo-volt-uv", "qcom,disable-overdrive"]),
        "swr_haptics": node(
            "/fragment@48/__overlay__/rx-macro@6AC0000/rx_swr_master/swr_haptics@f0170220",
            ["reg"]),
        "mi_t1_chip": node("/fragment@30/__overlay__/mi_t1_chip",
                           ["gpio-count", "first-gpio", "mi-t1-gpio-1",
                            "mi-t1-gpio-2"]),
        "ir_spi": node("/fragment@38/__overlay__/ir-spi@0",
                       ["reg", "spi-max-frequency"]),
        "led_aw21024": node("/fragment@29/__overlay__/aw21024_led@30",
                            ["reg", "reset-gpio", "max_brightness",
                             "led_current"]),
        "thermal_zones_fragment45": thermal,
        "ap_sensor_negative_search": negative,
    }
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
