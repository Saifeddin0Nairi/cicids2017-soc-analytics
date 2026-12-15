"""Data-page illustrations: a 3D data funnel and a 1,000-flow pictogram."""
import pathlib
import random

from iso import shade

IMG = pathlib.Path(__file__).resolve().parent.parent / "img"
FONT = 'font-family="Segoe UI, sans-serif"'

DEFS = """<defs>
  <filter id="sh" x="-20%" y="-20%" width="140%" height="160%"><feDropShadow dx="0" dy="3" stdDeviation="3" flood-color="#0B1F3A" flood-opacity=".18"/></filter>
  <filter id="blur6"><feGaussianBlur stdDeviation="6"/></filter>
</defs>"""


def band(cx, y0, r0, y1, r1, color, k=.22):
    """Front surface of a truncated cone between two horizontal ellipses."""
    gid = f"bg{y0}"
    e0, e1 = r0 * k, r1 * k
    return (f'<defs><linearGradient id="{gid}" x1="0" x2="1"><stop offset="0" stop-color="{shade(color, .25)}"/>'
            f'<stop offset=".45" stop-color="{color}"/><stop offset="1" stop-color="{shade(color, -.45)}"/></linearGradient></defs>'
            f'<path d="M{cx - r0},{y0} L{cx - r1},{y1} A{r1},{e1} 0 0 0 {cx + r1},{y1} L{cx + r0},{y0} '
            f'A{r0},{e0} 0 0 1 {cx - r0},{y0} Z" fill="url(#{gid})"/>'
            f'<path d="M{cx - r1},{y1} A{r1},{e1} 0 0 0 {cx + r1},{y1}" fill="none" stroke="#fff" stroke-width="1.6" opacity=".55"/>')


def cylinder(cx, ytop, r, h, color, k=.3):
    e = r * k
    gid = f"cy{cx}"
    return (f'<defs><linearGradient id="{gid}" x1="0" x2="1"><stop offset="0" stop-color="{shade(color, .2)}"/>'
            f'<stop offset=".5" stop-color="{color}"/><stop offset="1" stop-color="{shade(color, -.45)}"/></linearGradient></defs>'
            f'<path d="M{cx - r},{ytop} L{cx - r},{ytop + h} A{r},{e} 0 0 0 {cx + r},{ytop + h} L{cx + r},{ytop} Z" fill="url(#{gid})"/>'
            f'<path d="M{cx - r},{ytop + h * .5} A{r},{e} 0 0 0 {cx + r},{ytop + h * .5}" fill="none" stroke="#fff" stroke-width="1.4" opacity=".45"/>'
            f'<ellipse cx="{cx}" cy="{ytop}" rx="{r}" ry="{e}" fill="{shade(color, .55)}"/>')


