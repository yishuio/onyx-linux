#!/usr/bin/env python3
"""Read-only offline parser: onyx dtbo overlay thermal zones (+ optional base DTB).

Usage: parse-dtbo-thermal.py <dtbo.img> [vendor_boot.img]
       parse-dtbo-thermal.py --self-test
JSON summary. Resolves overlay __fixups__ labels and local phandles for
thermal-sensors / trip / cooling-device references; base-DTB __symbols__
maps labels to base paths. Stdlib only; writes nothing, contacts no device.
"""
import hashlib, json, re, struct, sys


def parse_fdt(data, base=0):
    magic, total, off_s, off_str, _r, _v, _c, _cpu, sz_str, sz_s = struct.unpack_from(">10I", data, base)
    if magic != 0xD00DFEED:
        raise ValueError(hex(magic))
    strings = data[base + off_str: base + off_str + sz_str]

    def s(o):
        e = strings.find(b"\x00", o)
        return strings[o:e].decode("utf-8", "replace")

    nodes, stack, pos, end = [], [], base + off_s, base + off_s + sz_s
    while pos < end:
        tok, = struct.unpack_from(">I", data, pos)
        pos += 4
        if tok == 1:
            e = data.find(b"\x00", pos)
            name = data[pos:e].decode("utf-8", "replace")
            pos = (e + 4) & ~3
            path = "/" + "/".join(x for x in stack + [name] if x)
            nodes.append({"path": path if path != "/" else "/", "props": {}})
            stack.append(name)
        elif tok == 2:
            if stack:
                stack.pop()
        elif tok == 3:
            ln, no = struct.unpack_from(">II", data, pos)
            pos += 8
            nodes[-1]["props"][s(no)] = data[pos:pos + ln]
            pos += (ln + 3) & ~3
        elif tok == 9:
            break
        elif tok != 4:
            raise ValueError(tok)
    return total, nodes


