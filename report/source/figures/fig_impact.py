"""Business-impact illustrations: gauges, alert piles, sector badges, adoption road."""
import math
import pathlib

from icons import ICONS
from iso import Iso, shade

IMG = pathlib.Path(__file__).resolve().parent.parent / "img"
FONT = 'font-family="Segoe UI, sans-serif"'
SH = ('<filter id="sh" x="-20%" y="-20%" width="140%" height="160%"><feDropShadow dx="0" dy="2.5" stdDeviation="2.5" '
      'flood-color="#0B1F3A" flood-opacity=".16"/></filter>')


def arc_path(cx, cy, r, frac):
    a0 = -math.pi / 2
    a1 = a0 + 2 * math.pi * min(frac, .9999)
    large = 1 if frac > .5 else 0
    return (f"M{cx + r * math.cos(a0):.2f},{cy + r * math.sin(a0):.2f} "
            f"A{r},{r} 0 {large} 1 {cx + r * math.cos(a1):.2f},{cy + r * math.sin(a1):.2f}")


def gauges():
    W, H = 720, 88
    items = [
        (.985, "#00A6A6", "i-bell", "−98.5 %", ["false alerts vs the", "linear baseline", "(4,403 → 64)"]),
        (.86, "#6A55E0", "i-shield", "−86 %", ["attacks missed", "(391 → 54 out", "of 12,667)"]),
        (80 / 241, "#E8743B", "i-clock", "80 days", ["shorter breaches with", "security AI out of 241", "(IBM, 2025)"]),
        (1.9 / 4.44, "#0B1F3A", "i-coin", "$1.9 M", ["saved per breach out", "of a $4.44 M average", "(IBM, 2025)"]),
    ]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}" {FONT}>',
           f'<defs>{ICONS}{SH}</defs>']
    for i, (frac, col, ic, val, lines) in enumerate(items):
        x0 = i * 180
        cx, cy, r = x0 + 36, 44, 27
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{r + 7}" fill="#fff" filter="url(#sh)"/>')
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#EEF2F6" stroke-width="7"/>')
        out.append(f'<path d="{arc_path(cx, cy, r, frac)}" fill="none" stroke="{col}" stroke-width="7" stroke-linecap="round"/>')
        out.append(f'<use href="#{ic}" x="{cx - 11}" y="{cy - 11}" width="22" height="22" style="color:{col}"/>')
        out.append(f'<text x="{x0 + 74}" y="28" font-size="19" font-weight="700" font-family="Georgia, serif" fill="{col}">{val}</text>')
        for k, ln in enumerate(lines):
            out.append(f'<text x="{x0 + 74}" y="{46 + k * 12}" font-size="9.3" fill="#475569">{ln}</text>')
    out.append("</svg>")
    return "".join(out)


