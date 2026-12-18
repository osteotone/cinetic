"""The letter o opens into a rotating Earth. All artwork uses a 1920 × 1080 stage."""

from functools import lru_cache
from math import atan2, cos, degrees, pi, sin, tau
from pathlib import Path

import cv2
import lettering
import numpy as np
import skia as sk
from stage import arrive, mix, phase, settle, travel

PAPER = 0xFFFFF4D9
INK = 0xFF142654
SPACE = 0xFF101C49
RED, CORAL, GOLD = 0xFFE83D2F, 0xFFFF6546, 0xFFFFB929
BLUE, SKY, MINT = 0xFF2650D9, 0xFF6EDFF9, 0xFF9CF5C6
CENTER = (960, 540)
LINEAR = sk.SamplingOptions(sk.FilterMode.kLinear)


def paint(color, width=0, opacity=1):
    p = sk.Paint(AntiAlias=True, Color=color)
    p.setAlphaf(max(0, min(1, opacity)))
    if width:
        p.setStyle(sk.Paint.kStroke_Style)
        p.setStrokeWidth(width)
        p.setStrokeCap(sk.Paint.kRound_Cap)
    return p


def glint(c, x, y, r, color, twist=0):
    """A concave four-point star cut from two pairs of symmetric curves."""
    if r < 0.5:
        return
    c.save()
    c.translate(x, y)
    c.rotate(twist)
    path = sk.Path().moveTo(0, -r)
    for i in range(4):
        a = i * pi / 2
        path.quadTo(
            r * 0.12 * (sin(a) + cos(a)), r * 0.12 * (sin(a) - cos(a)), r * cos(a), r * sin(a)
        )
    c.drawPath(path.close(), paint(color))
    c.restore()


def plane(c, x, y, angle, scale):
    """Origami silhouette with a dark valley fold and an exposed gold wing."""
    c.save()
    c.translate(x, y)
    c.rotate(angle)
    c.scale(scale, scale)
    for color, points in [
        (0xFF96253D, [(-49, 0), (-53, 57), (110, 0)]),
        (RED, [(-111, -76), (-49, 0), (110, 0)]),
        (GOLD, [(-49, 0), (-32, 15), (110, 0)]),
        (CORAL, [(-53, 57), (-32, 15), (110, 0)]),
        (0xFFFF8050, [(-100, 45), (-32, 15), (110, 0)]),
        (0xFFFFDD86, [(-111, -76), (-103, -65), (110, 0)]),
    ]:
        c.drawPath(sk.Path().addPoly(points, True), paint(color))
    c.restore()


def flight(c, path, head, tail, size, color=RED):
    """Follow the curve by distance, including the dash origin as the tail shortens."""
    m = sk.PathMeasure(path, False, 2)
    n = m.getLength()
    stop = n * head
    trail = sk.Path()
    for d in np.arange(int(tail * n / 30) * 30, stop - 68 * size, 30):
        if d >= tail * n:
            dash = sk.Path()
            m.getSegment(d, min(d + 14, stop - 68 * size), dash, True)
            trail.addPath(dash)
    c.drawPath(trail, paint(color, 5))
    p, v = m.getPosTan(stop)
    plane(c, p.x(), p.y(), degrees(atan2(v.y(), v.x())), size)


@lru_cache(maxsize=2)
def sphere(n):
    """Inverse orthographic projection with 16° axial tilt and a northern viewpoint."""
    land = cv2.imread(str(Path(__file__).with_name("land.png")), cv2.IMREAD_GRAYSCALE)
    h, w = land.shape
    tex = np.empty((h, w, 3), dtype=np.uint8)
    # Ink, grid and land rotate as one surface. Blur once for the surface footprint.
    tex[:] = (44, 94, 233)
    for x in np.linspace(0, w, 13).astype(int):
        cv2.line(tex, (x, 0), (x, h), (94, 167, 255), 4, cv2.LINE_AA)
    for y in np.linspace(0, h, 7).astype(int):
        cv2.line(tex, (0, y), (w, y), (94, 167, 255), 4, cv2.LINE_AA)
    coast = cv2.GaussianBlur(land, (7, 7), 1.4)
    tex[coast >= 96] = (121, 239, 189)
    tex = cv2.GaussianBlur(tex, (7, 7), 1.1)
    u = (np.arange(n, dtype="f") + 0.5) * (2 / n) - 1
    x, y = u[None, :], -u[:, None]
    z = np.sqrt(np.maximum(0, 1 - x * x - y * y))
    a, b = 0.28, 0.24
    east, north = x * cos(a) - y * sin(a), y * cos(a) + x * sin(a)
    lon = np.arctan2(east, z * cos(b) - north * sin(b))
    lat = np.arcsin(np.clip(north * cos(b) + z * sin(b), -1, 1))
    light = np.clip(0.80 * z - 0.48 * x + 0.45 * y, 0, 1)
    shade = (0.66 + 0.39 * light)[:, :, None]
    rim = ((1 - z) ** 3 * 0.8)[:, :, None] * np.array([24, 97, 131], "f")
    rim += np.array([2, 5, 28], "f") * (1 - light[:, :, None])
    return tex, (lon / tau + 0.5) * w, (0.5 - lat / pi) * h, shade, rim


