#!/usr/bin/env python3
"""Render Sky130 GDSII layout to PNG and summarize LibreLane metrics.json."""

import argparse
import glob
import json
import os
from pathlib import Path


def find_lyp_file(explicit_lyp: str | None) -> str | None:
    if explicit_lyp and os.path.isfile(explicit_lyp):
        return explicit_lyp
    search_roots = [
        os.environ.get("PDK_ROOT", ""),
        os.path.expanduser("~/.ciel"),
        os.path.expanduser("~/.volare"),
        "/root/.ciel",
        "/root/.volare",
    ]
    for root in search_roots:
        if not root or not os.path.isdir(root):
            continue
        matches = glob.glob(os.path.join(root, "**", "*sky130A*.lyp"), recursive=True)
        if not matches:
            matches = glob.glob(os.path.join(root, "**", "*.lyp"), recursive=True)
        if matches:
            return matches[0]
    return None


def render_with_klayout(gds_path: str, out_dir: str, design: str, lyp_path: str | None) -> bool:
    import klayout.db as pya  # noqa: F401
    import klayout.lay as lay

    view = lay.LayoutView()
    view.load_layout(gds_path, 0)
    if lyp_path and os.path.isfile(lyp_path):
        view.load_layer_props(lyp_path)
    view.set_config("background-color", "#0b0e14")
    view.set_config("grid-visible", "false")
    view.max_hier()
    view.zoom_fit()

    full_png = os.path.join(out_dir, f"{design}_layout_full.png")
    view.save_image(full_png, 2048, 2048)

    box = view.box()
    w = box.width()
    h = box.height()
    cx = box.center().x
    cy = box.center().y
    zoom_box = lay.DBox(cx - w * 0.125, cy - h * 0.125, cx + w * 0.125, cy + h * 0.125)
    view.zoom_box(zoom_box)
    zoom_png = os.path.join(out_dir, f"{design}_layout_zoom.png")
    view.save_image(zoom_png, 2048, 2048)
    return os.path.isfile(full_png) and os.path.getsize(full_png) > 0


def render_with_gdstk(gds_path: str, out_dir: str, design: str) -> bool:
    import gdstk
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection

    lib = gdstk.read_gds(gds_path)
    top_cells = lib.top_level()
    if not top_cells:
        return False
    top = top_cells[0]
    bbox = top.bounding_box()
    if bbox is None:
        return False

    layer_colors = {
        (64, 20): "#2b5b84",   # nwell
        (65, 20): "#4c9900",   # diff
        (66, 20): "#e63946",   # poly
        (67, 20): "#f4a261",   # li1
        (68, 20): "#00b4d8",   # met1
        (69, 20): "#9b5de5",   # met2
        (70, 20): "#f15bb5",   # met3
        (71, 20): "#fee440",   # met4
        (72, 20): "#00f5d4",   # met5
    }

    polys_by_layer: dict[tuple[int, int], list] = {}
    for p in top.get_polygons(depth=3):
        key = (p.layer, p.datatype)
        if key not in layer_colors and p.datatype != 20:
            continue
        polys_by_layer.setdefault(key, []).append(p.points)

    def draw_view(xmin, ymin, xmax, ymax, out_file, title):
        fig, ax = plt.subplots(figsize=(10, 10), dpi=204.8)
        fig.patch.set_facecolor("#0b0e14")
        ax.set_facecolor("#0b0e14")
        for key in sorted(polys_by_layer.keys()):
            pts = polys_by_layer[key]
            color = layer_colors.get(key, "#5c677d")
            coll = PolyCollection(pts, facecolors=color, edgecolors="none", alpha=0.55)
            ax.add_collection(coll)
        ax.set_xlim(xmin, xmax)
        ax.set_ylim(ymin, ymax)
        ax.set_aspect("equal")
        ax.set_title(title, color="#e6edf3", fontsize=14, pad=10)
        ax.tick_params(colors="#8b949e")
        for spine in ax.spines.values():
            spine.set_color("#30363d")
        plt.tight_layout()
        fig.savefig(out_file, facecolor=fig.get_facecolor())
        plt.close(fig)

    (xmin, ymin), (xmax, ymax) = bbox
    draw_view(xmin, ymin, xmax, ymax, os.path.join(out_dir, f"{design}_layout_full.png"), f"{design} — Full Die Layout (Sky130A)")
    cx, cy = (xmin + xmax) / 2.0, (ymin + ymax) / 2.0
    zw, zh = (xmax - xmin) * 0.25, (ymax - ymin) * 0.25
    draw_view(cx - zw / 2, cy - zh / 2, cx + zw / 2, cy + zh / 2, os.path.join(out_dir, f"{design}_layout_zoom.png"), f"{design} — Center 25% Zoom (Sky130A)")
    return True


