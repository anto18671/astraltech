"""Astraltech genes for Biotech, written like bionics and addons, each with its own drawn icon.

Every def here carries MayRequire on Biotech, so the mod still loads without it. Nothing spawns
with these genes: players find them in genepacks.

Each gene also adds to its carrier's market value and lengthens their pregnancies. Vanilla does
neither for genes, so both are written as stat offsets that the C# in source/Astraltech applies:
StatPart_AstraltechGenes (patched into MarketValue) and Gene_Astraltech.
"""
from .utils import (VALID_STATS, VALID_CAPACITIES, GENE_LORE, GENE_REQUIRED_MOD, GENE_CATEGORY_DEF_NAME,
                    GENE_CATEGORY_PRIORITY, GENE_ICON_DIR, GENE_CLASS, GESTATION_STAT_DEF_NAME,
                    GESTATION_STAT_PRIORITY, GENE_MARKET_VALUE_STAT_PART)
from .gene_icons import GLYPHS, draw_gene_icon
import xml.etree.ElementTree as ET
import xml.dom.minidom


class Gene:
    def __init__(self, gene_name, label, description, complexity, metabolism, icon, icon_color,
                 market_value, gestation_time, archite=0, additional_stats=None):
        if icon not in GLYPHS:
            raise ValueError(f"Icon '{icon}' not found; drawable icons are {sorted(GLYPHS)}.")

        self.gene_name = gene_name.replace(" ", "_")
        self.label = label
        self.description = GENE_LORE.strip() + "\n\n" + description
        self.complexity = complexity
        self.metabolism = metabolism
        self.market_value = market_value        # silver added to the carrier's market value
        self.gestation_time = gestation_time    # added to the carrier's gestation time: 0.5 is +50%, half again as long
        self.archite = archite
        self.icon = icon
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
        root.append(self.generate_xml_element("geneClass", GENE_CLASS))

        # Market value and gestation time sit with the other offsets, so the gene's tooltip lists them;
        # the C# applies both, since vanilla reads neither from a gene
        stat_offsets = self.generate_xml_element("statOffsets")
        for stat in self.stat_offsets:
            stat_offsets.append(self.generate_xml_element(stat.name, str(stat.value)))
        stat_offsets.append(self.generate_xml_element("MarketValue", str(self.market_value)))
        stat_offsets.append(self.generate_xml_element(GESTATION_STAT_DEF_NAME, str(self.gestation_time)))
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
        """This gene's glyph in its colour, saved at the gene's iconPath."""
        draw_gene_icon(self.icon, self.icon_color, f"Astraltech/Textures/{self.icon_path}.png")


def generate_gene_category():
    """The heading the Astraltech genes are listed under."""
    return (
        f"<GeneCategoryDef MayRequire=\"{GENE_REQUIRED_MOD}\">\n"
        f"  <defName>{GENE_CATEGORY_DEF_NAME}</defName>\n"
        "  <label>astraltech</label>\n"
        f"  <displayPriorityInXenotype>{GENE_CATEGORY_PRIORITY}</displayPriorityInXenotype>\n"
        "</GeneCategoryDef>\n"
    )


def generate_gestation_stat():
    """The gestation time stat the genes raise. Gene_Astraltech turns the carrier's total into slower pregnancies."""
    return (
        f"<StatDef MayRequire=\"{GENE_REQUIRED_MOD}\">\n"
        f"  <defName>{GESTATION_STAT_DEF_NAME}</defName>\n"
        "  <label>gestation time</label>\n"
        "  <description>How long a pregnancy lasts, compared to normal. At 200%, a baby is born after twice the usual time.</description>\n"
        "  <category>PawnHealth</category>\n"
        "  <defaultBaseValue>1</defaultBaseValue>\n"
        "  <minValue>0.1</minValue>\n"
        "  <toStringStyle>PercentZero</toStringStyle>\n"
        "  <showOnAnimals>false</showOnAnimals>\n"
        "  <showOnMechanoids>false</showOnMechanoids>\n"
        "  <showOnDefaultValue>false</showOnDefaultValue>\n"
        "  <showDevelopmentalStageFilter>Adult</showDevelopmentalStageFilter>\n"
        f"  <displayPriorityInCategory>{GESTATION_STAT_PRIORITY}</displayPriorityInCategory>\n"
        "</StatDef>\n"
    )


def generate_market_value_patch():
    """Adds the stat part that counts Astraltech genes into every pawn's market value."""
    return (
        '<?xml version="1.0" encoding="utf-8" ?>\n'
        "<Patch>\n"
        '  <Operation Class="PatchOperationAdd">\n'
        '    <xpath>Defs/StatDef[defName="MarketValue"]/parts</xpath>\n'
        "    <value>\n"
        f'      <li Class="{GENE_MARKET_VALUE_STAT_PART}" />\n'
        "    </value>\n"
        "  </Operation>\n"
        "</Patch>\n"
    )