def earth(c, x, y, r, t, n):
    tex, u, v, shade, rim = sphere(n)
    turns = -0.28 + 0.65 * phase(t, 1.75, 6.4) + 0.075 * travel(t, 3.8, 4.8)
    color = cv2.remap(
        tex, u + tex.shape[1] * turns, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP
    )
    rgb = np.clip(color * shade + rim, 0, 255).astype("uint8")
    img = sk.Image.fromarray(
        cv2.cvtColor(rgb, cv2.COLOR_RGB2RGBA), colorType=sk.kRGBA_8888_ColorType
    )
    c.save()
    c.clipPath(sk.Path().addCircle(x, y, r), doAntiAlias=True)
    c.drawImageRect(img, sk.Rect.MakeXYWH(x - r, y - r, 2 * r, 2 * r), LINEAR)
    c.restore()
    c.drawCircle(x, y, r, paint(SKY, min(3, r * 0.03), 0.9))


def orbit(c, t, front):
    """Split the orbit at its nodes so the planet hides the back of the flight."""
    c.save()
    c.translate(*CENTER)
    c.rotate(-15)
    angle = mix(3.21, 12.67, phase(t, 2.17, 5.91))
    k = arrive(t, 2.17, 2.8) * (1 - travel(t, 5.33, 5.90))
    c.scale(0.78 + 0.22 * k, 0.78 + 0.22 * k)
    a, b = 720, 218
    start = 0 if front else 180
    bounds = sk.Rect.MakeLTRB(-a, -b, a, b)
    c.drawArc(bounds, start, 180, False, paint(PAPER, 2.4, 0.54 * k))
    # Short gold wake on the same ellipse, clipped to this half of the orbit.
    for cycle in range(3):
        lo = max(angle - 1.25, start * pi / 180 + cycle * tau)
        hi = min(angle - 0.08, start * pi / 180 + cycle * tau + pi)
        if hi > lo:
            c.drawArc(bounds, degrees(lo), degrees(hi - lo), False, paint(GOLD, 7, k))
    if (sin(angle) > 0) == front:
        dx, dy = -a * sin(angle), b * cos(angle)
        plane(
            c,
            a * cos(angle),
            b * sin(angle),
            degrees(atan2(dy, dx)),
            k * (1.01 + 0.43 * sin(angle)),
        )
    c.restore()


def title(c, run, t, start, offset):
    """Stagger entry and spring around each letter's measured center."""
    for i, glyph in enumerate(run.clusters):
        begin = start + 0.40 * i / max(1, len(run.clusters) - 1)
        q = settle(t, begin, begin + 0.48)
        if q < 0.001:
            continue
        x, y = glyph.anchor()
        c.save()
        c.translate(x, y + (1 - q) * offset)
        c.rotate((q - 1) * 12)
        c.scale(q, q)
        c.translate(-x, -y)
        c.drawPath(glyph.path, paint(INK))
        c.restore()


def word(font, text, target, maximum):
    line = lettering.shape(font, text, tracking=-0.055)
    size = min(maximum, target / line.width(1))
    return line.place(size, 960, 540, align=0.5, center_ink=True)


def focal_point(run):
    for glyph in run.clusters:
        if glyph.text.lower() == "o":
            return glyph.anchor()
    return run.anchor()


