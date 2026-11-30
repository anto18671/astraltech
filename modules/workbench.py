"""Draws the Astraltech workbench textures (north, east, south, west) at the def's texPath.

The bench is laid out once in local coordinates: u runs along its 6-cell length, v across its
3-cell depth (v = 0 is the back, v = 3 the working edge where the pawn stands). Each rotation maps
that layout onto the screen and projects heights upward, so every view shows the same bench.
"""
from .utils import WORKBENCH_SIZE, WORKBENCH_TEX_PATH
from PIL import Image, ImageChops, ImageDraw, ImageFilter
import math
import os

# Config
OUTPUT_PREFIX = f"Astraltech/Textures/{WORKBENCH_TEX_PATH}"  # + _north.png etc.
BENCH_LENGTH, BENCH_DEPTH = WORKBENCH_SIZE  # cells along u, cells along v
PIXELS_PER_CELL = 128           # final texture resolution
SUPERSAMPLE = 4                 # drawn this many times larger, then downscaled for anti-aliasing
PAD = 0.04                      # empty border around the bench, in cells
HEIGHT_SCALE = 0.6              # screen cells per cell of height
MAX_HEIGHT = 0.75               # tallest point at the back of the bench (top of the rear housing)
OUTLINE_WIDTH = 0.028           # silhouette outline, in cells
DETAIL_OUTLINE_WIDTH = 0.016    # outline of top faces and small parts, in cells
GLOW_BLUR = 0.05                # glow spread, in cells
GLOW_STRENGTH = 0.85

OUTLINE = (20, 22, 28)
BODY_TOP = (78, 88, 106)
BODY_HIGHLIGHT = (104, 116, 138)
BODY_FACE = (48, 54, 66)
HOUSING_TOP = (64, 72, 90)
HOUSING_FACE = (40, 45, 56)
PANEL = (33, 37, 47)
PANEL_LINE = (46, 52, 64)
GOLD = (214, 176, 84)
GOLD_FACE = (150, 116, 46)
SILVER = (188, 196, 210)
SILVER_FACE = (118, 126, 142)
CYAN = (110, 240, 255)
VIOLET = (178, 132, 255)

ROTATIONS = ["north", "east", "south", "west"]


