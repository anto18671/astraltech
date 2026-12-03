"""Draws the Astraltech gene icons: one glyph per gene, in the gene's colour.

Glyphs are built from filled shapes on a unit square (0 to 1, y pointing down). Every shape gets a
dark outline and a lit-to-shaded gradient in the gene's colour; emissive shapes are brighter and
glow, like the workbench textures. Shapes are painted in order, so later ones sit in front.
"""
from .workbench import lerp_color
from PIL import Image, ImageChops, ImageDraw, ImageFilter
import math
import os

# Config
ICON_SIZE = 128                 # final icon resolution, like vanilla gene icons
SUPERSAMPLE = 4                 # drawn this many times larger, then downscaled for anti-aliasing
OUTLINE_WIDTH = 0.022           # dark edge around shapes, as a fraction of the icon
THIN_OUTLINE_WIDTH = 0.012      # edge around small details
GLOW_BLUR = 0.04                # as a fraction of the icon
BACK_GLOW_STRENGTH = 0.5        # soft halo behind the whole glyph
BLOOM_STRENGTH = 0.55           # glow laid over the emissive shapes
HIGHLIGHT = 0.55                # how far the lit (top-left) end of a gradient goes toward white
SHADOW = 0.3                    # how far the shaded (bottom-right) end goes toward the outline colour
EMISSIVE = 0.65                 # how far emissive fills go toward white
HELIX_STEPS = 120               # segments per helix strand

OUTLINE = (20, 22, 28)
WHITE = (255, 255, 255)
GOLD = (214, 176, 84)


class GlyphPainter:
    def __init__(self, color):
        self.color = color
        self.size = ICON_SIZE * SUPERSAMPLE
        self.image = Image.new("RGBA", (self.size, self.size), (0, 0, 0, 0))
        self.silhouette = Image.new("L", (self.size, self.size), 0)
        self.emissive = Image.new("L", (self.size, self.size), 0)

        # Diagonal gradient: lit at the top left, shaded at the bottom right
        vertical = Image.linear_gradient("L").resize((self.size, self.size))
        diagonal = ImageChops.add(vertical, vertical.transpose(Image.Transpose.ROTATE_270), scale=2)
        lit = Image.new("RGBA", (self.size, self.size), lerp_color(color, WHITE, HIGHLIGHT) + (255,))
        shaded = Image.new("RGBA", (self.size, self.size), lerp_color(color, OUTLINE, SHADOW) + (255,))
        self.gradient = Image.composite(shaded, lit, diagonal)

    def scale(self, value):
        return value * self.size

    def point(self, x, y):
        return (x * self.size, y * self.size)

    def new_mask(self):
        return Image.new("L", (self.size, self.size), 0)

    def add(self, mask, fill=None, emissive=False, outline=OUTLINE_WIDTH):
        """Paint one shape: its dark edge, then its fill (the gradient unless a colour is given)."""
        if outline:
            # Grow the shape by about `outline` with a blur and a steep ramp, which keeps the edge smooth
            sigma = self.scale(outline) / 1.4
            edge = mask.filter(ImageFilter.GaussianBlur(sigma)).point(lambda a: min(255, max(0, (a - 8) * 12)))
            self.image.paste(OUTLINE + (255,), mask=edge)
            self.silhouette = ImageChops.lighter(self.silhouette, edge)
        if emissive:
            fill = lerp_color(fill or self.color, WHITE, EMISSIVE)
            self.emissive = ImageChops.lighter(self.emissive, mask)
        source = self.gradient if fill is None else Image.new("RGBA", (self.size, self.size), fill + (255,))
        self.image.paste(source, mask=mask)
        self.silhouette = ImageChops.lighter(self.silhouette, mask)

    def ellipses(self, ellipses, **style):
        """One shape from (cx, cy, rx, ry) ellipses."""
        mask = self.new_mask()
        draw = ImageDraw.Draw(mask)
        for cx, cy, rx, ry in ellipses:
            draw.ellipse([self.scale(cx - rx), self.scale(cy - ry), self.scale(cx + rx), self.scale(cy + ry)], fill=255)
        self.add(mask, **style)

    def polygon(self, points, **style):
        mask = self.new_mask()
        ImageDraw.Draw(mask).polygon([self.point(x, y) for x, y in points], fill=255)
        self.add(mask, **style)

    def lines(self, polylines, width, **style):
        """One shape from polylines with round joints and ends."""
        mask = self.new_mask()
        draw = ImageDraw.Draw(mask)
        radius = self.scale(width) / 2
        for polyline in polylines:
            points = [self.point(x, y) for x, y in polyline]
            draw.line(points, fill=255, width=round(2 * radius))
            for x, y in points:
                draw.ellipse([x - radius, y - radius, x + radius, y + radius], fill=255)
        self.add(mask, **style)

    def arcs(self, arcs, width, **style):
        """One shape from (cx, cy, r, start_degrees, end_degrees) arcs."""
        mask = self.new_mask()
        draw = ImageDraw.Draw(mask)
        for cx, cy, r, start, end in arcs:
            draw.arc([self.scale(cx - r), self.scale(cy - r), self.scale(cx + r), self.scale(cy + r)],
                     start, end, fill=255, width=round(self.scale(width)))
        self.add(mask, **style)

    def star(self, cx, cy, outer, inner, **style):
        """A four-pointed star, points up, down, left and right."""
        points = []
        for i in range(8):
            angle = math.pi / 4 * i - math.pi / 2
            r = outer if i % 2 == 0 else inner
            points.append((cx + r * math.cos(angle), cy + r * math.sin(angle)))
        self.polygon(points, **style)

    def finish(self):
        def glow(mask, strength):
            layer = Image.new("RGBA", (self.size, self.size), self.color + (0,))
            blurred = mask.filter(ImageFilter.GaussianBlur(self.scale(GLOW_BLUR)))
            layer.putalpha(blurred.point(lambda a: round(a * strength)))
            return layer

        icon = Image.alpha_composite(glow(self.silhouette, BACK_GLOW_STRENGTH), self.image)
        icon = Image.alpha_composite(icon, glow(self.emissive, BLOOM_STRENGTH))
        return icon.resize((ICON_SIZE, ICON_SIZE), Image.LANCZOS)


