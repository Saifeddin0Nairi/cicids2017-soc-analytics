"""Cover radar and the 'what is a flow?' isometric explainer."""
import math
import pathlib
import random

from iso import Iso, shade

IMG = pathlib.Path(__file__).resolve().parent.parent / "img"
FONT = 'font-family="Segoe UI, sans-serif"'
TEAL = "#5FE3D6"


# --------------------------------------------------------------------------- radar
def radar():
    W, H = 480, 420
    cx, cy, R = 240, 210, 182
    rnd = random.Random(11)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" {FONT}>',
           '<defs><radialGradient id="rg" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#5FE3D6" stop-opacity=".16"/>'
           '<stop offset=".7" stop-color="#5FE3D6" stop-opacity=".05"/><stop offset="1" stop-color="#5FE3D6" stop-opacity="0"/></radialGradient>'
           '<filter id="gl" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="2.2" result="b"/>'
           '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
           f'<path id="arc" d="M{cx - R - 12},{cy} A{R + 12},{R + 12} 0 0 1 {cx + R + 12},{cy}"/></defs>']
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="url(#rg)"/>')
    for k in range(1, 5):
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{R * k / 4:.1f}" fill="none" stroke="{TEAL}" stroke-opacity="{.14 + .05 * k:.2f}" stroke-width="{1 if k < 4 else 1.6}"/>')
    out.append(f'<path d="M{cx - R},{cy} H{cx + R} M{cx},{cy - R} V{cy + R}" stroke="{TEAL}" stroke-opacity=".16"/>')
    for d in range(0, 360, 5):
        a = math.radians(d)
        r0 = R - (9 if d % 30 == 0 else 4)
        out.append(f'<line x1="{cx + r0 * math.cos(a):.1f}" y1="{cy + r0 * math.sin(a):.1f}" x2="{cx + R * math.cos(a):.1f}" '
                   f'y2="{cy + R * math.sin(a):.1f}" stroke="{TEAL}" stroke-opacity="{.6 if d % 30 == 0 else .3}"/>')
    # sweep: trailing wedges fading out behind the beam
    lead = -28.0
    for k in range(48):
        a1 = math.radians(lead - k * 1.25)
        a0 = math.radians(lead - (k + 1) * 1.25)
        op = .34 * (1 - k / 48) ** 1.6
        out.append(f'<path d="M{cx},{cy} L{cx + R * math.cos(a0):.1f},{cy + R * math.sin(a0):.1f} A{R},{R} 0 0 1 '
                   f'{cx + R * math.cos(a1):.1f},{cy + R * math.sin(a1):.1f} Z" fill="{TEAL}" fill-opacity="{op:.3f}"/>')
    la = math.radians(lead)
    out.append(f'<line x1="{cx}" y1="{cy}" x2="{cx + R * math.cos(la):.1f}" y2="{cy + R * math.sin(la):.1f}" stroke="{TEAL}" stroke-width="2.4" filter="url(#gl)"/>')

    def in_sweep(ang):
        d = (lead - ang) % 360
        return d < 60

    pops = [("#2EB67D", 150, 1.6, .5), ("#E4572E", 26, 2.3, .85), ("#4C9AFF", 9, 2.3, .9),
            ("#F3A712", 3, 2.4, .95), ("#A28BFF", 2, 2.4, .95), ("#CBD5E1", 2, 2.4, .95)]
    for col, n, r, op in pops:
        for _ in range(n):
            ang = rnd.uniform(0, 360)
            rr = R * math.sqrt(rnd.uniform(.02, .92))
            x, y = cx + rr * math.cos(math.radians(ang)), cy + rr * math.sin(math.radians(ang))
            lit = in_sweep(ang)
            o = min(1, op + (.4 if lit else 0))
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r + (.5 if lit else 0):.1f}" fill="{col}" fill-opacity="{o:.2f}"/>')
    blips = [(-46, .66, "#E4572E", "DoS · :80 · 51 s", 1), (162, .46, "#4C9AFF", "Port scan · 0.15 s", -1),
             (104, .40, "#F3A712", "Brute force · :21 / :22", 1), (228, .42, "#CBD5E1", "Botnet · :8080", -1)]
    for ang, rr, col, txt, side in blips:
        a = math.radians(ang)
        x, y = cx + R * rr * math.cos(a), cy + R * rr * math.sin(a)
        for k, (rad, op) in enumerate(((15, .14), (10, .26), (5.5, .5))):
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rad}" fill="none" stroke="{col}" stroke-opacity="{op}" stroke-width="1.4"/>')
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.6" fill="{col}" filter="url(#gl)"/>')
        tw = 6.1 * len(txt) + 16
        tx = x + 18 if side > 0 else x - 18 - tw
        out.append(f'<line x1="{x + (5 if side > 0 else -5):.1f}" y1="{y:.1f}" x2="{tx if side > 0 else tx + tw:.1f}" y2="{y - 10:.1f}" stroke="{col}" stroke-opacity=".7"/>')
        out.append(f'<rect x="{tx:.1f}" y="{y - 21:.1f}" width="{tw:.0f}" height="20" rx="10" fill="#0B1F3A" fill-opacity=".85" stroke="{col}" stroke-width="1.1"/>'
                   f'<text x="{tx + tw / 2:.1f}" y="{y - 7:.1f}" text-anchor="middle" font-size="10" font-weight="600" fill="#E2E8F0" '
                   f'font-family="Consolas, monospace">{txt}</text>')
    # centre: shield
    out.append(f'<g transform="translate({cx - 13},{cy - 15}) scale(.5)" filter="url(#gl)"><path d="M27 2 L50 10 V28 C50 44 40 54 27 60 C14 54 4 44 4 28 V10 Z" '
               f'fill="#0B1F3A" stroke="{TEAL}" stroke-width="3.4"/><path d="M16 31 L24 39 L39 22" fill="none" stroke="{TEAL}" stroke-width="5" '
               f'stroke-linecap="round" stroke-linejoin="round"/></g>')
    out.append(f'<text font-size="10" font-weight="700" letter-spacing="3.2" fill="{TEAL}" fill-opacity=".85">'
               f'<textPath href="#arc" startOffset="50%" text-anchor="middle">2,520,691 FLOWS · 6 CLASSES · 81 FEATURES</textPath></text>')
    out.append("</svg>")
    return "".join(out)


# ------------------------------------------------------------------- flow explainer
def laptop(iso, x, y):
    out = [iso.box(x, y, 0, 3.4, 2.6, .22, "#CBD5E1", top="#E2E8F0", right="#94A3B8")]
    # keyboard hint
    out.append(f'<polygon points="{iso.pts((x + .9, y + .35, .23), (x + 3.0, y + .35, .23), (x + 3.0, y + 2.2, .23), (x + .9, y + 2.2, .23))}" fill="#CBD5E1"/>')
    # screen standing on the -x edge; visible face is its +x face
    out.append(iso.box(x, y, .22, .16, 2.6, 2.3, "#334155", right="#1E293B", top="#475569"))
    sx = x + .16
    out.append(f'<polygon points="{iso.pts((sx, y + .18, .42), (sx, y + 2.42, .42), (sx, y + 2.42, 2.36), (sx, y + .18, 2.36))}" fill="#12325A"/>')
    for k, (c, w) in enumerate((("#5FE3D6", 1.5), ("#4C9AFF", 1.1), ("#F3A712", .7), ("#5FE3D6", 1.3))):
        z = 2.0 - k * .38
        out.append(f'<line x1="{iso.p(sx, y + .45, z)[0]:.1f}" y1="{iso.p(sx, y + .45, z)[1]:.1f}" x2="{iso.p(sx, y + .45 + w, z)[0]:.1f}" '
                   f'y2="{iso.p(sx, y + .45 + w, z)[1]:.1f}" stroke="{c}" stroke-width="2" stroke-linecap="round"/>')
    return "".join(out)


def server(iso, x, y):
    out = [iso.box(x, y, 0, 2.8, 2.8, 6.2, "#1E2B45", top="#3B4C6B", right="#141E33")]
    for k in range(1, 7):
        z = k * .95 - .3
        # left face (+y side) slot lines and LEDs
        a, b = iso.p(x + .25, y + 2.8, z), iso.p(x + 2.55, y + 2.8, z)
        out.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#5FE3D6" stroke-opacity=".55" stroke-width="1.6"/>')
        led = iso.p(x + 2.35, y + 2.8, z + .3)
        out.append(f'<circle cx="{led[0]:.1f}" cy="{led[1]:.1f}" r="1.6" fill="{"#2EB67D" if k % 3 else "#F3A712"}"/>')
        c1, c2 = iso.p(x + 2.8, y + 2.5, z), iso.p(x + 2.8, y + .3, z)
        out.append(f'<line x1="{c1[0]:.1f}" y1="{c1[1]:.1f}" x2="{c2[0]:.1f}" y2="{c2[1]:.1f}" stroke="#5FE3D6" stroke-opacity=".25" stroke-width="1.2"/>')
    return "".join(out)


def flow():
    W, H = 440, 340
    iso = Iso(ox=132, oy=258, unit=12.5)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" {FONT}>',
           '<defs><filter id="sh" x="-20%" y="-20%" width="140%" height="160%"><feDropShadow dx="0" dy="3" stdDeviation="3" flood-color="#0B1F3A" flood-opacity=".18"/></filter>'
           '<filter id="bl"><feGaussianBlur stdDeviation="5"/></filter>'
           '<linearGradient id="beam2" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#00A6A6" stop-opacity=".45"/><stop offset="1" stop-color="#00A6A6" stop-opacity="0"/></linearGradient></defs>']
    # floor
    out.append(f'<polygon points="{iso.pts((-1.5, 4.5, 0), (5.5, 4.5, 0), (5.5, -20, 0), (-1.5, -20, 0))}" fill="#F1F7FA"/>')
    for v in range(-20, 5, 2):
        a, b = iso.p(-1.5, v, 0), iso.p(5.5, v, 0)
        out.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#DCE6EE" stroke-width=".8"/>')
    # lane
    out.append(f'<polygon points="{iso.pts((.3, -.4, .01), (3.9, -.4, .01), (3.9, -14.6, .01), (.3, -14.6, .01))}" fill="#DDF3F3"/>')
    a, b = iso.p(2.1, -.6, .02), iso.p(2.1, -14.4, .02)
    out.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#fff" stroke-width="2" stroke-dasharray="6 5"/>')
    # objects in painter's order (far to near)
    out.append(server(iso, .6, -18.2))
    fwd = [-13.2, -11.0, -9.4, -5.6, -3.4, -1.6]
    bwd = [-12.4, -10.2, -6.6, -4.4, -2.4]
    packets = [(0.75, y, "#2F80ED") for y in fwd] + [(2.55, y, "#00A6A6") for y in bwd]
    behind = sorted([p for p in packets if p[1] < -8], key=lambda q: q[0] + q[1])
    front = sorted([p for p in packets if p[1] >= -8], key=lambda q: q[0] + q[1])
    for x, y, c in behind:
        out.append(iso.box(x, y, .02, .8, .8, .8, c))
    # scanner arch at y = -8
    ya = -8.0
    out.append(iso.box(.05, ya - .35, 0, .35, .35, 3.6, "#0B1F3A"))
    out.append(f'<polygon points="{iso.pts((.4, ya, .05), (3.85, ya, .05), (3.85, ya, 3.6), (.4, ya, 3.6))}" fill="#00A6A6" fill-opacity=".16"/>')
    for z in (.9, 1.8, 2.7):
        a, b = iso.p(.4, ya, z), iso.p(3.85, ya, z)
        out.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#00A6A6" stroke-opacity=".45" stroke-width="1"/>')
    for x, y, c in front[:0]:
        pass
    out.append(iso.box(3.85, ya - .35, 0, .35, .35, 3.6, "#0B1F3A"))
    out.append(iso.box(.05, ya - .35, 3.6, 4.15, .35, .4, "#0B1F3A", edge_glow="#5FE3D6"))
    for x, y, c in front:
        out.append(iso.box(x, y, .02, .8, .8, .8, c))
    out.append(laptop(iso, .4, .9))
    # beam from arch to the record card
    top_mid = iso.p(2.1, ya - .2, 4.0)
    card_x, card_y, card_w, card_h = 8, 8, 222, 122
    out.append(f'<polygon points="{top_mid[0] - 30:.1f},{top_mid[1] - 18:.1f} {top_mid[0] + 18:.1f},{top_mid[1] - 18:.1f} '
               f'{card_x + card_w - 18},{card_y + card_h} {card_x + card_w - 92},{card_y + card_h}" fill="url(#beam2)"/>')
    # record card
    out.append(f'<rect x="{card_x}" y="{card_y}" width="{card_w}" height="{card_h}" rx="12" fill="#fff" stroke="#BFE7E7" filter="url(#sh)"/>')
    out.append(f'<rect x="{card_x}" y="{card_y}" width="{card_w}" height="24" rx="12" fill="#0B1F3A"/><rect x="{card_x}" y="{card_y + 12}" width="{card_w}" height="12" fill="#0B1F3A"/>')
    out.append(f'<text x="{card_x + 12}" y="{card_y + 16}" font-size="10" font-weight="700" letter-spacing="1.4" fill="#5FE3D6">ONE FLOW = ONE ROW</text>')
    out.append(f'<text x="{card_x + 4}" y="{card_y + card_h + 14}" font-size="8.6" font-style="italic" fill="#64748B">values: the average benign flow of the sample</text>')
    fields = [("Duration", "12.2 s"), ("Packets →", "11.1"), ("Packets ←", "12.7"),
              ("Bytes / s", "1.6 M"), ("Mean size", "116 B"), ("Flags", "SYN · ACK")]
    for k, (n, v) in enumerate(fields):
        col, row = k % 2, k // 2
        fx = card_x + 14 + col * 108
        fy = card_y + 44 + row * 26
        out.append(f'<text x="{fx}" y="{fy}" font-size="8.6" fill="#64748B">{n}</text>'
                   f'<text x="{fx}" y="{fy + 12}" font-size="11" font-weight="700" fill="#0B1F3A" font-family="Consolas, monospace">{v}</text>')
    # scanner tag
    tg = iso.p(2.1, ya - .2, 4.0)
    out.append(f'<rect x="{tg[0] - 46:.1f}" y="{tg[1] - 26:.1f}" width="92" height="19" rx="9.5" fill="#00A6A6" filter="url(#sh)"/>'
               f'<text x="{tg[0]:.1f}" y="{tg[1] - 13:.1f}" text-anchor="middle" font-size="9.5" font-weight="700" fill="#fff">CICFlowMeter</text>')
    # endpoint tags
    q = iso.p(.4, 3.5, 0)
    out.append(f'<text x="{q[0] - 8:.1f}" y="{q[1] + 16:.1f}" text-anchor="end" font-size="10" font-weight="700" fill="#0B1F3A">Client</text>')
    q = iso.p(3.4, -18.2, 6.2)
    out.append(f'<text x="{q[0] + 10:.1f}" y="{q[1] + 4:.1f}" font-size="10" font-weight="700" fill="#0B1F3A">Server</text>')
    # legend (bottom-right)
    lx, ly = 262, 236
    out.append(f'<rect x="{lx}" y="{ly}" width="10" height="10" rx="2" fill="#2F80ED"/><text x="{lx + 16}" y="{ly + 9}" font-size="9.6" fill="#334155">packets client → server</text>')
    out.append(f'<rect x="{lx}" y="{ly + 18}" width="10" height="10" rx="2" fill="#00A6A6"/><text x="{lx + 16}" y="{ly + 27}" font-size="9.6" fill="#334155">packets server → client</text>')
    out.append(f'<g transform="translate({lx - 1},{ly + 36})"><rect x="1.5" y="5" width="9" height="7.5" rx="1.5" fill="#0B1F3A"/>'
               f'<path d="M3.5 5.5V3.6a2.5 2.5 0 0 1 5 0v1.9" fill="none" stroke="#0B1F3A" stroke-width="1.6"/></g>'
               f'<text x="{lx + 16}" y="{ly + 46}" font-size="9.6" fill="#334155">payload never read: works</text>'
               f'<text x="{lx + 16}" y="{ly + 59}" font-size="9.6" fill="#334155">even on encrypted traffic</text>')
    out.append("</svg>")
    return "".join(out)


if __name__ == "__main__":
    (IMG / "cover_radar.svg").write_text(radar(), encoding="utf-8")
    (IMG / "flow_concept.svg").write_text(flow(), encoding="utf-8")
    print("written")