def summarize_metrics(metrics_path: str | None, out_dir: str, design: str) -> None:
    if not metrics_path or not os.path.isfile(metrics_path):
        return
    with open(metrics_path, "r", encoding="utf-8") as f:
        m = json.load(f)

    def pick(keys, default="N/A"):
        for k in keys:
            if k in m and m[k] is not None:
                return m[k]
        return default

    die_area = pick(["design__die__area"])
    core_area = pick(["design__core__area"])
    util = pick(["design__instance__utilization"])
    inst_count = pick(["design__instance__count__stdcell", "design__instance__count"])
    wire_len = pick(["route__wirelength"])
    magic_drc = pick(["magic__drc_error__count", "design__magic__drc_error__count"])
    klayout_drc = pick(["klayout__drc_error__count", "design__klayout__drc_error__count"])
    lvs_err = pick(["design__lvs_error__count", "netgen__lvs_error__count"])
    ant_viol = pick(["route__antenna_violation__count", "antenna__violating__nets"])

    setup_wns = {k: v for k, v in m.items() if "setup__wns" in k}
    hold_wns = {k: v for k, v in m.items() if "hold__wns" in k}
    setup_tns = {k: v for k, v in m.items() if "setup__tns" in k}
    hold_tns = {k: v for k, v in m.items() if "hold__tns" in k}
    power_items = {k: v for k, v in m.items() if k.startswith("power__")}

    lines = [
        f"# {design} — Sky130A Signoff Summary",
        "",
        "## Physical & Signoff Metrics",
        f"- **Die Area (µm²):** {die_area}",
        f"- **Core Area (µm²):** {core_area}",
        f"- **Core Utilization:** {util}",
        f"- **Standard Cell Count:** {inst_count}",
        f"- **Routed Wirelength (µm):** {wire_len}",
        f"- **Magic DRC Errors:** {magic_drc}",
        f"- **KLayout DRC Errors:** {klayout_drc}",
        f"- **Netgen LVS Errors:** {lvs_err}",
        f"- **Antenna Violations:** {ant_viol}",
        "",
        "## Timing (Setup / Hold WNS & TNS)",
    ]
    for group_name, d in [("Setup WNS", setup_wns), ("Setup TNS", setup_tns), ("Hold WNS", hold_wns), ("Hold TNS", hold_tns)]:
        if d:
            lines.append(f"### {group_name}")
            for k in sorted(d):
                lines.append(f"- `{k}`: {d[k]}")

    lines.append("")
    lines.append("## Power Breakdown")
    if power_items:
        for k in sorted(power_items):
            lines.append(f"- `{k}`: {power_items[k]}")
    else:
        lines.append("- No `power__*` keys found in metrics.json (check STA power reports).")

    out_md = os.path.join(out_dir, f"{design}_summary.md")
    with open(out_md, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--gds", required=True)
    parser.add_argument("--out-dir", required=True)
    parser.add_argument("--design", required=True)
    parser.add_argument("--lyp", default=None)
    parser.add_argument("--metrics", default=None)
    args = parser.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    lyp_path = find_lyp_file(args.lyp)
    print(f"Rendering {args.gds} (lyp={lyp_path})")

    rendered = False
    try:
        rendered = render_with_klayout(args.gds, args.out_dir, args.design, lyp_path)
        print("Rendered layout PNGs with klayout.lay")
    except Exception as exc:
        print(f"klayout.lay rendering failed ({exc}), trying gdstk+matplotlib fallback...")
        try:
            rendered = render_with_gdstk(args.gds, args.out_dir, args.design)
            print("Rendered layout PNGs with gdstk+matplotlib")
        except Exception as exc2:
            print(f"gdstk fallback also failed: {exc2}")

    if not rendered:
        print("WARNING: Layout PNG rendering did not succeed.")

    summarize_metrics(args.metrics, args.out_dir, args.design)


if __name__ == "__main__":
    main()