def draw_brain(p):
    """Neural lattice: a brain in side view with a glowing network of nodes across it."""
    p.polygon([(0.55, 0.62), (0.66, 0.62), (0.63, 0.88), (0.55, 0.88)])           # brainstem
    p.ellipses([(0.71, 0.69, 0.14, 0.1)])                                         # cerebellum
    p.ellipses([(0.5, 0.45, 0.37, 0.28), (0.28, 0.42, 0.21, 0.22), (0.7, 0.4, 0.2, 0.2),
                (0.43, 0.6, 0.25, 0.15)])                                         # cerebrum
    p.arcs([(0.34, 0.3, 0.12, 200, 320), (0.6, 0.26, 0.11, 210, 330), (0.79, 0.45, 0.1, 270, 30),
            (0.22, 0.52, 0.1, 120, 230), (0.5, 0.48, 0.13, 20, 140)],
           0.02, fill=lerp_color(p.color, OUTLINE, 0.5), outline=None)             # folds
    nodes = [(0.27, 0.38), (0.45, 0.26), (0.66, 0.3), (0.37, 0.53), (0.56, 0.45), (0.76, 0.48), (0.49, 0.64)]
    links = [(0, 1), (1, 2), (0, 3), (1, 4), (2, 4), (2, 5), (3, 4), (4, 5), (3, 6), (4, 6)]
    p.lines([[nodes[a], nodes[b]] for a, b in links], 0.022, emissive=True, outline=THIN_OUTLINE_WIDTH)
    p.ellipses([(x, y, 0.038, 0.038) for x, y in nodes], emissive=True, outline=THIN_OUTLINE_WIDTH)


