"""Astraltech genes for Biotech, written like bionics and addons, plus one drawn icon per gene.

Every def here carries MayRequire on Biotech, so the mod still loads without it. Nothing spawns
with these genes: players find them in genepacks.
"""
from .utils import (VALID_STATS, VALID_CAPACITIES, GENE_LORE, GENE_REQUIRED_MOD, GENE_CATEGORY_DEF_NAME,
                    GENE_CATEGORY_PRIORITY, GENE_ICON_DIR)
from .workbench import lerp_color
from PIL import Image, ImageDraw, ImageFilter
import xml.etree.ElementTree as ET
import xml.dom.minidom
import math
import os

# Config
ICON_SIZE = 128             # final icon resolution, in pixels
ICON_SUPERSAMPLE = 4        # drawn this many times larger, then downscaled for anti-aliasing
HELIX_TURNS = 1.25          # full twists of the double helix, top to bottom
HELIX_AMPLITUDE = 0.25      # how far each strand swings from the centre, as a fraction of the icon
HELIX_MARGIN = 0.13         # empty space above and below the helix, as a fraction of the icon
HELIX_STEPS = 160           # segments per strand
STRAND_WIDTH = 0.06         # as a fraction of the icon
RUNG_WIDTH = 0.03           # as a fraction of the icon
RUNG_COUNT = 8
OUTLINE_WIDTH = 0.018       # dark edge around every line, as a fraction of the icon
GLOW_BLUR = 0.05            # as a fraction of the icon
GLOW_STRENGTH = 0.8
OUTLINE = (20, 22, 28)
WHITE = (255, 255, 255)