def cells(v):
    return list(struct.unpack(">%dI" % (len(v) // 4), v)) if v and len(v) % 4 == 0 else None


def text(v):
    return v.rstrip(b"\x00").decode("utf-8", "replace") if v else None


def fmt(v):
    if v is None:
        return None
    if not v:
        return True
    t = text(v)
    if all(32 <= ord(c) < 127 or c == "\x00" for c in t) and any(c != "\x00" for c in t):
        parts = [p for p in t.split("\x00") if p]
        if parts and (len(v) % 4 != 0 or v[0] >= 32):
            return parts[0] if len(parts) == 1 else parts
    c = cells(v)
    if c is not None and len(v) <= 256:
        return c
    return {"bytes": len(v), "sha256": hashlib.sha256(v).hexdigest()}


def analyze(dtbo, vb=None):
    magic, _total, _hdr, esz, cnt, eoff, _page, _ver = struct.unpack_from(">8I", dtbo, 0)
    assert magic == 0xD7B7AB1E, hex(magic)
    result = {"dtbo": {"bytes": len(dtbo), "sha256": hashlib.sha256(dtbo).hexdigest(),
                       "entries": cnt}}

    # optional base DTB from vendor_boot: label -> path, phandle -> path
    base_symbols, base_phandles, base_zones = {}, {}, []
    if vb is not None:
        assert vb[:8] == b"VNDRBOOT"
        idx, found = 0, []
        while True:
            j = vb.find(b"\xd0\x0d\xfe\xed", idx)
            if j < 0:
                break
            idx = j + 4
            try:
                t, nodes = parse_fdt(vb, j)
                if 10000 < t < 2000000 and len(nodes) > 50:
                    found.append((j, t, nodes))
            except Exception:
                pass
        result["vendor_boot"] = {"bytes": len(vb), "sha256": hashlib.sha256(vb).hexdigest(),
                                 "fdt_found": [{"offset": j, "total": t, "nodes": len(n),
                                                "model": fmt(n[0]["props"].get("model", b""))}
                                               for j, t, n in found]}
        for _j, _t, nodes in found:
            for n in nodes:
                ph = cells(n["props"].get("phandle", b"")) or cells(n["props"].get("linux,phandle", b""))
                if ph:
                    base_phandles[ph[0]] = n["path"]
                if n["path"] == "/__symbols__":
                    base_symbols = {k: text(v) for k, v in n["props"].items()}
                if n["path"].startswith("/soc/thermal-zones/") and n["path"].count("/") == 3:
                    base_zones.append(n["path"].split("/")[-1])
        result["base_thermal_zones"] = {"count": len(base_zones), "names": base_zones}

    for i in range(cnt):
        size, off, dt_id, rev = struct.unpack_from(">4I", dtbo, eoff + i * esz)
        blob = dtbo[off:off + size]
        _t, nodes = parse_fdt(blob)
        by_path = {n["path"]: n["props"] for n in nodes}
        result["dtbo"].update({"overlay_bytes": size, "overlay_sha256": hashlib.sha256(blob).hexdigest(),
                               "node_count": len(nodes), "id": dt_id, "rev": rev,
                               "root_model": text(nodes[0]["props"].get("model", b""))})

        # overlay fixups: (path, prop, byte_offset) -> external label
        fixups = {}
        frag_target = {}
        for label, v in by_path.get("/__fixups__", {}).items():
            for loc in re.split(r"[\x00\n]", text(v) or ""):
                m = re.match(r"(.+):([^:]+):(\d+)$", loc)
                if m:
                    fixups[(m.group(1), m.group(2), int(m.group(3)))] = label
                    if m.group(2) == "target":
                        frag_target[m.group(1)] = label
        local_phandles = {}
        for n in nodes:
            ph = cells(n["props"].get("phandle", b"")) or cells(n["props"].get("linux,phandle", b""))
            if ph:
                local_phandles[ph[0]] = n["path"]

        def resolve(path, prop, cell_index, raw_cells):
            """Resolve a phandle cell to label/base-path or overlay-local path."""
            label = fixups.get((path, prop, cell_index * 4))
            if label:
                return {"label": label, "base_path": base_symbols.get(label)}
            if raw_cells and cell_index < len(raw_cells):
                ph = raw_cells[cell_index]
                if ph in local_phandles:
                    return {"overlay_path": local_phandles[ph]}
                if ph in base_phandles:
                    return {"base_path_by_phandle": base_phandles[ph]}
                return {"unresolved_phandle": ph}
            return None

        # thermal zones: any overlay node with thermal-sensors or trips/cooling-maps child
        zone_paths = []
        for n in nodes:
            p = n["path"]
            if p.startswith("/__"):
                continue
            if "thermal-sensors" in n["props"] or (p + "/trips") in by_path or (p + "/cooling-maps") in by_path:
                zone_paths.append(p)
        zones = []
        for p in zone_paths:
            props = by_path[p]
            frag = "/" + p.split("/")[1] if p.count("/") >= 2 else None
            ts = cells(props.get("thermal-sensors", b""))
            trips = []
            for n in nodes:
                if n["path"].startswith(p + "/trips/") and n["path"].count("/") == p.count("/") + 2:
                    trips.append({"name": n["path"].split("/")[-1],
                                  "props": {k: fmt(v) for k, v in n["props"].items()
                                            if k not in ("phandle", "linux,phandle")}})
            maps = []
            for n in nodes:
                if n["path"].startswith(p + "/cooling-maps/") and n["path"].count("/") == p.count("/") + 2:
                    mp = n["path"]
                    trip_c = cells(n["props"].get("trip", b""))
                    cd_c = cells(n["props"].get("cooling-device", b""))
                    maps.append({"name": mp.split("/")[-1],
                                 "trip": resolve(mp, "trip", 0, trip_c),
                                 "cooling_device_raw": cd_c,
                                 "cooling_device": resolve(mp, "cooling-device", 0, cd_c),
                                 "other_props": {k: fmt(v) for k, v in n["props"].items()
                                                 if k not in ("trip", "cooling-device", "phandle", "linux,phandle")}})
            zones.append({
                "path": p, "name": p.split("/")[-1],
                "fragment": frag, "fragment_target_label": frag_target.get(frag),
                "fragment_target_base_path": base_symbols.get(frag_target.get(frag, "")),
                "status": text(props.get("status", b"")),
                "props": {k: fmt(v) for k, v in props.items()
                          if k not in ("thermal-sensors", "phandle", "linux,phandle")},
                "thermal_sensors_raw": ts,
                "thermal_sensor_ref": resolve(p, "thermal-sensors", 0, ts) if ts else None,
                "trips": trips, "cooling_maps": maps,
            })
        result["overlay_thermal_zones"] = zones

        # sensor / cooling providers defined in overlay
        providers = []
        for n in nodes:
            if n["path"].startswith("/__"):
                continue
            if "#thermal-sensor-cells" in n["props"] or "#cooling-cells" in n["props"]:
                providers.append({"path": n["path"],
                                  "compatible": fmt(n["props"]["compatible"]) if "compatible" in n["props"] else None,
                                  "status": text(n["props"].get("status", b"")),
                                  "#thermal-sensor-cells": fmt(n["props"]["#thermal-sensor-cells"]) if "#thermal-sensor-cells" in n["props"] else None,
                                  "#cooling-cells": fmt(n["props"]["#cooling-cells"]) if "#cooling-cells" in n["props"] else None})
        result["overlay_providers"] = providers

        # negative / keyword search over node paths + compatible
        pats = ["skin", "vbat", "ibat", "ntc", "therm", "bcl", "temp-alarm", "adc"]
        result["keyword_node_counts"] = {
            pat: sum(1 for n in nodes if not n["path"].startswith("/__")
                     and pat in (n["path"] + " " + (text(n["props"].get("compatible", b"")) or "")).lower())
            for pat in pats}
        result["thermal_named_nodes"] = [
            {"path": n["path"], "compatible": fmt(n["props"]["compatible"]) if "compatible" in n["props"] else None,
             "status": text(n["props"].get("status", b""))}
            for n in nodes if not n["path"].startswith("/__")
            and "therm" in n["path"].lower()]

    return result


# ---------------------------------------------------------- self-test
# Synthetic FDT/dtbo/vendor_boot fixtures only (EH integration):
# prove parser logic (fixup/local-phandle resolution, zone/trip/
# cooling extraction, keyword counts, base-DTB symbols) without
# the proprietary sample images, which never enter the research
# package or the regression. PASS is not onyx thermal evidence:
# real zone readability, batt_therm calibration and cooling
# effectiveness stay unproven (THERMAL_DTBO_2026-12-24.md).
def _st_cells(*vals):
    return struct.pack(">%dI" % len(vals), *vals)


def _st_str(text):
    return text.encode() + b"\x00"


def _st_fdt(root):
    """Encode (name, props, children) tree as a minimal FDT blob."""
    strings, offsets = bytearray(), {}

    def name_off(name):
        if name not in offsets:
            offsets[name] = len(strings)
            strings.extend(name.encode() + b"\x00")
        return offsets[name]

    def pad4(blob):
        return blob + b"\x00" * (-len(blob) % 4)

    def encode(node):
        name, props, children = node
        out = struct.pack(">I", 1) + pad4(name.encode() + b"\x00")
        for key in sorted(props):
            val = props[key]
            out += struct.pack(">III", 3, len(val), name_off(key)) + pad4(val)
        for child in children:
            out += encode(child)
        return out + struct.pack(">I", 2)

    struct_blob = encode(root) + struct.pack(">I", 9)
    header_size, reserve_size = 40, 16
    off_struct = header_size + reserve_size
    off_strings = off_struct + len(struct_blob)
    total = off_strings + len(strings)
    header = struct.pack(">10I", 0xD00DFEED, total, off_struct,
                         off_strings, header_size, 17, 16, 0,
                         len(strings), len(struct_blob))
    return header + b"\x00" * reserve_size + struct_blob + bytes(strings)


def _st_fixtures():
    def trip(name, temp, phandle=None):
        props = {"temperature": _st_cells(temp),
                 "hysteresis": _st_cells(1000),
                 "type": _st_str("passive")}
        if phandle is not None:
            props["phandle"] = _st_cells(phandle)
        return (name, props, [])

    def board_zone(name, channel):
        return (name,
                {"thermal-sensors": _st_cells(0xFFFFFFFF, channel),
                 "polling-delay": _st_cells(0),
                 "polling-delay-passive": _st_cells(0)},
                [("trips", {}, [trip("active-config0", 125000),
                                trip("active-config1", 125000)])])

    overlay = ("", {"model": _st_str("Synthetic Onyx based on SM8735")}, [
        ("fragment@45", {"target": _st_cells(0xFFFFFFFF)}, [
            ("__overlay__", {}, [board_zone("batt_therm", 1860),
                                 board_zone("charger_therm", 1865)])]),
        ("fragment@1", {"target": _st_cells(0xFFFFFFFF)}, [
            ("__overlay__", {}, [
                ("pm7550ba_tz",
                 {"thermal-sensors": _st_cells(0x11),
                  "polling-delay-passive": _st_cells(100)},
                 [("trips", {}, [trip("trip0", 95000, phandle=0x33)]),
                  ("cooling-maps", {}, [
                      ("map0", {"trip": _st_cells(0x33),
                                "cooling-device": _st_cells(0x22, 2, 2)},
                       [])])]),
                ("temp-alarm@a00",
                 {"compatible": _st_str("qcom,spmi-temp-alarm"),
                  "#thermal-sensor-cells": _st_cells(0),
                  "phandle": _st_cells(0x11)}, []),
                ("gpu-cooling",
                 {"compatible": _st_str("synthetic,gpu-cooling"),
                  "#cooling-cells": _st_cells(2),
                  "phandle": _st_cells(0x22)}, []),
            ])]),
        ("__fixups__", {
            "thermal_zones": _st_str(
                "/fragment@45:target:0\n/fragment@1:target:0"),
            "pmk8550_vadc": _st_str(
                "/fragment@45/__overlay__/batt_therm:thermal-sensors:0\n"
                "/fragment@45/__overlay__/charger_therm:thermal-sensors:0"),
        }, []),
    ])
    blob = _st_fdt(overlay)
    dtbo = struct.pack(">8I", 0xD7B7AB1E, 64 + len(blob), 32, 32, 1,
                       32, 4096, 0)
    dtbo += struct.pack(">4I", len(blob), 64, 0, 0) + b"\x00" * 16 + blob

    # Padding: analyze() only accepts vendor_boot FDT candidates
    # over 10000 B (false-magic guard for real images); keep the
    # synthetic base above that floor instead of weakening it.
    base = ("", {"model": _st_str("Synthetic Tuna"),
                 "synthetic-padding": b"\x00" * 12000}, [
        ("__symbols__", {
            "thermal_zones": _st_str("/soc/thermal-zones"),
            "pmk8550_vadc": _st_str(
                "/soc/qcom,spmi@c42d000/qcom,pmk8550@0/vadc@9000"),
        }, []),
        ("soc", {}, [
            ("thermal-zones", {}, [("sys-therm-0", {}, []),
                                   ("cpu-0-0", {}, [])]),
            # analyze() also requires >50 nodes for a vendor_boot
            # FDT candidate; pad with inert dummy nodes.
            ("synthetic-dummies", {},
             [("dummy-%02d" % i, {}, []) for i in range(60)]),
        ]),
    ])
    vendor_boot = b"VNDRBOOT" + b"\x00" * 56 + _st_fdt(base)
    return dtbo, vendor_boot, blob


def self_test():
    cases = []

    def rec(name, ok, detail=""):
        cases.append({"name": name, "ok": bool(ok), "detail": detail})

    dtbo, vendor_boot, blob = _st_fixtures()
    r = analyze(dtbo, vendor_boot)
    zones = {z["name"]: z for z in r["overlay_thermal_zones"]}
    rec("dtbo_header_and_overlay_hash",
        r["dtbo"]["entries"] == 1
        and r["dtbo"]["overlay_bytes"] == len(blob)
        and r["dtbo"]["overlay_sha256"] == hashlib.sha256(blob).hexdigest()
        and r["dtbo"]["root_model"] == "Synthetic Onyx based on SM8735")
    batt, charger = zones.get("batt_therm", {}), zones.get("charger_therm", {})
    rec("batt_therm_channel_1860_fixup_resolved",
        batt.get("thermal_sensors_raw") == [0xFFFFFFFF, 1860]
        and batt.get("thermal_sensor_ref", {}).get("label") == "pmk8550_vadc"
        and batt.get("thermal_sensor_ref", {}).get("base_path")
        == "/soc/qcom,spmi@c42d000/qcom,pmk8550@0/vadc@9000")
    rec("charger_therm_distinct_1865_placeholder_trips_no_cooling",
        charger.get("thermal_sensors_raw", [None, None])[1] == 1865
        and [t["props"]["temperature"] for t in charger.get("trips", [])]
        == [[125000], [125000]]
        and charger.get("cooling_maps") == []
        and batt.get("cooling_maps") == [])
    rec("fragment_target_label_and_base_path",
        batt.get("fragment") == "/fragment@45"
        and batt.get("fragment_target_label") == "thermal_zones"
        and batt.get("fragment_target_base_path") == "/soc/thermal-zones")
    pmic = zones.get("pm7550ba_tz", {})
    maps = pmic.get("cooling_maps", [])
    rec("local_phandle_sensor_trip_cooling_resolved",
        pmic.get("thermal_sensor_ref", {}).get("overlay_path", "")
        .endswith("/temp-alarm@a00")
        and pmic.get("trips", [{}])[0].get("props", {}).get("temperature")
        == [95000]
        and len(maps) == 1
        and maps[0].get("trip", {}).get("overlay_path", "")
        .endswith("/trips/trip0")
        and maps[0].get("cooling_device", {}).get("overlay_path", "")
        .endswith("/gpu-cooling")
        and maps[0].get("cooling_device_raw") == [0x22, 2, 2])
    providers = {p["path"].split("/")[-1]: p
                 for p in r["overlay_providers"]}
    rec("providers_sensor_and_cooling_cells",
        providers.get("temp-alarm@a00", {}).get("#thermal-sensor-cells")
        == [0]
        and providers.get("gpu-cooling", {}).get("#cooling-cells") == [2])
    rec("keyword_counts_skin_absent",
        r["keyword_node_counts"]["skin"] == 0
        and r["keyword_node_counts"]["therm"] >= 2
        and r["keyword_node_counts"]["ntc"] == 0)
    rec("base_zones_from_vendor_boot",
        r["base_thermal_zones"] == {"count": 2,
                                    "names": ["sys-therm-0", "cpu-0-0"]}
        and r["vendor_boot"]["fdt_found"][0]["model"] == "Synthetic Tuna")
    bare = analyze(dtbo)
    bare_batt = {z["name"]: z
                 for z in bare["overlay_thermal_zones"]}["batt_therm"]
    rec("without_base_paths_unresolved_not_invented",
        "base_thermal_zones" not in bare
        and bare_batt["thermal_sensor_ref"]["label"] == "pmk8550_vadc"
        and bare_batt["thermal_sensor_ref"]["base_path"] is None
        and bare_batt["fragment_target_base_path"] is None)
    try:
        analyze(b"NOPE" + dtbo[4:])
        bad_magic_rejected = False
    except AssertionError:
        bad_magic_rejected = True
    try:
        parse_fdt(b"\x00" * 64)
        bad_fdt_rejected = False
    except ValueError:
        bad_fdt_rejected = True
    rec("bad_magics_rejected", bad_magic_rejected and bad_fdt_rejected)
    rec("fmt_cells_text_units",
        cells(_st_cells(1, 1860)) == [1, 1860]
        and cells(b"\x00\x01") is None
        and text(_st_str("passive")) == "passive"
        and fmt(_st_cells(125000)) == [125000]
        and fmt(b"") is True)
    for case in cases:
        print(("PASS " if case["ok"] else "FAIL ") + case["name"])
    passed = sum(1 for c in cases if c["ok"])
    print(f"self-test: {passed}/{len(cases)} PASS")
    return 0 if passed == len(cases) else 1


def main():
    if sys.argv[1:] == ["--self-test"]:
        return self_test()
    if len(sys.argv) not in (2, 3):
        print(__doc__.strip(), file=sys.stderr)
        return 2
    dtbo = open(sys.argv[1], "rb").read()
    vb = open(sys.argv[2], "rb").read() if len(sys.argv) > 2 else None
    print(json.dumps(analyze(dtbo, vb), indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