def draw_bone(p):
    """Alloyed skeleton: a bone bound with metal bands and gold rivets."""
    start, end = (0.24, 0.76), (0.76, 0.24)
    length = math.dist(start, end)
    along = ((end[0] - start[0]) / length, (end[1] - start[1]) / length)
    across = (-along[1], along[0])

    def at(t, offset=0.0):
        """Point t of the way along the bone, offset across it."""
        return (start[0] + (end[0] - start[0]) * t + across[0] * offset,
                start[1] + (end[1] - start[1]) * t + across[1] * offset)

    mask = p.new_mask()
    draw = ImageDraw.Draw(mask)
    draw.polygon([p.point(*at(0, -0.075)), p.point(*at(0, 0.075)), p.point(*at(1, 0.075)), p.point(*at(1, -0.075))], fill=255)
    for t in (0, 1):
        for side in (-1, 1):
            x, y = at(t, side * 0.075)
            x, y = x - along[0] * (0.05 if t == 0 else -0.05), y - along[1] * (0.05 if t == 0 else -0.05)
            r = p.scale(0.1)
            draw.ellipse([p.scale(x) - r, p.scale(y) - r, p.scale(x) + r, p.scale(y) + r], fill=255)
    p.add(mask)                                                                   # bone
    p.lines([[at(0.08, -0.04), at(0.92, -0.04)]], 0.025, fill=lerp_color(p.color, WHITE, 0.8), outline=None)  # shine
    for t in (0.36, 0.64):
        p.polygon([at(t - 0.045, -0.11), at(t + 0.045, -0.11), at(t + 0.045, 0.11), at(t - 0.045, 0.11)],
                  fill=lerp_color(p.color, OUTLINE, 0.35))                         # band
        p.ellipses([(*at(t, side * 0.065), 0.022, 0.022) for side in (-1, 1)], fill=GOLD, outline=THIN_OUTLINE_WIDTH)
    p.lines([[at(0.4, 0), at(0.6, 0)]], 0.03, emissive=True, outline=THIN_OUTLINE_WIDTH)  # alloy seam


def draw_reticle_bolt(p):
    """Reflex weave: a targeting reticle struck through by a lightning bolt."""
    p.arcs([(0.5, 0.5, 0.33, 0, 360)], 0.07)                                      # ring
    p.lines([[(0.5, 0.06), (0.5, 0.24)], [(0.5, 0.76), (0.5, 0.94)],
             [(0.06, 0.5), (0.24, 0.5)], [(0.76, 0.5), (0.94, 0.5)]], 0.06)         # ticks
    p.polygon([(0.55, 0.05), (0.75, 0.05), (0.57, 0.4), (0.72, 0.4), (0.33, 0.95), (0.45, 0.55), (0.29, 0.55)],
              emissive=True)                                                      # bolt


def draw_helix_star(p):
    """Astraltech heritage: a double helix behind a bright four-pointed star."""
    top, bottom, amplitude = 0.08, 0.92, 0.24
    turns = 1.25

    def strand_point(step, phase_offset):
        t = step / HELIX_STEPS
        phase = 2 * math.pi * turns * t + phase_offset
        return (0.5 + amplitude * math.sin(phase), top + (bottom - top) * t), math.cos(phase) >= 0

    back, front = [], []
    for phase_offset in (0, math.pi):
        for step in range(HELIX_STEPS):
            (a, facing), (b, _) = strand_point(step, phase_offset), strand_point(step + 1, phase_offset)
            (front if facing else back).append([a, b])
    rungs = []
    for rung in range(7):
        step = round((rung + 0.5) * HELIX_STEPS / 7)
        rungs.append([strand_point(step, 0)[0], strand_point(step, math.pi)[0]])

    p.lines(back, 0.055, fill=lerp_color(p.color, OUTLINE, 0.4))
    p.lines(rungs, 0.028, fill=lerp_color(p.color, WHITE, 0.3), outline=THIN_OUTLINE_WIDTH)
    p.lines(front, 0.055)
    p.star(0.5, 0.5, 0.3, 0.075, emissive=True)
    p.star(0.82, 0.2, 0.08, 0.022, emissive=True, outline=THIN_OUTLINE_WIDTH)
    p.star(0.18, 0.8, 0.06, 0.018, emissive=True, outline=THIN_OUTLINE_WIDTH)


GLYPHS = {
    "brain": draw_brain,
    "bone": draw_bone,
    "reticle_bolt": draw_reticle_bolt,
    "helix_star": draw_helix_star,
}


def draw_gene_icon(glyph, color, path):
    painter = GlyphPainter(color)
    GLYPHS[glyph](painter)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    painter.finish().save(path)
    print(f"{path} generated successfully.")
