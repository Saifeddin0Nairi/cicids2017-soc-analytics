"""Attack 'fingerprint' radars and the alert pictograms for the model section."""
import math
import pathlib
import random

IMG = pathlib.Path(__file__).resolve().parent.parent / "img"
FONT = 'font-family="Segoe UI, sans-serif"'

# Class means from the 300 K-flow sample (dashboard/data/feature_means_by_attack.csv)
# plus the SYN / ACK flag means reported in notebook 01.
AXES = ["Duration", "Pkts →", "Pkts ←", "Bytes/s", "Pkts/s", "Pkt size", "SYN", "ACK"]
LOG = [True] * 6 + [False, False]
MEANS = {
    "dos":    [50831140.02, 5.69, 4.54, 71328.33, 831.03, 735.4, .006, .547],
    "benign": [12163722.6, 11.14, 12.7, 1611921.39, 53109.48, 116.09, .056, .290],
    "brute":  [7690582.08, 11.1, 16.85, 15196.72, 4391.55, 35.19, .224, .252],
    "web":    [6266415.88, 9.23, 4.37, 114.03, 1933.83, 17.41, .0, .055],
    "botnet": [1457426.17, 8.37, 8.49, 204885.58, 30460.07, 51.72, .017, .369],
    "recon":  [146488.4, 1.03, 1.01, 244802.8, 69625.91, 3.54, .0, .001],
}
COLOR = {"dos": "#E4572E", "benign": "#2EB67D", "brute": "#F3A712", "web": "#7B61FF", "botnet": "#334155", "recon": "#2F80ED"}
HIGHLIGHT = {"dos": [0, 5], "benign": [3], "brute": [6, 2], "web": [3], "botnet": [1, 2], "recon": [0, 4]}


def normalised():
    out = {k: [] for k in MEANS}
    for j in range(len(AXES)):
        vals = {k: (math.log10(v[j]) if LOG[j] else v[j]) for k, v in MEANS.items()}
        lo, hi = min(vals.values()), max(vals.values())
        for k in MEANS:
            out[k].append(.12 + .88 * (vals[k] - lo) / (hi - lo))
    return out


def radar(key, norm):
    W, H = 230, 186
    cx, cy, R = 115, 94, 60
    col = COLOR[key]
    n = len(AXES)

    def pt(i, r):
        a = -math.pi / 2 + 2 * math.pi * i / n
        return cx + R * r * math.cos(a), cy + R * r * math.sin(a)

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" {FONT}>']
    for lvl in (.25, .5, .75, 1):
        pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in (pt(i, lvl) for i in range(n)))
        out.append(f'<polygon points="{pts}" fill="{"#F8FAFC" if lvl == 1 else "none"}" stroke="#E2E8F0" stroke-width="1"/>')
    for i in range(n):
        x, y = pt(i, 1)
        out.append(f'<line x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}" stroke="#E2E8F0"/>')
    if key != "benign":
        pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in (pt(i, norm["benign"][i]) for i in range(n)))
        out.append(f'<polygon points="{pts}" fill="none" stroke="#94A3B8" stroke-width="1.3" stroke-dasharray="3 3"/>')
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in (pt(i, norm[key][i]) for i in range(n)))
    out.append(f'<polygon points="{pts}" fill="{col}" fill-opacity=".22" stroke="{col}" stroke-width="2.2" stroke-linejoin="round"/>')
    for i in range(n):
        x, y = pt(i, norm[key][i])
        if i in HIGHLIGHT[key]:
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7.5" fill="{col}" fill-opacity=".18"/>')
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.6" fill="{col}" stroke="#fff" stroke-width="1.4"/>')
        else:
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.1" fill="{col}"/>')
    for i, name in enumerate(AXES):
        x, y = pt(i, 1.2)
        ca = math.cos(-math.pi / 2 + 2 * math.pi * i / n)
        anchor = "middle" if abs(ca) < .3 else ("start" if ca > 0 else "end")
        hl = i in HIGHLIGHT[key]
        out.append(f'<text x="{x:.1f}" y="{y + 3:.1f}" text-anchor="{anchor}" font-size="{9 if hl else 8.4}" '
                   f'font-weight="{700 if hl else 400}" fill="{col if hl else "#64748B"}">{name}</text>')
    out.append("</svg>")
    return "".join(out)


