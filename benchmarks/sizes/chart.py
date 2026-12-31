#!/usr/bin/env python3
"""Render an SVG installation-size chart from measured CSV rows only.

Usage: chart.py CSV OUT.svg
Each bar is du_kib / 1024 MiB on a zero-based linear scale per platform.
"""

import csv
import sys
from html import escape

BASES = {"Bloodcode": "#e31c35", "Zed": "#781e2c", "VS Code": "#3d1c24"}
CAPS = {"Bloodcode": "#e31c35", "Zed": "#b8283e", "VS Code": "#6a2a39"}
ORDER = ["Bloodcode", "Zed", "VS Code"]
TITLES = {"macos-arm64": "macOS · Apple Silicon", "linux-arm64": "Linux · ARM64"}


def main():
    csv_path, svg_path = sys.argv[1], sys.argv[2]
    with open(csv_path, newline="") as f:
        rows = list(csv.DictReader(f))
    platforms = []
    for r in rows:
        if r["platform"] not in platforms:
            platforms.append(r["platform"])

    pw, ph = 564, 360
    plot_x, plot_w, plot_bottom, plot_h = 18, pw - 36, ph - 40, 224
    bar_w = plot_w / len(ORDER)
    height = 588
    panels = []
    for pi, platform in enumerate(platforms):
        data = {r["editor"]: float(r["du_kib"]) / 1024.0 for r in rows if r["platform"] == platform}
        if not all(name in data for name in ORDER):
            raise SystemExit(f"incomplete measurements for {platform}")
        high = max(data.values())
        bc = data["Bloodcode"]
        runner_name = "Zed" if data["Zed"] <= data["VS Code"] else "VS Code"
        runner = data[runner_name]
        diff_pct = round((runner - bc) * 100.0 / runner)
        x0 = 36 + pi * pw
        y0 = 140
        p = [
            f"<g transform='translate({x0} {y0})'><rect width='{pw}' height='{ph}' fill='#0b090b'/>",
            f"<line x1='0' y1='0' x2='{pw}' y2='0' stroke='#433539'/>",
            f"<line x1='0' y1='{ph}' x2='{pw}' y2='{ph}' stroke='#433539'/>",
            f"<line x1='0' y1='0' x2='0' y2='{ph}' stroke='#433539'/>",
        ]
        if pi == len(platforms) - 1:
            p.append(f"<line x1='{pw}' y1='0' x2='{pw}' y2='{ph}' stroke='#433539'/>")
        p.append(f"<text x='18' y='34' class='metric'>{escape(TITLES.get(platform, platform))}   ·   MiB</text>")
        p.append("<text x='18' y='56' class='sub'>Allocated disk blocks (du -sk) / 1024 · ↓ Lower</text>")
        bc_h = bc * plot_h / high
        datum_y = plot_bottom - bc_h
        p.append(f"<line x1='{plot_x}' y1='{datum_y:.1f}' x2='{plot_x + plot_w}' y2='{datum_y:.1f}' stroke='#ffd8de' stroke-opacity='0.34' stroke-dasharray='4 4'/>")
        for i, name in enumerate(ORDER):
            v = data[name]
            bh = v * plot_h / high
            bx = plot_x + i * bar_w
            by = plot_bottom - bh
            if i > 0 and v > bc:
                base_h = bc * plot_h / high
                base_y = plot_bottom - base_h
                cap_h = bh - base_h
                p.append(f"<rect x='{bx:.1f}' y='{base_y:.1f}' width='{bar_w:.1f}' height='{base_h:.1f}' fill='{BASES[name]}'/>")
                p.append(f"<rect x='{bx:.1f}' y='{by:.1f}' width='{bar_w:.1f}' height='{cap_h:.1f}' fill='{CAPS[name]}'/>")
            else:
                p.append(f"<rect x='{bx:.1f}' y='{by:.1f}' width='{bar_w:.1f}' height='{bh:.1f}' fill='{BASES[name]}'/>")
            cx = bx + bar_w / 2.0
            if bh >= 38:
                p.append(f"<text x='{cx:.1f}' y='{by + 22:.1f}' class='val-in'>{v:.1f} MiB</text>")
            else:
                p.append(f"<text x='{cx:.1f}' y='{by - 8:.1f}' class='val-out'>{v:.1f} MiB</text>")
            if i == 0:
                p.append(f"<rect x='{bx:.1f}' y='{plot_bottom}' width='{bar_w:.1f}' height='38' fill='#260c11'/>")
                p.append(f"<text x='{cx:.1f}' y='{plot_bottom + 22}' class='lbl lbl-hero'>{name}</text>")
            else:
                p.append(f"<text x='{cx:.1f}' y='{plot_bottom + 22}' class='lbl'>{name}</text>")
        lift = 48 if bc_h < 38 else 26
        dy = plot_bottom - bc_h - lift
        p.append(f"<text x='{plot_x + 4}' y='{dy:.1f}' class='pct'>{diff_pct}%<tspan class='arr' dx='2'>↘</tspan></text>")
        p.append(f"<text x='{plot_x + 4}' y='{dy + 15:.1f}' class='vs'>vs {runner_name}</text>")
        p.append(f"<line x1='{plot_x}' y1='{plot_bottom}' x2='{plot_x + plot_w}' y2='{plot_bottom}' stroke='#5a3c44'/></g>")
        panels.append("".join(p))

    svg = (
        f"<svg xmlns='http://www.w3.org/2000/svg' width='1200' height='{height}' viewBox='0 0 1200 {height}' role='img'>"
        "<title>Installed editor size</title>"
        "<desc>Measured allocated disk blocks for Bloodcode, Zed and VS Code on macOS ARM64 and Linux ARM64. "
        "Each panel uses a zero-based linear scale. Lower is better.</desc>"
        "<style>text{font-family:system-ui,-apple-system,sans-serif;fill:#f7f3f2;font-variant-numeric:tabular-nums}"
        ".tag{font:500 12px monospace;letter-spacing:.14em;fill:#ff5a6b}"
        ".name{font-size:32px;font-weight:350;letter-spacing:-.04em;fill:#ffffff}"
        ".caption{font:300 13px monospace;fill:#b6a9ae}"
        ".metric{font-size:18px;font-weight:500;letter-spacing:-.025em;fill:#ffffff}"
        ".sub{font:300 11px monospace;fill:#b6a9ae}"
        ".lbl{font:300 11px monospace;text-anchor:middle;fill:#b8a8ae}"
        ".lbl-hero{fill:#ff9aa5}"
        ".val-in{font:600 12.5px monospace;text-anchor:middle;fill:#ffffff}"
        ".val-out{font:600 12.5px monospace;text-anchor:middle;fill:#f2e7ea}"
        ".pct{font-size:30px;font-weight:200;letter-spacing:-.05em;fill:#f7ecef}"
        ".arr{font-size:18px;font-weight:400;fill:#ff4c60}"
        ".vs{font:300 10.5px monospace;fill:#c5b2b8}</style>"
        f"<rect width='1200' height='{height}' fill='#080708'/>"
        "<text x='36' y='38' class='tag'>BLOODCODE   /   INSTALLATION SIZE</text>"
        "<text x='36' y='80' class='name'>Disk footprint of installed editors</text>"
        "<text x='36' y='110' class='caption'>Measured on this workspace · No estimates</text>"
        + "".join(panels) +
        f"<text x='36' y='{height - 48}' class='caption'>Raw observations: install_size.csv · Lower is better.</text>"
        f"<text x='36' y='{height - 24}' class='caption'>Each platform panel uses a separate linear scale starting at zero.</text></svg>\n"
    )
    with open(svg_path, "w") as f:
        f.write(svg)


if __name__ == "__main__":
    main()