class Gene:
    def __init__(self, gene_name, label, description, complexity, metabolism, icon_color,
                 archite=0, additional_stats=None):
        self.gene_name = gene_name.replace(" ", "_")
        self.label = label
        self.description = GENE_LORE.strip() + "\n\n" + description
        self.complexity = complexity
        self.metabolism = metabolism
        self.archite = archite
        self.icon_color = icon_color
        self.icon_path = f"{GENE_ICON_DIR}/{self.gene_name}"
        self.additional_stats = additional_stats or []

        # Process stats
        self.stat_offsets = []
        self.stat_factors = []
        self.capacity_offsets = []
        self.capacity_factors = []

        for stat in self.additional_stats:
            if stat.name in VALID_STATS:
                if stat.mod_type == 'offset':
                    self.stat_offsets.append(stat)
                elif stat.mod_type == 'factor':
                    self.stat_factors.append(stat)
            elif stat.name in VALID_CAPACITIES:
                if stat.mod_type == 'offset':
                    self.capacity_offsets.append(stat)
                elif stat.mod_type == 'factor':
                    self.capacity_factors.append(stat)
            else:
                raise ValueError(f"Invalid stat or capacity: {stat.name}")

    def generate_xml_element(self, tag, text=None, attrib=None):
        """Helper function to generate XML element"""
        element = ET.Element(tag, attrib if attrib else {})
        if text:
            element.text = text
        return element

    def generate_genedef(self, display_order):
        root = self.generate_xml_element("GeneDef", attrib={"MayRequire": GENE_REQUIRED_MOD})

        root.append(self.generate_xml_element("defName", self.gene_name))
        root.append(self.generate_xml_element("label", self.label))
        root.append(self.generate_xml_element("description", self.description))
        root.append(self.generate_xml_element("iconPath", self.icon_path))
        root.append(self.generate_xml_element("displayCategory", GENE_CATEGORY_DEF_NAME))
        root.append(self.generate_xml_element("displayOrderInCategory", str(display_order)))

        if self.stat_offsets:
            stat_offsets = self.generate_xml_element("statOffsets")
            for stat in self.stat_offsets:
                stat_offsets.append(self.generate_xml_element(stat.name, str(stat.value)))
            root.append(stat_offsets)

        if self.stat_factors:
            stat_factors = self.generate_xml_element("statFactors")
            for stat in self.stat_factors:
                stat_factors.append(self.generate_xml_element(stat.name, str(stat.value)))
            root.append(stat_factors)

        if self.capacity_factors or self.capacity_offsets:
            cap_mods = self.generate_xml_element("capMods")
            for stat in self.capacity_factors + self.capacity_offsets:
                cap_mod = self.generate_xml_element("li")
                cap_mod.append(self.generate_xml_element("capacity", stat.name))
                cap_mod.append(self.generate_xml_element("postFactor" if stat.mod_type == "factor" else "offset", str(stat.value)))
                cap_mods.append(cap_mod)
            root.append(cap_mods)

        root.append(self.generate_xml_element("biostatCpx", str(self.complexity)))
        root.append(self.generate_xml_element("biostatMet", str(self.metabolism)))
        root.append(self.generate_xml_element("biostatArc", str(self.archite)))

        # Convert to string and prettify
        xml_string = ET.tostring(root, encoding="unicode")
        pretty_xml = xml.dom.minidom.parseString(xml_string).toprettyxml(indent="  ")

        return "\n".join(pretty_xml.split("\n")[1:])

    def draw_icon(self):
        """A glowing double helix in this gene's colour, saved at the gene's iconPath."""
        size = ICON_SIZE * ICON_SUPERSAMPLE
        lines = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(lines)
        top, bottom = HELIX_MARGIN * size, (1 - HELIX_MARGIN) * size

        def strand_point(step, phase_offset):
            """Point on a strand, and whether that stretch faces the viewer."""
            t = step / HELIX_STEPS
            phase = 2 * math.pi * HELIX_TURNS * t + phase_offset
            x = size / 2 + HELIX_AMPLITUDE * size * math.sin(phase)
            return (x, top + (bottom - top) * t), math.cos(phase) >= 0

        def stroke(segments, color, width):
            """Lines with a dark edge and round ends. Every edge goes down before any colour,
            so a segment's edge never covers its neighbour's colour."""
            for fill, w in ((OUTLINE, width + 2 * OUTLINE_WIDTH * size), (color, width)):
                for segment in segments:
                    for x, y in segment:
                        draw.ellipse([x - w / 2, y - w / 2, x + w / 2, y + w / 2], fill=fill)
                    draw.line(segment, fill=fill, width=round(w))

        strands = {True: [], False: []}  # facing the viewer -> segments
        for phase_offset in (0, math.pi):
            for step in range(HELIX_STEPS):
                (start, facing), (end, _) = strand_point(step, phase_offset), strand_point(step + 1, phase_offset)
                strands[facing].append([start, end])
        rungs = []
        for rung in range(RUNG_COUNT):
            step = round((rung + 0.5) * HELIX_STEPS / RUNG_COUNT)
            rungs.append([strand_point(step, 0)[0], strand_point(step, math.pi)[0]])

        # Back strands, then the rungs between them, then front strands on top
        stroke(strands[False], lerp_color(self.icon_color, OUTLINE, 0.45), STRAND_WIDTH * size)
        stroke(rungs, lerp_color(self.icon_color, WHITE, 0.35), RUNG_WIDTH * size)
        stroke(strands[True], self.icon_color, STRAND_WIDTH * size)

        glow = Image.new("RGBA", (size, size), self.icon_color + (0,))
        glow.putalpha(lines.getchannel("A").filter(ImageFilter.GaussianBlur(GLOW_BLUR * size))
                      .point(lambda a: round(a * GLOW_STRENGTH)))
        icon = Image.alpha_composite(glow, lines).resize((ICON_SIZE, ICON_SIZE), Image.LANCZOS)

        path = f"Astraltech/Textures/{self.icon_path}.png"
        os.makedirs(os.path.dirname(path), exist_ok=True)
        icon.save(path)
        print(f"{path} generated successfully.")


def generate_gene_category():
    """The heading the Astraltech genes are listed under."""
    return (
        f"<GeneCategoryDef MayRequire=\"{GENE_REQUIRED_MOD}\">\n"
        f"  <defName>{GENE_CATEGORY_DEF_NAME}</defName>\n"
        "  <label>astraltech</label>\n"
        f"  <displayPriorityInXenotype>{GENE_CATEGORY_PRIORITY}</displayPriorityInXenotype>\n"
        "</GeneCategoryDef>\n"
    )