def lerp_color(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


class View:
    """Projects local bench coordinates (u, v, height) to pixels for one rotation."""

    def __init__(self, rotation):
        self.rotation = rotation
        horizontal = rotation in ("east", "west")
        self.width = BENCH_DEPTH if horizontal else BENCH_LENGTH
        self.height = BENCH_LENGTH if horizontal else BENCH_DEPTH
        self.ppc = PIXELS_PER_CELL * SUPERSAMPLE
        self.scale_x = (self.width - 2 * PAD) / self.width
        self.scale_y = (self.height - 2 * PAD - MAX_HEIGHT * HEIGHT_SCALE) / self.height

    def ground(self, u, v):
        """Local (u, v) to screen-ground cells, y pointing down; rotating clockwise from north."""
        if self.rotation == "north":
            return u, v
        if self.rotation == "east":
            return BENCH_DEPTH - v, u
        if self.rotation == "south":
            return BENCH_LENGTH - u, BENCH_DEPTH - v
        return v, BENCH_LENGTH - u

    def point(self, u, v, z):
        gx, gy = self.ground(u, v)
        x = (PAD + gx * self.scale_x) * self.ppc
        y = (PAD + MAX_HEIGHT * HEIGHT_SCALE + gy * self.scale_y - z * HEIGHT_SCALE) * self.ppc
        return x, y

    def rect(self, u0, v0, u1, v1, z):
        (xa, ya), (xb, yb) = self.point(u0, v0, z), self.point(u1, v1, z)
        return [min(xa, xb), min(ya, yb), max(xa, xb), max(ya, yb)]

    def depth(self, u, v):
        """Screen-ground y: larger is nearer the viewer, so it is drawn later."""
        return self.ground(u, v)[1]

    def px(self, cells):
        return cells * self.ppc


def grow(box, amount):
    return [box[0] - amount, box[1] - amount, box[2] + amount, box[3] + amount]


def ellipse_box(center, rx, ry):
    return [center[0] - rx, center[1] - ry, center[0] + rx, center[1] + ry]


class Painter:
    def __init__(self, view):
        self.view = view
        size = (round(view.width * view.ppc), round(view.height * view.ppc))
        self.image = Image.new("RGBA", size, (0, 0, 0, 0))
        self.glow = Image.new("RGBA", size, (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.image)
        self.glow_draw = ImageDraw.Draw(self.glow)
        self.outline = view.px(OUTLINE_WIDTH)
        self.detail_outline = view.px(DETAIL_OUTLINE_WIDTH)

    def box(self, rect, z0, h, top, face, radius=0.05, face_glow=None, face_seams=0, bevel=True):
        """A raised block: top face plus the side that faces the bottom of the screen."""
        view = self.view
        u0, v0, u1, v1 = rect
        top_box = view.rect(u0, v0, u1, v1, z0 + h)
        base_box = view.rect(u0, v0, u1, v1, z0)
        silhouette = [top_box[0], top_box[1], top_box[2], base_box[3]]
        r = view.px(radius)
        self.draw.rounded_rectangle(grow(silhouette, self.outline), r + self.outline, fill=OUTLINE)
        self.draw.rounded_rectangle(silhouette, r, fill=face)
        face_top, face_bottom = top_box[3], base_box[3]
        if face_seams and face_bottom - face_top > 2 * self.outline:
            for i in range(1, face_seams):
                x = top_box[0] + (top_box[2] - top_box[0]) * i / face_seams
                self.draw.line([(x, face_top), (x, face_bottom - r * 0.5)], fill=lerp_color(face, OUTLINE, 0.6),
                               width=round(self.detail_outline))
        if face_glow and face_bottom - face_top > 3 * self.outline:
            y = (face_top + face_bottom) / 2
            inset = view.px(0.18)
            self.glow_draw.line([(top_box[0] + inset, y), (top_box[2] - inset, y)], fill=face_glow + (255,),
                                width=round(view.px(0.03)))
        self.draw.rounded_rectangle(grow(top_box, self.detail_outline), r + self.detail_outline, fill=OUTLINE)
        if bevel:
            self.draw.rounded_rectangle(top_box, r, fill=lerp_color(top, (255, 255, 255), 0.22))
            bevel_px = view.px(0.025)
            inner = [top_box[0] + bevel_px, top_box[1] + bevel_px, top_box[2], top_box[3]]
            self.draw.rounded_rectangle(inner, max(r - bevel_px, 0), fill=top)
        else:
            self.draw.rounded_rectangle(top_box, r, fill=top)
        return top_box

    def flat_rect(self, rect, z, fill, radius=0.02, outline=True, glow=None):
        box = self.view.rect(*rect, z)
        r = self.view.px(radius)
        if outline:
            self.draw.rounded_rectangle(grow(box, self.detail_outline), r + self.detail_outline, fill=OUTLINE)
        self.draw.rounded_rectangle(box, r, fill=fill)
        if glow:
            self.glow_draw.rounded_rectangle(box, r, fill=glow)
        return box

    def flat_line(self, a, b, z, color, width, glow=False):
        pa, pb = self.view.point(*a, z), self.view.point(*b, z)
        target = self.glow_draw if glow else self.draw
        target.line([pa, pb], fill=color + (255,) if glow else color, width=round(self.view.px(width)))

    def disc(self, center, radius, z0, h, top, face, glow=None):
        """A cylinder standing on the bench: side band plus elliptical top."""
        view = self.view
        rx, ry = view.px(radius * view.scale_x), view.px(radius * view.scale_y)
        cx, cy_base = view.point(*center, z0)
        _, cy_top = view.point(*center, z0 + h)
        o = self.outline
        for grow_by, color in ((o, OUTLINE), (0, face)):
            self.draw.ellipse(ellipse_box((cx, cy_base), rx + grow_by, ry + grow_by), fill=color)
            self.draw.rectangle([cx - rx - grow_by, cy_top, cx + rx + grow_by, cy_base], fill=color)
        top_box = ellipse_box((cx, cy_top), rx, ry)
        self.draw.ellipse(grow(top_box, self.detail_outline), fill=OUTLINE)
        self.draw.ellipse(top_box, fill=top)
        if glow:
            self.glow_draw.ellipse(top_box, fill=glow + (255,))
        return cx, cy_top, rx, ry

    def ellipse_at(self, center, radius, z, fill=None, outline=None, width=0.0, glow=False, alpha=255):
        view = self.view
        rx, ry = view.px(radius * view.scale_x), view.px(radius * view.scale_y)
        box = ellipse_box(view.point(*center, z), rx, ry)
        target = self.glow_draw if glow else self.draw
        target.ellipse(box, fill=(fill + (alpha,)) if fill else None, outline=(outline + (alpha,)) if outline else None,
                       width=round(view.px(width)) if width else 1)

    def strut(self, a, b, width, color):
        """A rod between two 3D points, with rounded ends and an outline."""
        pa, pb = self.view.point(*a), self.view.point(*b)
        w = self.view.px(width)
        for extra, fill in ((2 * self.outline, OUTLINE), (0, color)):
            self.draw.line([pa, pb], fill=fill, width=round(w + extra))
            for p in (pa, pb):
                self.draw.ellipse(ellipse_box(p, (w + extra) / 2, (w + extra) / 2), fill=fill)

    def finish(self):
        """Adds blurred glow inside the silhouette, then downsamples."""
        view = self.view
        alpha = self.image.getchannel("A")
        halo = self.glow.filter(ImageFilter.GaussianBlur(view.px(GLOW_BLUR)))
        glow = Image.alpha_composite(halo, self.glow)
        glow_rgb = glow.convert("RGB")
        glow_alpha = glow.getchannel("A").point(lambda a: round(a * GLOW_STRENGTH))
        lit = ImageChops.screen(self.image.convert("RGB"), glow_rgb)
        rgb = Image.composite(lit, self.image.convert("RGB"), glow_alpha)
        result = rgb.convert("RGBA")
        result.putalpha(alpha)
        final_size = (view.width * PIXELS_PER_CELL, view.height * PIXELS_PER_CELL)
        return result.convert("RGBa").resize(final_size, Image.LANCZOS).convert("RGBA")


# Layout, in local cells (u along the length, v across the depth, heights above the floor)
BODY_HEIGHT = 0.35
HOUSING = (0.15, 0.12, 5.85, 0.8)
HOUSING_HEIGHT = MAX_HEIGHT - BODY_HEIGHT
VENTS = [(0.45, 1.75), (2.35, 3.65), (4.25, 5.55)]
CRADLE_CENTER = (3.0, 1.85)
CRADLE_RADIUS = 0.68
ARM_BASE = (1.15, 1.6)
ARM_ELBOW = (1.7, 1.3, 1.0)
ARM_TIP = (2.32, 1.72, 0.68)
CONSOLE = (4.55, 1.33, 5.45, 2.37)  # screen and keypad are laid out inside this rect
CONSOLE_KEYS = (4, 3)               # keypad columns, rows
TRAY = (0.35, 2.1, 1.85, 2.75)


def draw_body(p):
    p.box((0, 0, BENCH_LENGTH, BENCH_DEPTH), 0, BODY_HEIGHT, BODY_TOP, BODY_FACE, radius=0.12,
          face_glow=CYAN, face_seams=6)
    z = BODY_HEIGHT
    # Work surface plate with a faint grid, and gold trim along the working edge
    p.flat_rect((0.25, 0.95, 5.75, 2.8), z, PANEL, radius=0.06)
    for i in range(1, 11):
        u = 0.25 + 5.5 * i / 11
        p.flat_line((u, 0.98), (u, 2.77), z, PANEL_LINE, 0.012)
    for i in range(1, 4):
        v = 0.95 + 1.85 * i / 4
        p.flat_line((0.28, v), (5.72, v), z, PANEL_LINE, 0.012)
    p.flat_rect((0.2, 2.86, 5.8, 2.94), z, GOLD, radius=0.03)


def draw_housing(p):
    z = BODY_HEIGHT + HOUSING_HEIGHT
    p.box(HOUSING, BODY_HEIGHT, HOUSING_HEIGHT, HOUSING_TOP, HOUSING_FACE, radius=0.08,
          face_glow=VIOLET, face_seams=3)
    for u0, u1 in VENTS:
        p.flat_rect((u0, 0.25, u1, 0.62), z, PANEL, radius=0.04)
        slats = 9
        for i in range(1, slats):
            u = u0 + (u1 - u0) * i / slats
            p.flat_line((u, 0.29), (u, 0.58), z, PANEL_LINE, 0.03)
    for u, color in ((2.05, CYAN), (3.95, VIOLET)):
        p.ellipse_at((u, 0.44), 0.07, z, fill=OUTLINE)
        p.ellipse_at((u, 0.44), 0.05, z, fill=color, glow=True)
    p.flat_line((0.35, 0.71), (5.65, 0.71), z, CYAN, 0.025, glow=True)


def draw_cradle(p):
    z0 = BODY_HEIGHT + 0.02
    ring_h = 0.1
    p.disc(CRADLE_CENTER, CRADLE_RADIUS, z0, ring_h, GOLD, GOLD_FACE)
    z = z0 + ring_h
    p.ellipse_at(CRADLE_CENTER, 0.52, z, fill=OUTLINE)
    p.ellipse_at(CRADLE_CENTER, 0.5, z, fill=PANEL)
    p.ellipse_at(CRADLE_CENTER, 0.42, z, outline=CYAN, width=0.025, glow=True)
    p.ellipse_at(CRADLE_CENTER, 0.22, z, fill=VIOLET, glow=True)
    p.ellipse_at(CRADLE_CENTER, 0.1, z, fill=(255, 240, 255), glow=True)
    # Emitter prongs around the ring, drawn back to front
    prongs = []
    for angle in (45, 135, 225, 315):
        a = math.radians(angle)
        u = CRADLE_CENTER[0] + 0.58 * math.cos(a)
        v = CRADLE_CENTER[1] + 0.58 * math.sin(a)
        prongs.append((p.view.depth(u, v), u, v))
    for _, u, v in sorted(prongs):
        s = 0.07
        p.box((u - s, v - s, u + s, v + s), z, 0.28, SILVER, SILVER_FACE, radius=0.02, bevel=False)
        p.ellipse_at((u, v), 0.04, z + 0.28, fill=VIOLET, glow=True)
    # Hologram: a light column with floating rings, always vertical on screen
    cx, cy_low = p.view.point(*CRADLE_CENTER, z)
    _, cy_high = p.view.point(*CRADLE_CENTER, z + 0.75)
    half = p.view.px(0.16 * p.view.scale_x)
    p.glow_draw.rectangle([cx - half, cy_high, cx + half, cy_low], fill=VIOLET + (60,))
    for height, radius, color in ((0.35, 0.34, CYAN), (0.55, 0.26, VIOLET), (0.72, 0.16, CYAN)):
        p.ellipse_at(CRADLE_CENTER, radius, z + height, outline=color, width=0.02, glow=True, alpha=200)


def draw_arm(p):
    z0 = BODY_HEIGHT + 0.02
    p.disc(ARM_BASE, 0.3, z0, 0.12, SILVER, SILVER_FACE)
    p.disc(ARM_BASE, 0.15, z0 + 0.12, 0.1, GOLD, GOLD_FACE)
    shoulder = ARM_BASE + (z0 + 0.22,)
    p.strut(shoulder, ARM_ELBOW, 0.11, SILVER)
    p.ellipse_at(ARM_ELBOW[:2], 0.08, ARM_ELBOW[2], fill=OUTLINE)
    p.ellipse_at(ARM_ELBOW[:2], 0.06, ARM_ELBOW[2], fill=GOLD)
    p.strut(ARM_ELBOW, ARM_TIP, 0.08, SILVER)
    p.ellipse_at(ARM_TIP[:2], 0.05, ARM_TIP[2], fill=CYAN, glow=True)


def draw_console(p):
    u0, v0, u1, v1 = CONSOLE
    z0 = BODY_HEIGHT + 0.02
    h = 0.08
    z = z0 + h
    margin = 0.07
    p.box(CONSOLE, z0, h, HOUSING_TOP, HOUSING_FACE, radius=0.05)
    # Screen on the back half, with a few lines of readout
    screen_v1 = v0 + (v1 - v0) * 0.5
    p.flat_rect((u0 + margin, v0 + margin, u1 - margin, screen_v1), z, (24, 60, 72), radius=0.025,
                glow=CYAN + (110,))
    text_u0 = u0 + margin + 0.05
    text_width = (u1 - u0) - 2 * margin - 0.1
    readout = (0.85, 0.55, 0.7, 0.4)
    spacing = (screen_v1 - v0 - margin - 0.08) / (len(readout) - 1)
    for i, fraction in enumerate(readout):
        v = v0 + margin + 0.04 + i * spacing
        p.flat_line((text_u0, v), (text_u0 + text_width * fraction, v), z, CYAN, 0.018, glow=True)
    # Keypad on the front half
    cols, rows = CONSOLE_KEYS
    gap = 0.03
    pad_u0, pad_v0, pad_u1, pad_v1 = u0 + margin, screen_v1 + 0.06, u1 - margin, v1 - margin
    key_u = (pad_u1 - pad_u0 - gap * (cols - 1)) / cols
    key_v = (pad_v1 - pad_v0 - gap * (rows - 1)) / rows
    for row in range(rows):
        for col in range(cols):
            ku = pad_u0 + col * (key_u + gap)
            kv = pad_v0 + row * (key_v + gap)
            lit = (row, col) in ((0, 1), (1, 3), (2, 0))
            p.flat_rect((ku, kv, ku + key_u, kv + key_v), z, CYAN if lit else SILVER_FACE, radius=0.012,
                        glow=CYAN + (255,) if lit else None)


def draw_tray(p):
    z = BODY_HEIGHT + 0.02 + 0.05
    p.box(TRAY, BODY_HEIGHT + 0.02, 0.05, PANEL, HOUSING_FACE, radius=0.05, bevel=False)
    p.flat_rect((0.5, 2.24, 0.98, 2.42), z, GOLD, radius=0.06)
    p.flat_rect((0.5, 2.48, 0.86, 2.6), z, SILVER, radius=0.05)
    p.flat_rect((1.1, 2.2, 1.34, 2.62), z, SILVER_FACE, radius=0.02)
    p.flat_line((1.14, 2.3), (1.3, 2.3), z, GOLD, 0.02)
    p.flat_line((1.14, 2.42), (1.3, 2.42), z, GOLD, 0.02)
    p.flat_line((1.14, 2.54), (1.3, 2.54), z, GOLD, 0.02)
    p.ellipse_at((1.6, 2.42), 0.12, z, fill=OUTLINE)
    p.ellipse_at((1.6, 2.42), 0.1, z, fill=VIOLET, glow=True)


# Parts standing on the bench top, with the ground-plane rect used to order them back to front
PARTS = [
    (draw_housing, HOUSING),
    (draw_cradle, (CRADLE_CENTER[0] - CRADLE_RADIUS, CRADLE_CENTER[1] - CRADLE_RADIUS,
                   CRADLE_CENTER[0] + CRADLE_RADIUS, CRADLE_CENTER[1] + CRADLE_RADIUS)),
    (draw_arm, (ARM_BASE[0] - 0.3, ARM_ELBOW[1], ARM_TIP[0], ARM_BASE[1] + 0.3)),
    (draw_console, CONSOLE),
    (draw_tray, TRAY),
]


def render(rotation):
    view = View(rotation)
    painter = Painter(view)
    draw_body(painter)

    def nearest_depth(rect):
        u0, v0, u1, v1 = rect
        return max(view.depth(u, v) for u in (u0, u1) for v in (v0, v1))

    for draw_part, rect in sorted(PARTS, key=lambda part: nearest_depth(part[1])):
        draw_part(painter)
    return painter.finish()


def generate_workbench_textures():
    os.makedirs(os.path.dirname(OUTPUT_PREFIX), exist_ok=True)
    for rotation in ROTATIONS:
        path = f"{OUTPUT_PREFIX}_{rotation}.png"
        render(rotation).save(path)
        print(f"{path} generated successfully.")