BELL = ('<path d="M6 1.2C3.7 1.2 2.6 3.1 2.6 5.3V7.8L1.3 9.3H10.7L9.4 7.8V5.3C9.4 3.1 8.3 1.2 6 1.2Z'
        'M4.7 10.1A1.3 1.3 0 0 0 7.3 10.1Z"/>')
BUG = ('<ellipse cx="6" cy="6.8" rx="2.9" ry="3.6"/><circle cx="6" cy="2.4" r="1.6"/>'
       '<path d="M2.6 5.2L.8 4.2M2.6 7.2H.6M2.8 9.2L1 10.4M9.4 5.2L11.2 4.2M9.4 7.2H11.4M9.2 9.2L11 10.4" '
       'stroke-width="1.1" stroke-linecap="round"/>')


def alerts():
    W, H = 720, 300
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" {FONT}>',
           '<defs><filter id="sh" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="2" stdDeviation="2.5" '
           'flood-color="#0B1F3A" flood-opacity=".12"/></filter></defs>']
    panels = [
        (8, "Logistic regression", "BASELINE", 53, 31, "#64748B",
         ["false alerts in every 200:", "one alert in four sends an analyst", "after nothing"]),
        (368, "Random forest", "SELECTED", 1, 4, "#00A6A6",
         ["false alert in every 200: analysts", "can trust almost every alarm", "the model raises"]),
    ]
    for x0, name, tag, n_false, n_miss, tagc, lines in panels:
        out.append(f'<rect x="{x0}" y="4" width="344" height="290" rx="14" fill="#fff" stroke="#E2E8F0" filter="url(#sh)"/>')
        out.append(f'<text x="{x0 + 16}" y="30" font-size="14" font-weight="700" font-family="Georgia, serif" fill="#0B1F3A">{name}</text>')
        tw = 7.2 * len(tag) + 16
        out.append(f'<rect x="{x0 + 328 - tw:.0f}" y="16" width="{tw:.0f}" height="19" rx="9.5" fill="{tagc}"/>'
                   f'<text x="{x0 + 328 - tw / 2:.0f}" y="29" text-anchor="middle" font-size="9.5" font-weight="700" letter-spacing="1.2" fill="#fff">{tag}</text>')
        out.append(f'<text x="{x0 + 16}" y="50" font-size="9.4" font-weight="700" letter-spacing="1.4" fill="#94A3B8">200 ALERTS RAISED ON UNSEEN TRAFFIC</text>')
        rnd = random.Random(5 if n_false > 1 else 8)
        false_idx = set(rnd.sample(range(200), n_false))
        for k in range(200):
            r, c = divmod(k, 20)
            fx, fy = x0 + 16 + c * 15.6, 60 + r * 13.6
            colr = "#E4572E" if k in false_idx else "#0B1F3A"
            op = "1" if k in false_idx else ".82"
            out.append(f'<g transform="translate({fx:.1f},{fy:.1f})" fill="{colr}" fill-opacity="{op}">{BELL}</g>')
        # big number + explanation
        out.append(f'<text x="{x0 + 16}" y="228" font-size="30" font-weight="700" font-family="Georgia, serif" fill="#E4572E">{n_false}</text>')
        nx = x0 + 16 + (36 if n_false > 9 else 20)
        for i, ln in enumerate(lines):
            out.append(f'<text x="{nx + 8}" y="{208 + i * 12.5}" font-size="10" fill="#334155">{ln}</text>')
        # missed attacks strip
        out.append(f'<line x1="{x0 + 16}" y1="244" x2="{x0 + 328}" y2="244" stroke="#EEF2F6"/>')
        out.append(f'<text x="{x0 + 16}" y="261" font-size="9.4" font-weight="700" letter-spacing="1.2" fill="#94A3B8">REAL ATTACKS MISSED, PER 1,000</text>')
        out.append(f'<text x="{x0 + 328}" y="262" text-anchor="end" font-size="15" font-weight="700" font-family="Georgia, serif" fill="#0B1F3A">{n_miss}</text>')
        for k in range(n_miss):
            r, c = divmod(k, 31)
            out.append(f'<g transform="translate({x0 + 16 + c * 10:.1f},{268 + r * 12:.1f}) scale(.7)" fill="#E4572E" stroke="#E4572E">{BUG}</g>')
    out.append("</svg>")
    return "".join(out)



