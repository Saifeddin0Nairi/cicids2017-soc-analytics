"""Isometric 'value staircase' illustration of the project architecture."""
import base64
import io
import pathlib

from PIL import Image

from iso import Iso, shade, bezier_points
from icons import ICONS

HERE = pathlib.Path(__file__).resolve().parent
IMG = HERE.parent / "img"

W, H = 780, 640
iso = Iso(ox=150, oy=548, unit=16.5)

STEP = 8.6          # distance between stations along -y
SIZE = 6.0          # platform footprint
PAL = ["#22497D", "#0E8F92", "#6A55E0", "#E8743B", "#14284A"]


def dashboard_data_uri():
    im = Image.open(IMG / "dashboard_overview.png").convert("RGB")
    im.thumbnail((900, 900))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=82)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode(), im.size


def station(i):
    sy = -STEP * i
    zt = 0.7 + 0.85 * i
    return 0.0, sy, zt


def platform(i):
    sx, sy, zt = station(i)
    c = PAL[i]
    h = SIZE / 2
    out = [iso.box(sx - h, sy - h, 0, SIZE, SIZE, zt, c, top=shade(c, .82), left=shade(c, -.05),
                   right=shade(c, -.32), edge_glow=shade(c, .55))]
    # inset top plate
    out.append(iso.box(sx - h + .35, sy - h + .35, zt, SIZE - .7, SIZE - .7, .08, c, top=shade(c, .9),
                       left=shade(c, .4), right=shade(c, .2)))
    return "".join(out)


def packets(points, colors, size=.42):
    out = []
    for (x, y, z), col in zip(points, colors):
        out.append(iso.box(x, y, z, size, size, size, col, top=shade(col, .35), right=shade(col, -.3)))
    return "".join(out)


def s1_network():
    sx, sy, zt = station(0)
    out = []
    # three server racks along the back-left edge
    for k, yy in enumerate([sy - 2.5, sy - 1.0, sy + .5]):
        out.append(iso.box(sx - 2.5, yy, zt, 1.3, 1.3, 3.1, "#1E293B", top="#475569", left="#1E293B", right="#0F172A"))
        for r in range(6):
            z = zt + .45 + r * .45
            a = iso.p(sx - 1.2, yy + .25, z)
            b = iso.p(sx - 1.2, yy + 1.0, z)
            col = ["#5FE3D6", "#5FE3D6", "#F3A712", "#5FE3D6", "#E4572E", "#5FE3D6"][(r + k) % 6]
            out.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{col}" '
                       f'stroke-width="1.6" stroke-linecap="round" opacity=".9"/>')
    # router with antennas
    out.append(iso.box(sx + .3, sy + .6, zt, 2.1, 1.5, .55, "#334155", top="#64748B", right="#1E293B"))
    for ax in (.7, 2.0):
        a = iso.p(sx + ax, sy + .9, zt + .55)
        b = iso.p(sx + ax, sy + .9, zt + 1.7)
        out.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#334155" stroke-width="2.2" stroke-linecap="round"/>')
        out.append(f'<circle cx="{b[0]:.1f}" cy="{b[1]:.1f}" r="2.6" fill="#5FE3D6"/>')
    # wifi waves
    wx, wy = iso.p(sx + 1.35, sy + .9, zt + 2.1)
    for r in (8, 14, 20):
        out.append(f'<path d="M{wx - r * .8:.1f},{wy - r * .25:.1f} Q{wx:.1f},{wy - r:.1f} {wx + r * .8:.1f},{wy - r * .25:.1f}" '
                   f'fill="none" stroke="#5FE3D6" stroke-width="1.6" stroke-linecap="round" opacity="{.9 - r / 30:.2f}"/>')
    # raw, mixed packets floating above
    pts = [(sx + 1.8, sy - 2.2, zt + 2.2), (sx + .6, sy - 1.4, zt + 3.0), (sx + 2.2, sy - .6, zt + 3.4),
           (sx - .2, sy - 2.6, zt + 3.9), (sx + 1.2, sy - 2.9, zt + 4.5), (sx + 2.6, sy - 2.0, zt + 4.9)]
    cols = ["#2EB67D", "#E4572E", "#2EB67D", "#2F80ED", "#F3A712", "#2EB67D"]
    out.append(packets(pts, cols))
    return "".join(out)