def funnel():
    W, H = 720, 372
    cx = 205
    ys = [62, 118, 170, 216, 252]
    rs = [176, 148, 98, 64, 26]
    cols = ["#22497D", "#0E8F92", "#6A55E0", "#E8743B"]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" {FONT}>', DEFS]
    # floor shadow
    out.append(f'<ellipse cx="{cx}" cy="350" rx="170" ry="14" fill="#0B1F3A" opacity=".12" filter="url(#blur6)"/>')
    # funnel opening (back rim + dark inside)
    out.append(f'<ellipse cx="{cx}" cy="{ys[0]}" rx="{rs[0]}" ry="{rs[0] * .22}" fill="#0B1F3A"/>')
    out.append(f'<ellipse cx="{cx}" cy="{ys[0] + 4}" rx="{rs[0] - 10}" ry="{rs[0] * .22 - 5}" fill="#132C52"/>')
    # raw multicolour particles pouring in
    rnd = random.Random(7)
    pal = ["#2EB67D"] * 7 + ["#E4572E", "#E4572E", "#2F80ED", "#F3A712", "#7B61FF"]
    for _ in range(85):
        x = cx + rnd.uniform(-1, 1) * rnd.uniform(.2, 1) * 150
        y = rnd.uniform(4, ys[0] + 4)
        if abs(x - cx) / 160 > (1 - (y - 4) / 120):
            continue
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rnd.uniform(2.2, 4.2):.1f}" fill="{rnd.choice(pal)}" opacity=".92"/>')
    for i in range(4):
        out.append(band(cx, ys[i], rs[i], ys[i + 1], rs[i + 1], cols[i]))
    # front rim of opening
    out.append(f'<path d="M{cx - rs[0]},{ys[0]} A{rs[0]},{rs[0] * .22} 0 0 0 {cx + rs[0]},{ys[0]}" fill="none" stroke="#5FE3D6" stroke-width="2.5"/>')
    # spout split into train / test silos
    sp = ys[4]
    out.append(f'<path d="M{cx},{sp} C{cx},{sp + 22} {cx - 70},{sp + 10} {cx - 78},{sp + 44}" fill="none" stroke="#E8743B" stroke-width="7" stroke-linecap="round" opacity=".35"/>')
    out.append(f'<path d="M{cx},{sp} C{cx},{sp + 22} {cx + 70},{sp + 10} {cx + 78},{sp + 44}" fill="none" stroke="#E8743B" stroke-width="5" stroke-linecap="round" opacity=".35"/>')
    for t in (.25, .5, .75):
        for sgn, r in ((-1, 3.6), (1, 3.0)):
            x = (1 - t) ** 3 * cx + 3 * (1 - t) ** 2 * t * cx + 3 * (1 - t) * t ** 2 * (cx + sgn * 70) + t ** 3 * (cx + sgn * 78)
            y = (1 - t) ** 3 * sp + 3 * (1 - t) ** 2 * t * (sp + 22) + 3 * (1 - t) * t ** 2 * (sp + 10) + t ** 3 * (sp + 44)
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="#E8743B"/>')
    out.append(cylinder(cx - 82, 300, 44, 40, "#E8743B"))
    out.append(cylinder(cx + 82, 312, 26, 28, "#F3A712"))
    out.append(f'<text x="{cx - 82}" y="327" text-anchor="middle" font-size="11.5" font-weight="800" fill="#fff">TRAIN</text>')
    out.append(f'<text x="{cx + 82}" y="331" text-anchor="middle" font-size="9.5" font-weight="800" fill="#fff">TEST</text>')
    # stage annotations on the right
    stages = [
        ("2.83 M", "Raw flows", "8 daily CICFlowMeter CSV files, messy headers"),
        ("2.52 M", "Cleaned", "duplicates, Inf / NaN removed, 6 classes labelled"),
        ("300 K", "Stratified sample", "12 % of the data, class shares preserved"),
        ("225 K · 75 K", "Train / test split", "stratified 75 / 25, same class mix in both"),
    ]
    tops = [46, 118, 190, 262]
    for i, (num, title, sub) in enumerate(stages):
        ym = (ys[i] + ys[i + 1]) / 2
        xe = cx + (rs[i] + rs[i + 1]) / 2 + 6
        ty = tops[i]
        out.append(f'<path d="M{xe:.0f},{ym:.0f} C{xe + 40:.0f},{ym:.0f} {400:.0f},{ty + 22:.0f} 428,{ty + 22:.0f}" fill="none" '
                   f'stroke="{cols[i]}" stroke-width="1.4" stroke-dasharray="2 3"/>')
        out.append(f'<circle cx="{xe:.0f}" cy="{ym:.0f}" r="3.8" fill="#fff" stroke="{cols[i]}" stroke-width="2"/>')
        out.append(f'<rect x="432" y="{ty}" width="276" height="50" rx="12" fill="#fff" stroke="{shade(cols[i], .7)}" filter="url(#sh)"/>'
                   f'<rect x="432" y="{ty}" width="7" height="50" rx="3.5" fill="{cols[i]}"/>')
        out.append(f'<text x="450" y="{ty + 22}" font-size="18" font-weight="700" font-family="Georgia, serif" fill="{cols[i]}">{num}</text>')
        tw = 11 * len(num) + 456
        out.append(f'<text x="{tw}" y="{ty + 21}" font-size="12" font-weight="700" fill="#0B1F3A">{title}</text>')
        out.append(f'<text x="450" y="{ty + 40}" font-size="10.4" fill="#5B6B7F">{sub}</text>')
    # shrink tags on the left
    out.append("</svg>")
    return "".join(out)