def piles():
    W, H = 720, 190
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" {FONT}>',
           f'<defs>{SH}<filter id="bl"><feGaussianBlur stdDeviation="6"/></filter>'
           '<radialGradient id="fl" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#E8EEF5"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient></defs>']

    def scene(ox, oy, n_cubes, col, calm):
        iso = Iso(ox, oy, 14)
        s = []
        s.append(f'<ellipse cx="{ox + 18}" cy="{oy + 34}" rx="120" ry="46" fill="url(#fl)"/>')
        # pallet
        s.append(iso.box(-.3, -.3, 0, 4.6, 4.6, .35, "#C9A27A", top="#E2C29F", right="#A9825C"))
        cubes = []
        for k in range(n_cubes):
            layer, rem = divmod(k, 16)
            gx, gy = divmod(rem, 4)
            cubes.append((gx, gy, layer))
        # draw order: lower layers first, then far-to-near
        for gx, gy, layer in sorted(cubes, key=lambda c: (c[2], c[0] + c[1])):
            s.append(iso.box(gx * 1.0 + .03, gy * 1.0 + .03, .35 + layer * 1.0, .94, .94, .94, col,
                             top=shade(col, .35), right=shade(col, -.3)))
        # analyst figure in front-right of the pallet
        s.append(iso.person(6.2, 3.6, 0, "#0B1F3A" if calm else "#475569", "#E8C4A0", 1.05))
        hx, hy = iso.p(6.2, 3.6, 2.68)
        bx, by = hx + 30, hy - 30
        s.append(f'<path d="M{hx + 8:.1f},{hy - 6:.1f} L{bx - 8:.1f},{by + 9:.1f} L{bx - 1:.1f},{by + 12:.1f} Z" fill="#fff" stroke="#CBD5E1"/>')
        s.append(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="15" fill="#fff" stroke="#CBD5E1" filter="url(#sh)"/>')
        if not calm:
            s.append(f'<text x="{bx:.1f}" y="{by + 6:.1f}" text-anchor="middle" font-size="17" font-weight="900" fill="#E4572E">!!</text>')
        else:
            s.append(f'<path d="M{bx - 6:.1f},{by:.1f} l4.2,4.4 l8,-8.6" fill="none" stroke="#00A6A6" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>')
        return "".join(s)

    out.append(scene(232, 100, 71, "#E4572E", False))
    out.append(scene(600, 100, 1, "#00A6A6", True))
    # captions
    caps = [(10, "#E4572E", "≈ 70,600", "LINEAR BASELINE", ["false alerts per", "million benign", "flows (7.1 %)"]),
            (404, "#00A6A6", "≈ 1,030", "RANDOM FOREST", ["false alerts per", "million benign", "flows (0.10 %)"])]
    for x, col, big, tag, lines in caps:
        out.append(f'<text x="{x}" y="30" font-size="9.4" font-weight="700" letter-spacing="1.5" fill="#94A3B8">{tag}</text>')
        out.append(f'<text x="{x}" y="58" font-size="25" font-weight="700" font-family="Georgia, serif" fill="{col}">{big}</text>')
        for k, ln in enumerate(lines):
            out.append(f'<text x="{x}" y="{76 + k * 13}" font-size="10" fill="#475569">{ln}</text>')
    # centre divider with ratio badge
    out.append('<line x1="360" y1="6" x2="360" y2="184" stroke="#E2E8F0" stroke-dasharray="3 4"/>')
    out.append('<circle cx="360" cy="95" r="27" fill="#0B1F3A" filter="url(#sh)"/>'
               '<text x="360" y="94" text-anchor="middle" font-size="15" font-weight="800" fill="#5FE3D6">69×</text>'
               '<text x="360" y="107" text-anchor="middle" font-size="7.6" font-weight="700" fill="#CBD5E1" letter-spacing=".6">LESS NOISE</text>')
    # legend
    out.append(f'<g transform="translate(406,166)">{Iso(0, 0, 9).box(0, 0, 0, 1, 1, 1, "#94A3B8", top="#CBD5E1", right="#64748B")}</g>'
               '<text x="422" y="173" font-size="9.6" fill="#475569">= 1,000 false alerts</text>')
    out.append("</svg>")
    return "".join(out)


SECTOR_ICONS = {
    "bank": '<path d="M3 9.5L12 4l9 5.5H3z" fill="currentColor"/><path d="M5.5 11v6.5M9.8 11v6.5M14.2 11v6.5M18.5 11v6.5" stroke="currentColor" stroke-width="2.2"/><path d="M3 20h18" stroke="currentColor" stroke-width="2.4"/>',
    "health": '<path d="M12 20.5s-7.8-4.6-7.8-10.4A4.3 4.3 0 0 1 12 7.6a4.3 4.3 0 0 1 7.8 2.5c0 5.8-7.8 10.4-7.8 10.4z" fill="none" stroke="currentColor" stroke-width="2"/><path d="M6.5 12.5h3l1.5-2.6 2 5 1.6-2.4h3" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/>',
    "telco": '<path d="M12 9.5L8 21M12 9.5l4 11.5M9.4 17h5.2" stroke="currentColor" stroke-width="2" fill="none" stroke-linejoin="round"/><circle cx="12" cy="8" r="1.8" fill="currentColor"/><path d="M8.2 4.6a5.5 5.5 0 0 0 0 6.8M15.8 4.6a5.5 5.5 0 0 1 0 6.8M5.6 2.6a9 9 0 0 0 0 10.8M18.4 2.6a9 9 0 0 1 0 10.8" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>',
    "cart": '<path d="M2.5 4h3l2.3 10.5h10.4l2.1-7.5H7" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/><circle cx="9.5" cy="18.8" r="1.8" fill="currentColor"/><circle cx="16.8" cy="18.8" r="1.8" fill="currentColor"/>',
    "factory": '<path d="M3 21V11l5 3v-3l5 3v-3l5 3V5h3v16z" fill="currentColor"/><path d="M6 17.5h2M11 17.5h2M16 17.5h2" stroke="#fff" stroke-width="1.6"/>',
    "edu": '<path d="M12 4L1.8 9 12 14l10.2-5z" fill="currentColor"/><path d="M6 11.5V16c0 1.6 2.7 3 6 3s6-1.4 6-3v-4.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M21 9.5v5.5" stroke="currentColor" stroke-width="1.8"/>',
}


def hexagon(cx, cy, r):
    pts = []
    for k in range(6):
        a = math.radians(60 * k - 90)
        pts.append(f"{cx + r * math.cos(a):.1f},{cy + r * math.sin(a):.1f}")
    return " ".join(pts)


def industries():
    W, H = 720, 226
    sectors = [
        ("bank", "Banking &amp; fintech", "Brute force · web attacks", "#F3A712",
         ["SYN-heavy logins on :21 / :22 and", "small injection requests: flag them", "to protect accounts and payments."]),
        ("health", "Healthcare", "Botnet · early intrusion", "#334155",
         ["The longest breaches of any sector,", "279 days on average (IBM, 2025):", "early C2 signals shorten that window."]),
        ("telco", "Telecom &amp; ISPs", "DoS / DDoS", "#E4572E",
         ["Long, heavy flood flows are the", "clearest fingerprint in the data:", "detect early, keep SLAs intact."]),
        ("cart", "E-commerce &amp; retail", "Web attacks", "#7B61FF",
         ["XSS and SQL injection hide in", "quiet, tiny requests (114 B/s); no", "need to decrypt checkout traffic."]),
        ("factory", "Energy &amp; industry (OT)", "Botnet beacons", "#334155",
         ["Infected devices call home on odd", "ports such as :8080; flows work", "where agents cannot be installed."]),
        ("edu", "Public sector &amp; education", "Port scans", "#2F80ED",
         ["Open networks are scanned every", "day: sub-second, one-packet flows", "warn before the real intrusion."]),
    ]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" {FONT}>',
           f'<defs>{SH}<pattern id="hp" width="26" height="45" patternUnits="userSpaceOnUse">'
           '<polygon points="13,1 25,8 25,22 13,29 1,22 1,8" fill="none" stroke="#EEF2F6" stroke-width="1"/></pattern></defs>']
    out.append(f'<rect x="0" y="0" width="{W}" height="{H}" rx="16" fill="url(#hp)" opacity=".9"/>')
    for i, (ic, name, tag, tcol, lines) in enumerate(sectors):
        col, row = i % 3, i // 3
        x0, y0 = 6 + col * 240, 8 + row * 120
        cx, cy = x0 + 40, y0 + 52
        out.append(f'<polygon points="{hexagon(cx, cy + 2, 37)}" fill="#0B1F3A" opacity=".12" filter="url(#sh)"/>')
        out.append(f'<polygon points="{hexagon(cx, cy, 37)}" fill="#0B1F3A"/>')
        out.append(f'<polygon points="{hexagon(cx, cy, 31)}" fill="none" stroke="{tcol if tcol != "#334155" else "#94A3B8"}" stroke-width="2"/>')
        out.append(f'<g transform="translate({cx - 15},{cy - 15}) scale(1.25)" style="color:#5FE3D6">{SECTOR_ICONS[ic]}</g>')
        tx = x0 + 88
        out.append(f'<text x="{tx}" y="{y0 + 24}" font-size="11.6" font-weight="700" fill="#0B1F3A">{name}</text>')
        tw = 5.7 * len(tag) + 14
        out.append(f'<rect x="{tx}" y="{y0 + 31}" width="{tw:.0f}" height="16" rx="8" fill="{tcol}"/>'
                   f'<text x="{tx + tw / 2:.0f}" y="{y0 + 42.5}" text-anchor="middle" font-size="8.8" font-weight="700" fill="#fff">{tag}</text>')
        for k, ln in enumerate(lines):
            out.append(f'<text x="{tx}" y="{y0 + 62 + k * 12.4}" font-size="9.3" fill="#475569">{ln}</text>')
    out.append("</svg>")
    return "".join(out)