def s2_clean():
    sx, sy, zt = station(1)
    out = []
    out.append(iso.cylinder(sx - 1.3, sy + .9, zt, 1.35, 2.7, "#0E6E78", top="#5FE3D6", bands=2, band_color="#9FF0E8"))
    # funnel with spout and neat clean rows below
    fx, fy = sx + 1.4, sy - 1.3
    for k in range(3):
        out.append(iso.box(fx - .9, fy - .9, zt + k * .32, 1.8, 1.8, .24, "#00A6A6", top="#B8F1EC", right="#087C80"))
    out.append(iso.cylinder(fx, fy, zt + 1.05, .28, 1.4, "#0E6E78"))
    out.append(iso.cone(fx, fy, zt + 4.3, 1.65, zt + 2.45, .3, "#00A6A6"))
    pts = [(fx - .6, fy - .4, zt + 5.0), (fx + .2, fy + .1, zt + 5.6), (fx - .1, fy - .9, zt + 6.2)]
    out.append(packets(pts, ["#E4572E", "#2F80ED", "#F3A712"], .38))
    return "".join(out)


def s3_analyse():
    sx, sy, zt = station(2)
    out = []
    specs = [(-2.3, 1.2, 1.3, "#8E7BFF"), (-.6, 0.0, 2.3, "#7B61FF"), (1.1, -1.2, 3.3, "#5A4BD1")]
    badges = []
    for dx, dy, h, col in specs:
        out.append(iso.box(sx + dx, sy + dy, zt, 1.5, 1.5, h, col, top=shade(col, .45), right=shade(col, -.3)))
        badges.append(iso.p(sx + dx + .75, sy + dy + .75, zt + h + 1.25))
    icons = ["#i-chart", "#i-search", "#i-tree"]
    for (bx, by), ic in zip(badges, icons):
        out.append(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="15" fill="#fff" stroke="#7B61FF" stroke-width="2" filter="url(#softsh)"/>')
        out.append(f'<use href="{ic}" x="{bx - 9:.1f}" y="{by - 9:.1f}" width="18" height="18" color="#5A4BD1"/>')
    return "".join(out)


def s4_dashboard(img_uri, img_size):
    sx, sy, zt = station(3)
    out = []
    out.append(iso.box(sx - .9, sy - .3, zt, 1.8, 1.4, .16, "#334155", top="#94A3B8"))
    out.append(iso.box(sx - .22, sy + .05, zt + .16, .44, .3, 1.0, "#475569"))
    x0, w, z0, h = sx - 2.75, 5.5, zt + 1.05, 3.25
    yb = sy - .05
    out.append(iso.box(x0, yb, z0, w, .32, h, "#0B1220", top="#334155", left="#0B1220", right="#1E293B"))
    iw, ih = img_size
    m = .14
    out.append(iso.image_on_left_face(img_uri, x0 + m, yb + .32, z0 + m, w - 2 * m, h - 2 * m, iw, ih))
    # screen glare
    a = iso.p(x0 + m, yb + .32, z0 + h - m)
    b = iso.p(x0 + w * .45, yb + .32, z0 + h - m)
    c = iso.p(x0 + w * .18, yb + .32, z0 + m)
    d = iso.p(x0 + m, yb + .32, z0 + m)
    out.append(f'<polygon points="{a[0]:.1f},{a[1]:.1f} {b[0]:.1f},{b[1]:.1f} {c[0]:.1f},{c[1]:.1f} {d[0]:.1f},{d[1]:.1f}" fill="#fff" opacity=".07"/>')
    return "".join(out)


def s5_decide():
    sx, sy, zt = station(4)
    out = []
    # desk with laptop
    out.append(iso.box(sx - 2.2, sy - 1.6, zt, 2.6, 1.6, .9, "#334155", top="#CBD5E1", right="#1E293B"))
    out.append(iso.box(sx - 1.8, sy - 1.3, zt + .9, 1.4, 1.0, .08, "#94A3B8", top="#E2E8F0"))
    out.append(iso.box(sx - 1.8, sy - 1.32, zt + .98, 1.4, .06, .9, "#0B1220", left="#14B8A6"))
    out.append(iso.person(sx + .2, sy + 1.0, zt, body="#14284A", scale=1.25))
    # shield hologram
    hx, hy = iso.p(sx - .2, sy - .2, zt + 6.0)
    out.append(f'<ellipse cx="{hx:.1f}" cy="{hy + 58:.1f}" rx="34" ry="11" fill="#5FE3D6" opacity=".25"/>')
    out.append(f'<path d="M{hx - 30:.1f},{hy + 56:.1f} L{hx - 22:.1f},{hy + 10:.1f} L{hx + 22:.1f},{hy + 10:.1f} L{hx + 30:.1f},{hy + 56:.1f} Z" fill="url(#beam)" opacity=".55"/>')
    out.append(f'<g transform="translate({hx - 27:.1f},{hy - 36:.1f})" filter="url(#glow)">'
               f'<path d="M27 2 L50 10 V28 C50 44 40 54 27 60 C14 54 4 44 4 28 V10 Z" fill="#0B1F3A" stroke="#5FE3D6" stroke-width="2.6"/>'
               f'<path d="M16 31 L24 39 L39 22" fill="none" stroke="#5FE3D6" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></g>')
    return "".join(out)


def stream(i, color):
    """Arc of light between station i and i+1, carrying data particles."""
    sx0, sy0, z0 = station(i)
    sx1, sy1, z1 = station(i + 1)
    p0 = iso.p(sx0 + 2.4, sy0 - SIZE / 2 + .3, z0 + .1)
    p2 = iso.p(sx1 + 2.4, sy1 + SIZE / 2 - .3, z1 + .1)
    p1 = ((p0[0] + p2[0]) / 2 + 30, min(p0[1], p2[1]) - 34)
    d = f"M{p0[0]:.1f},{p0[1]:.1f} Q{p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    out = [f'<path d="{d}" fill="none" stroke="{color}" stroke-width="13" stroke-linecap="round" opacity=".15"/>',
           f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-dasharray="1 6" opacity=".9"/>']
    for k, (x, y) in enumerate(bezier_points(p0, p1, p2, 7)):
        r = 2.0 + (k % 3) * .9
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{color}"/>')
    return "".join(out)


def label(num, color, title, lines, pill, x, y, anchor_pt, align="left", from_bottom=False):
    """Annotation block: numbered badge, title, detail lines, a stat pill and a leader line."""
    out = []
    ax, ay = anchor_pt
    ta = "start" if align == "left" else "end"
    sgn = 1 if align == "left" else -1
    bx = x + sgn * 13
    tx = x + sgn * 32
    py = y + 17 + len(lines) * 14 + 2
    pw = 6.3 * len(pill) + 18
    px = tx if align == "left" else tx - pw
    sx0, sy0 = (px + pw / 2, py + 14) if from_bottom else (bx, y - 4)
    out.append(f'<path d="M{sx0:.1f},{sy0:.1f} L{ax:.1f},{ay:.1f}" stroke="{color}" stroke-width="1.3" stroke-dasharray="2 3" fill="none"/>')
    out.append(f'<circle cx="{ax:.1f}" cy="{ay:.1f}" r="4" fill="#fff" stroke="{color}" stroke-width="2.2"/>')
    out.append(f'<circle cx="{bx:.1f}" cy="{y - 4:.1f}" r="13" fill="{color}" filter="url(#softsh)"/>'
               f'<text x="{bx:.1f}" y="{y + .5:.1f}" text-anchor="middle" font-size="12.5" font-weight="800" fill="#fff">{num}</text>')
    out.append(f'<text x="{tx:.1f}" y="{y:.1f}" text-anchor="{ta}" font-size="14.5" font-weight="700" fill="#0B1F3A">{title}</text>')
    for k, ln in enumerate(lines):
        out.append(f'<text x="{tx:.1f}" y="{y + 17 + k * 14:.1f}" text-anchor="{ta}" font-size="10.8" fill="#475569">{ln}</text>')
    out.append(f'<rect x="{px:.1f}" y="{py - 4:.1f}" width="{pw:.0f}" height="18" rx="9" fill="{shade(color, .85)}"/>'
               f'<text x="{px + pw / 2:.1f}" y="{py + 9:.1f}" text-anchor="middle" font-size="10" font-weight="700" fill="{shade(color, -.25)}">{pill}</text>')
    return "".join(out)


def value_axis():
    """Gradient ruler along the staircase: raw data -> decision (no arrowheads)."""
    a = iso.p(4.6, 3.5, 0)
    b = iso.p(4.6, -4 * STEP - 2.5, 0)
    ang = -30
    out = [f'<defs><linearGradient id="valg" gradientUnits="userSpaceOnUse" x1="{a[0]:.0f}" y1="{a[1]:.0f}" x2="{b[0]:.0f}" y2="{b[1]:.0f}">'
           f'<stop offset="0" stop-color="#2F80ED"/><stop offset=".35" stop-color="#00A6A6"/><stop offset=".65" stop-color="#7B61FF"/>'
           f'<stop offset="1" stop-color="#E8743B"/></linearGradient></defs>',
           f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="url(#valg)" stroke-width="5" stroke-linecap="round" opacity=".85"/>']
    for k in range(5):
        sx, sy, _ = station(k)
        q = iso.p(4.6, sy, 0)
        out.append(f'<circle cx="{q[0]:.1f}" cy="{q[1]:.1f}" r="5.5" fill="#fff" stroke="{PAL[k]}" stroke-width="3"/>')
    m = iso.p(6.0, -.55 * STEP, 0)
    out.append(f'<text transform="translate({m[0]:.1f},{m[1]:.1f}) rotate({ang})" text-anchor="middle" font-size="10" '
               f'font-weight="700" letter-spacing="2.4" fill="#64748B">VALUE RISES AT EVERY STEP</text>')
    return "".join(out)


def build():
    uri, size = dashboard_data_uri()
    defs = """
    <defs>
      <filter id="softsh" x="-30%" y="-30%" width="160%" height="170%"><feDropShadow dx="0" dy="2" stdDeviation="2.2" flood-color="#0B1F3A" flood-opacity=".18"/></filter>
      <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
      <filter id="plsh" x="-20%" y="-20%" width="140%" height="160%"><feGaussianBlur stdDeviation="7"/></filter>
      <linearGradient id="beam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5FE3D6" stop-opacity=".0"/><stop offset="1" stop-color="#5FE3D6" stop-opacity=".9"/></linearGradient>
      <radialGradient id="floor" cx=".5" cy=".5" r=".6"><stop offset="0" stop-color="#E6F7F7"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></radialGradient>
    </defs>"""
    body = []
    fx, fy = iso.p(0, -17, 0)
    body.append(f'<ellipse cx="{fx:.0f}" cy="{fy + 10:.0f}" rx="420" ry="190" fill="url(#floor)"/>')
    body.append(iso.floor_grid(-5, -39, 7, 5, 2, "#CBD5E1", .4))
    body.append(value_axis())
    for i in range(5):
        sx, sy, _ = station(i)
        a = iso.pts((sx - 3 + .6, sy - 3 + .6, 0), (sx + 3 + .9, sy - 3 + .6, 0), (sx + 3 + .9, sy + 3 + .9, 0), (sx - 3 + .6, sy + 3 + .9, 0))
        body.append(f'<polygon points="{a}" fill="#0B1F3A" opacity=".14" filter="url(#plsh)"/>')
    builders = [s1_network, s2_clean, s3_analyse, lambda: s4_dashboard(uri, size), s5_decide]
    for i in reversed(range(5)):          # back to front
        body.append(platform(i))
        body.append(builders[i]())
    for i, col in enumerate(["#2F80ED", "#00A6A6", "#7B61FF", "#E8743B"]):
        body.append(stream(i, col))

    def at(i, dx, dy, dz):
        sx, sy, zt = station(i)
        return iso.p(sx + dx, sy + dy, zt + dz)

    ann = [
        label(1, PAL[0], "Capture", ["Enterprise network, 5 days of", "red-team attacks; CICFlowMeter", "turns packets into flow features"],
              "2.83 M labelled flows", 8, 330, at(0, -2.5, -1.8, 3.3), from_bottom=True),
        label(2, PAL[1], "Clean", ["SQL (DuckDB): merge 8 daily files,", "fix headers, drop Inf / NaN and", "duplicates, derive 6 classes"],
              "2.52 M rows · 81 columns", 430, 540, at(1, 3, 1.5, -1.0)),
        label(3, PAL[2], "Analyse", ["Python notebooks: descriptive,", "diagnostic and predictive tiers", "(pandas, Plotly, scikit-learn)"],
              "300 K sample · 2 models", 330, 205, at(2, -1.5, 1.0, 3.2), "right"),
        label(4, PAL[3], "Visualise", ["Power BI: KPI cards, DAX,", "slicers; SOC Overview and", "Threat Diagnostics pages"],
              "2 pages · 18 visuals", 588, 420, at(3, 3, 1.5, -1.0)),
        label(5, PAL[4], "Decide", ["SOC analyst triages alerts,", "writes hunting rules and", "reports risk to the CISO"],
              "−98.5 % false alerts", 470, 42, at(4, -1.6, -.6, 2.4), "right"),
    ]
    ann.append('<text x="10" y="26" font-size="10.5" font-weight="700" letter-spacing="2.6" fill="#00A6A6">THE DATA JOURNEY</text>'
               '<text x="10" y="54" font-size="24" font-weight="700" font-family="Georgia, serif" fill="#0B1F3A">From packets</text>'
               '<text x="10" y="82" font-size="24" font-weight="700" font-family="Georgia, serif" fill="#0B1F3A">to <tspan font-style="italic" fill="#00A6A6">decisions</tspan></text>'
               '<text x="10" y="104" font-size="10.8" fill="#64748B">Each step refines the data; glowing</text>'
               '<text x="10" y="118" font-size="10.8" fill="#64748B">streams show what moves between them.</text>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" '
           f'viewBox="0 0 {W} {H}" font-family="Segoe UI, sans-serif">{defs.replace("<defs>", "<defs>" + ICONS, 1)}'
           + "".join(body) + "".join(ann) + "</svg>")
    return svg


if __name__ == "__main__":
    (IMG / "architecture_iso.svg").write_text(build(), encoding="utf-8")
    print("written")