IMPORTANCE = [  # Random forest Gini importance, notebook 01 (verified re-run)
    ("Average packet size", "average_packet_size", .0655, "size"),
    ("Reply packet size, spread", "bwd_packet_length_std", .0639, "reply"),
    ("Reply packet size, mean", "bwd_packet_length_mean", .0529, "reply"),
    ("Destination port", "destination_port", .0495, "port"),
    ("Packet size variance", "packet_length_variance", .0476, "size"),
    ("Reply segment size, avg", "avg_bwd_segment_size", .0458, "reply"),
    ("Largest packet", "max_packet_length", .0446, "size"),
    ("Packet size, mean", "packet_length_mean", .0441, "size"),
    ("Total reply bytes", "total_length_of_bwd_packets", .0419, "reply"),
    ("Largest reply packet", "bwd_packet_length_max", .0386, "reply"),
]
FAM = {"size": ("#0B3B5C", "packet size"), "reply": ("#00A6A6", "server replies"), "port": ("#E4572E", "service / port")}


def importance():
    W, H = 360, 262
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" {FONT}>']
    x0, x1 = 150, 318
    scale = (x1 - x0) / .07
    for t in (0, .02, .04, .06):
        x = x0 + t * scale
        out.append(f'<line x1="{x:.1f}" y1="30" x2="{x:.1f}" y2="228" stroke="#EEF2F6"/>'
                   f'<text x="{x:.1f}" y="242" text-anchor="middle" font-size="8.4" fill="#94A3B8">{t:.2f}</text>')
    out.append(f'<text x="{(x0 + x1) / 2:.0f}" y="256" text-anchor="middle" font-size="8.6" fill="#64748B">Gini importance (share of the forest\'s decisions)</text>')
    for i, (lab, raw, v, fam) in enumerate(IMPORTANCE):
        y = 40 + i * 19.6
        col = FAM[fam][0]
        out.append(f'<text x="{x0 - 10}" y="{y + 3.5:.1f}" text-anchor="end" font-size="9.6" fill="#1E293B">{lab}</text>')
        xe = x0 + v * scale
        out.append(f'<line x1="{x0}" y1="{y:.1f}" x2="{xe:.1f}" y2="{y:.1f}" stroke="{col}" stroke-width="3" stroke-linecap="round" opacity=".85"/>')
        out.append(f'<circle cx="{xe:.1f}" cy="{y:.1f}" r="5.2" fill="{col}"/>')
        out.append(f'<text x="{xe + 9:.1f}" y="{y + 3.3:.1f}" font-size="8.6" font-weight="700" fill="{col}">{v:.3f}</text>')
    lx = 6
    for k, (fam, (col, name)) in enumerate(FAM.items()):
        out.append(f'<circle cx="{lx + 5}" cy="12" r="4.5" fill="{col}"/><text x="{lx + 13}" y="15.5" font-size="9.2" fill="#334155">{name}</text>')
        lx += 13 + 6.2 * len(name) + 16
    out.append("</svg>")
    return "".join(out)

if __name__ == "__main__":
    norm = normalised()
    for key in MEANS:
        (IMG / f"radar_{key}.svg").write_text(radar(key, norm), encoding="utf-8")
    (IMG / "alerts_pictogram.svg").write_text(alerts(), encoding="utf-8")
    (IMG / "feature_importance.svg").write_text(importance(), encoding="utf-8")
    print("written")