def road():
    W, H = 720, 140
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" {FONT}>',
           f'<defs>{SH}<linearGradient id="rg" x1="0" x2="1"><stop offset="0" stop-color="#2F80ED"/><stop offset=".5" stop-color="#00A6A6"/>'
           '<stop offset="1" stop-color="#6A55E0"/></linearGradient></defs>']
    d = "M14,112 L120,112 C180,112 240,58 300,58 C360,58 420,112 480,112 C540,112 600,58 660,58 L694,58"
    out.append(f'<path d="{d}" fill="none" stroke="#CBD5E1" stroke-width="30" stroke-linecap="round" opacity=".55"/>')
    out.append(f'<path d="{d}" fill="none" stroke="#334155" stroke-width="24" stroke-linecap="round"/>')
    out.append(f'<path d="{d}" fill="none" stroke="url(#rg)" stroke-width="3" stroke-dasharray="11 9"/>')
    stops = [
        (120, 112, "#2F80ED", "1", "Collect", ["NetFlow / IPFIX or CICFlowMeter", "features from core switches"], "above"),
        (300, 58, "#00A6A6", "2", "Retrain", ["same pipeline on the company's", "own labelled history"], "below"),
        (480, 112, "#6A55E0", "3", "Shadow-run", ["4 to 8 weeks next to the SIEM,", "compare every alert"], "above"),
        (660, 58, "#E8743B", "4", "Operate", ["scores feed SIEM triage;", "retrain when traffic drifts"], "below"),
    ]
    for x, y, col, num, title, lines, pos in stops:
        out.append(f'<g transform="translate({x},{y - 8})" filter="url(#sh)"><path d="M0 0 C-4 -9 -14 -14 -14 -24 A14 14 0 0 1 14 -24 C14 -14 4 -9 0 0Z" fill="{col}"/>'
                   f'<circle cx="0" cy="-24" r="8.5" fill="#fff"/><text x="0" y="-20" text-anchor="middle" font-size="11" font-weight="800" fill="{col}">{num}</text></g>')
        ty = y + 34 if pos == "below" else y - 84
        tx = x - 6 if num == "4" else x
        out.append(f'<text x="{tx}" y="{ty}" text-anchor="middle" font-size="11.5" font-weight="700" fill="#0B1F3A">{title}</text>')
        for k, ln in enumerate(lines):
            out.append(f'<text x="{tx}" y="{ty + 13 + k * 11.5}" text-anchor="middle" font-size="9.2" fill="#475569">{ln}</text>')
    out.append('<circle cx="18" cy="112" r="6.5" fill="#fff" stroke="#94A3B8" stroke-width="2.5"/>')
    # finish flag
    out.append('<g transform="translate(694,58)"><line x1="0" y1="0" x2="0" y2="-30" stroke="#0B1F3A" stroke-width="2"/>'
               '<path d="M0 -30 h16 l-4 5 l4 5 h-16z" fill="#E8743B"/></g>')
    out.append("</svg>")
    return "".join(out)


if __name__ == "__main__":
    (IMG / "impact_gauges.svg").write_text(gauges(), encoding="utf-8")
    (IMG / "impact_piles.svg").write_text(piles(), encoding="utf-8")
    (IMG / "impact_industries.svg").write_text(industries(), encoding="utf-8")
    (IMG / "impact_road.svg").write_text(road(), encoding="utf-8")
    print("written")