def waffle():
    W, H = 720, 232
    counts = [("Benign", 831, "#2EB67D"), ("DoS / DDoS", 128, "#E4572E"), ("Port scan", 36, "#2F80ED"),
              ("Brute force", 3, "#F3A712"), ("Web attack", 1, "#7B61FF"), ("Botnet", 1, "#334155")]
    cols_n, rows_n, cell, gap = 50, 20, 7.4, 1.8
    pitch = cell + gap
    x0, y0 = 6, 26
    seq = [c for name, n, c in counts for _ in range(n)]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" {FONT}>', DEFS]
    out.append('<text x="6" y="13" font-size="10" font-weight="700" letter-spacing="2" fill="#64748B">IF 1,000 FLOWS CROSSED THE NETWORK…</text>')
    for k, c in enumerate(seq):
        col, row = divmod(k, rows_n)
        out.append(f'<rect x="{x0 + col * pitch:.1f}" y="{y0 + row * pitch:.1f}" width="{cell}" height="{cell}" rx="1.8" fill="{c}"/>')
    # ring around the five rare flows (last column, last five rows)
    rx0 = x0 + 49 * pitch - 2.2
    ry0 = y0 + 15 * pitch - 2.2
    out.append(f'<rect x="{rx0:.1f}" y="{ry0:.1f}" width="{cell + 4.4:.1f}" height="{5 * pitch + 2.6:.1f}" rx="3" fill="none" stroke="#0B1F3A" stroke-width="1.6"/>')
    # zoom bubble
    bx, by, br = 532, 150, 40
    out.append(f'<path d="M{rx0 + cell + 4.4:.1f},{ry0 + 2:.1f} L{bx - br * .82:.1f},{by - br * .57:.1f} M{rx0 + cell + 4.4:.1f},{ry0 + 5 * pitch:.1f} '
               f'L{bx - br * .82:.1f},{by + br * .57:.1f}" stroke="#0B1F3A" stroke-width="1" stroke-dasharray="2 2.5" fill="none"/>')
    out.append(f'<circle cx="{bx}" cy="{by}" r="{br}" fill="#fff" stroke="#0B1F3A" stroke-width="3" filter="url(#sh)"/>')
    big = [("#F3A712", "BF"), ("#F3A712", "BF"), ("#F3A712", "BF"), ("#7B61FF", "WEB"), ("#334155", "BOT")]
    s_ = 15
    for k, (c, t) in enumerate(big):
        cx = bx - 2 * (s_ + 2.5) + k * (s_ + 2.5) - s_ / 2 + (s_ + 2.5) / 2 - 1
        out.append(f'<rect x="{cx:.1f}" y="{by - 13:.1f}" width="{s_}" height="{s_}" rx="3.5" fill="{c}"/>')
    out.append(f'<text x="{bx}" y="{by + 18}" text-anchor="middle" font-size="9.5" font-weight="800" fill="#0B1F3A">5 in 1,000</text>')
    out.append(f'<line x1="{bx + br * .72:.1f}" y1="{by + br * .72:.1f}" x2="{bx + br * 1.12:.1f}" y2="{by + br * 1.12:.1f}" stroke="#0B1F3A" stroke-width="7" stroke-linecap="round"/>')
    # legend
    lx = 590
    out.append(f'<text x="{lx}" y="38" font-size="11.5" font-weight="700" fill="#0B1F3A">Per 1,000 flows</text>')
    for i, (name, n, c) in enumerate(counts):
        y = 60 + i * 20
        out.append(f'<rect x="{lx}" y="{y - 10}" width="12" height="12" rx="3" fill="{c}"/>'
                   f'<text x="{lx + 19}" y="{y}" font-size="11" fill="#1E293B">{name}</text>'
                   f'<text x="{lx + 124}" y="{y}" text-anchor="end" font-size="11.5" font-weight="700" font-family="Georgia, serif" fill="#0B1F3A">{n}</text>')
    out.append(f'<text x="{lx}" y="196" font-size="9.8" fill="#5B6B7F">The three rarest families</text>'
               f'<text x="{lx}" y="209" font-size="9.8" fill="#5B6B7F">fit in <tspan font-weight="700" fill="#E4572E">5 squares</tspan>: easy</text>'
               f'<text x="{lx}" y="222" font-size="9.8" fill="#5B6B7F">to miss, costly to ignore.</text>')
    out.append("</svg>")
    return "".join(out)


if __name__ == "__main__":
    (IMG / "data_funnel.svg").write_text(funnel(), encoding="utf-8")
    (IMG / "class_waffle.svg").write_text(waffle(), encoding="utf-8")
    print("written")
