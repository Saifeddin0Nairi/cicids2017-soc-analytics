"""Tiny isometric SVG toolkit used to draw the report illustrations.

Coordinates: x grows to the lower-right, y to the lower-left, z upwards.
Every primitive returns an SVG string; callers are responsible for
painter's-algorithm ordering (draw far objects first: smaller x + y).
"""
import math

C = math.cos(math.radians(30))
S = math.sin(math.radians(30))


def shade(hex_color, f):
    """Lighten (f > 0) or darken (f < 0) a #rrggbb colour."""
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    if f >= 0:
        r, g, b = (round(v + (255 - v) * f) for v in (r, g, b))
    else:
        r, g, b = (round(v * (1 + f)) for v in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


class Iso:
    def __init__(self, ox, oy, unit):
        self.ox, self.oy, self.u = ox, oy, unit

    def p(self, x, y, z=0.0):
        return (self.ox + (x - y) * C * self.u, self.oy + (x + y) * S * self.u - z * self.u)

    def pts(self, *xyz):
        return " ".join(f"{a:.1f},{b:.1f}" for a, b in (self.p(*q) for q in xyz))

    def poly(self, pts, fill, extra=""):
        return f'<polygon points="{pts}" fill="{fill}" {extra}/>'

    # ---------------------------------------------------------------- boxes
    def box(self, x, y, z, w, d, h, color, top=None, left=None, right=None,
            stroke=None, opacity=1.0, edge_glow=None):
        top = top or shade(color, .28)
        left = left or color
        right = right or shade(color, -.28)
        st = f'stroke="{stroke}" stroke-width=".6" stroke-linejoin="round"' if stroke else ""
        op = f'opacity="{opacity}"' if opacity < 1 else ""
        out = [f"<g {op}>"]
        out.append(self.poly(self.pts((x, y + d, z), (x + w, y + d, z), (x + w, y + d, z + h), (x, y + d, z + h)), left, st))
        out.append(self.poly(self.pts((x + w, y, z), (x + w, y + d, z), (x + w, y + d, z + h), (x + w, y, z + h)), right, st))
        out.append(self.poly(self.pts((x, y, z + h), (x + w, y, z + h), (x + w, y + d, z + h), (x, y + d, z + h)), top, st))
        if edge_glow:
            out.append(f'<polyline points="{self.pts((x, y + d, z + h), (x + w, y + d, z + h), (x + w, y, z + h))}" '
                       f'fill="none" stroke="{edge_glow}" stroke-width="1.4" stroke-linecap="round" opacity=".9"/>')
        out.append("</g>")
        return "".join(out)

    # ------------------------------------------------------------ cylinders
    def ellipse_axes(self, r):
        return r * math.sqrt(2) * C * self.u, r * math.sqrt(2) * S * self.u

    def cylinder(self, x, y, z, r, h, color, top=None, bands=0, band_color=None):
        rx, ry = self.ellipse_axes(r)
        cx, cy0 = self.p(x, y, z)
        _, cy1 = self.p(x, y, z + h)
        top = top or shade(color, .3)
        gid = f"cyl{abs(hash((x, y, z, r, h, color))) % 10**8}"
        out = [f'<defs><linearGradient id="{gid}" x1="0" x2="1">'
               f'<stop offset="0" stop-color="{shade(color, .12)}"/><stop offset=".55" stop-color="{color}"/>'
               f'<stop offset="1" stop-color="{shade(color, -.35)}"/></linearGradient></defs>']
        out.append(f'<path d="M{cx - rx:.1f},{cy1:.1f} L{cx - rx:.1f},{cy0:.1f} '
                   f'A{rx:.1f},{ry:.1f} 0 0 0 {cx + rx:.1f},{cy0:.1f} L{cx + rx:.1f},{cy1:.1f} Z" fill="url(#{gid})"/>')
        for i in range(1, bands + 1):
            zz = z + h * i / (bands + 1)
            _, cyb = self.p(x, y, zz)
            out.append(f'<path d="M{cx - rx:.1f},{cyb:.1f} A{rx:.1f},{ry:.1f} 0 0 0 {cx + rx:.1f},{cyb:.1f}" '
                       f'fill="none" stroke="{band_color or shade(color, .45)}" stroke-width="1.6" opacity=".85"/>')
        out.append(f'<ellipse cx="{cx:.1f}" cy="{cy1:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{top}"/>')
        return "".join(out)

    def disc(self, x, y, z, r, fill, extra=""):
        rx, ry = self.ellipse_axes(r)
        cx, cy = self.p(x, y, z)
        return f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{fill}" {extra}/>'

    def cone(self, x, y, z_top, r_top, z_bot, r_bot, color):
        """Truncated cone (a funnel when r_top > r_bot)."""
        rx1, ry1 = self.ellipse_axes(r_top)
        rx0, ry0 = self.ellipse_axes(r_bot)
        cx, cyt = self.p(x, y, z_top)
        _, cyb = self.p(x, y, z_bot)
        gid = f"cone{abs(hash((x, y, z_top, color))) % 10**8}"
        out = [f'<defs><linearGradient id="{gid}" x1="0" x2="1">'
               f'<stop offset="0" stop-color="{shade(color, .2)}"/><stop offset=".5" stop-color="{color}"/>'
               f'<stop offset="1" stop-color="{shade(color, -.4)}"/></linearGradient></defs>']
        out.append(f'<path d="M{cx - rx1:.1f},{cyt:.1f} L{cx - rx0:.1f},{cyb:.1f} '
                   f'A{rx0:.1f},{ry0:.1f} 0 0 0 {cx + rx0:.1f},{cyb:.1f} L{cx + rx1:.1f},{cyt:.1f} '
                   f'A{rx1:.1f},{ry1:.1f} 0 0 1 {cx - rx1:.1f},{cyt:.1f} Z" fill="url(#{gid})"/>')
        out.append(f'<ellipse cx="{cx:.1f}" cy="{cyt:.1f}" rx="{rx1:.1f}" ry="{ry1:.1f}" fill="{shade(color, -.55)}"/>')
        out.append(f'<ellipse cx="{cx:.1f}" cy="{cyt:.1f}" rx="{rx1:.1f}" ry="{ry1:.1f}" fill="none" '
                   f'stroke="{shade(color, .5)}" stroke-width="1.5"/>')
        return "".join(out)

    # --------------------------------------------------------------- faces
    def image_on_left_face(self, href, x, y_face, z, w, h, img_w, img_h, extra=""):
        """Map an image onto the plane y = y_face (the face looking lower-left)."""
        X0, Y0 = self.p(x, y_face, z + h)
        a = w * C * self.u / img_w
        b = w * S * self.u / img_w
        d = h * self.u / img_h
        return (f'<image href="{href}" width="{img_w}" height="{img_h}" preserveAspectRatio="none" '
                f'transform="matrix({a:.5f},{b:.5f},0,{d:.5f},{X0:.1f},{Y0:.1f})" {extra}/>')

    def person(self, x, y, z, body="#0B1F3A", skin="#F2C9A5", scale=1.0):
        """Simple isometric figure: legs, torso, head."""
        k = scale
        out = [self.box(x - .25 * k, y - .25 * k, z, .5 * k, .5 * k, 1.1 * k, shade(body, -.2))]
        out.append(self.cylinder(x, y, z + 1.1 * k, .42 * k, 1.05 * k, body))
        hx, hy = self.p(x, y, z + 2.55 * k)
        out.append(f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="{.38 * k * self.u:.1f}" fill="{skin}"/>')
        out.append(f'<path d="M{hx - .38 * k * self.u:.1f},{hy - 1:.1f} a{.38 * k * self.u:.1f},{.38 * k * self.u:.1f} 0 0 1 '
                   f'{.76 * k * self.u:.1f},0 z" fill="#2B2B33"/>')
        return "".join(out)

    def floor_grid(self, x0, y0, x1, y1, step, color="#CBD5E1", opacity=.5):
        out = [f'<g stroke="{color}" stroke-width=".6" opacity="{opacity}">']
        x = x0
        while x <= x1 + 1e-6:
            (a, b), (c, d) = self.p(x, y0), self.p(x, y1)
            out.append(f'<line x1="{a:.1f}" y1="{b:.1f}" x2="{c:.1f}" y2="{d:.1f}"/>')
            x += step
        y = y0
        while y <= y1 + 1e-6:
            (a, b), (c, d) = self.p(x0, y), self.p(x1, y)
            out.append(f'<line x1="{a:.1f}" y1="{b:.1f}" x2="{c:.1f}" y2="{d:.1f}"/>')
            y += step
        out.append("</g>")
        return "".join(out)


def bezier_points(p0, p1, p2, n):
    """n evenly spaced (by t) points on a quadratic Bezier."""
    out = []
    for i in range(n):
        t = (i + .5) / n
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
        out.append((x, y))
    return out