class Greeting:
    def __init__(self, font, message, width):
        self.width = width
        self.texture = min(960, max(320, width // 2))
        a, _, b = message.partition(" ")
        self.first = word(font, a, 1470, 406)
        self.last = word(font, b or a, 1470, 406)
        self.full = word(font, message, 1460, 296)
        self.suffix = self.full.select(b, a.count(b)) if b else self.full
        self.prefix = self.full.select(a) if b else None
        self.incoming = (
            sk.Path()
            .moveTo(-170, 485)
            .cubicTo(520, 520, 112, 60, 960, 242)
            .cubicTo(1730, 426, 1540, 22, 2120, 100)
        )
        self.outgoing = (
            sk.Path()
            .moveTo(-145, 894)
            .cubicTo(208, 740, 659, 1052, 696, 815)
            .cubicTo(753, 665, 401, 875, 855, 884)
            .cubicTo(1700, 899, 2070, 607, 1625, 245)
        )
        rng = np.random.default_rng(57)
        self.sky = rng.uniform([0, 0, 1, 0], [1920, 1080, 3.6, tau], (156, 4))

    def scene(self, t, frame):
        w = self.width
        s = sk.Surface(w, w * 9 // 16)
        c = s.getCanvas()
        c.scale(w / 1920, w / 1920)
        c.clear(PAPER)
        if t < 2.54:
            title(c, self.first, t, -0.21, 240)
            if t < 1.46:
                flight(c, self.incoming, phase(t, -0.18, 1.25), phase(t, 0.27, 1.46), 1.03)
        elif t > 5.35:
            self.ending(c, t)

        if 1.65 < t < 6.35:
            self.space(c, t)
        if t <= 2.3 or t > 5.7:
            amount = (
                settle(t, 0.48, 1.0) * (1 - travel(t, 1.65, 2.1))
                if t < 3
                else settle(t, 6.0, 6.5) * (1 - travel(t, 7, 7.38))
            )
            self.sparkles(c, amount, t)
        rgba = s.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType)
        return cv2.cvtColor(rgba, cv2.COLOR_RGBA2RGB)

    def sparkles(self, c, k, t):
        for x, y, r, col in [
            (318, 300, 54, GOLD),
            (247, 379, 17, RED),
            (1623, 764, 49, RED),
            (1695, 696, 19, GOLD),
            (1290, 156, 27, BLUE),
            (667, 808, 30, BLUE),
        ]:
            glint(c, x, y, r * k, col, 14 * sin(t * 3 + x))

    def space(self, c, t):
        # Paired radial masks leave the first word through its o and return to the next.
        entering = t < 4
        run = self.first if entering else self.last
        k = travel(t, 1.65, 2.54) if entering else 1 - travel(t, 5.35, 6.35)
        x, y = [mix(a, b, k * k) for a, b in zip(focal_point(run), CENTER)]
        radius = k * 1310
        c.save()
        c.clipPath(sk.Path().addCircle(x, y, radius), doAntiAlias=True)
        c.clear(SPACE)
        for i, color in enumerate((CORAL, GOLD, BLUE, SPACE)):
            c.drawCircle(x, y, max(0, radius - 48 * i * (1 - k)), paint(color))
        for sx, sy, size, p in self.sky:
            c.drawCircle(
                sx + 9 * (t - 4) * size, sy, size, paint(PAPER, opacity=0.65 + 0.3 * sin(3 * t + p))
            )
        for sx, sy, r, col in [
            (232, 243, 49, GOLD),
            (304, 184, 17, SKY),
            (519, 854, 32, CORAL),
            (1430, 177, 40, PAPER),
            (1584, 785, 54, GOLD),
            (1687, 676, 21, MINT),
            (1104, 996, 23, SKY),
            (729, 130, 20, MINT),
        ]:
            glint(c, sx, sy, r * (0.8 + 0.2 * sin(4 * t + sx)), col, 12 * sin(2 * t + sx))
        rr = min(radius, 352 * k * (1 + 0.08 * sin((t - 2.5) * 2.5)) + 45 * (1 - k))
        if rr > 0:
            for i in range(3):
                p = ((t - 2.0) * 0.55 + i / 3) % 1
                c.drawCircle(x, y, rr * (1.04 + 0.53 * p), paint(SKY, 2, 0.42 * (1 - p)))
            if k > 0.4:
                orbit(c, t, False)
            earth(c, x, y, rr, t, self.texture)
            if k > 0.4:
                orbit(c, t, True)
        c.restore()

    def ending(self, c, t):
        k = travel(t, 6.9, 7.78)
        if k < 1:
            # Keep the second word intact as it moves into the complete phrase.
            end = self.suffix
            x, y = self.last.anchor()
            dx, dy = end.anchor()
            c.save()
            c.translate(mix(x, dx, k), mix(y, dy, k))
            scale = mix(1.0, end.advance / self.last.advance, k)
            c.scale(scale, scale)
            c.translate(-x, -y)
            c.drawPath(self.last.path, paint(INK))
            c.restore()
        else:
            c.drawPath(self.full.path, paint(INK))
        if t < 7.78 and self.prefix:
            # A long first word must never overtake the second one.
            q = arrive(t, 7.18, 7.78)
            gap = self.suffix.ink[0] - self.prefix.ink[2]
            edge = mix(self.last.ink[0], self.suffix.ink[0], k)
            shift = min((q - 1) * 1850, edge - gap - self.prefix.ink[2])
            c.save()
            c.translate(shift, 0)
            c.drawPath(self.prefix.path, paint(INK))
            c.restore()
        if t >= 7.42:
            k = settle(t, 7.6, 8.35)
            glint(c, 325, 334, 53 * k, GOLD, -9)
            glint(c, 245, 393, 20 * k, RED, 12)
            glint(c, 1323, 739, 30 * settle(t, 8.42, 8.87), BLUE, 6)
            glint(c, 1392, 302, 20 * k, BLUE, -12)
            # Bank away from the camera through the loop to clear the lettering.
            size = 1.12 - 0.44 * travel(t, 7.73, 7.96) + 0.52 * travel(t, 8.23, 8.68)
            flight(
                c, self.outgoing, travel(t, 7.42, 8.91, 1.62), 0.135 * arrive(t, 7.9, 8.87), size
            )
