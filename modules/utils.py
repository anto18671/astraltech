import os

# Config
RESEARCH_TAB_DEF_NAME = "AST_Astraltech"
RESEARCH_DEF_NAME = "AST_AstraltechBionics"
RESEARCH_BASE_COST = 10000
CRAFTING_SKILL_REQUIRED = 10
BIONIC_WORK_TO_MAKE = 2000 * 60  # the game shows work divided by 60: 2000 in game
ADDON_WORK_TO_MAKE = 1000 * 60   # 1000 in game
# Each ingredient is paid as a share of an item's target value; together they come to about 55% of it
COMPONENT_COST_PERCENT = 35     # % of an item's target value paid in advanced components
PLASTEEL_COST_PERCENT = 15      # % of an item's target value paid in plasteel
PRECIOUS_METAL_PERCENT = 5      # % of an item's target value paid in gold and silver
GOLD_SHARE_PERCENT = 50         # % of the precious-metal value paid in gold; silver covers the rest
COMPONENT_SPACER_VALUE = 200    # vanilla market value of one advanced component
PLASTEEL_VALUE = 9              # vanilla market value of one plasteel
GOLD_VALUE = 10                 # vanilla market value of one gold
SILVER_VALUE = 1                # vanilla market value of one silver
COMPONENT_STEP = 5              # component counts are rounded to multiples of this
PLASTEEL_STEP = 10              # plasteel counts are rounded to multiples of this
GOLD_STEP = 5                   # gold counts are rounded to multiples of this
SILVER_STEP = 25                # silver counts are rounded to multiples of this
MARKET_VALUE_PERCENT = 125      # MarketValue as % of target_value, set apart from the crafting cost
MARKET_VALUE_STEP = 500         # MarketValue is rounded to multiples of this
# RimWorld recipes count small-volume stuff (gold, silver) by volume, at 10 items per recipe unit:
# a recipe ingredient written as 5.5 gold takes 55 gold. The crafting recipes write these divided down,
# so the bill, its tooltip and what the crafter actually uses all show the real item counts.
SMALL_VOLUME_INGREDIENTS = ("Gold", "Silver")
SMALL_VOLUME_ITEMS_PER_UNIT = 10
RECIPE_UNFINISHED_THING = "UnfinishedHealthItemBionic"  # vanilla's half-made bionic item

WORKBENCH_DEF_NAME = "AST_AstraltechWorkbench"  # the only bench that can craft Astraltech parts
WORKBENCH_SIZE = (6, 3)
WORKBENCH_TEX_PATH = "Things/Building/Production/AstraltechWorkbench"  # _north/_east/_south/_west, drawn by modules/workbench.py
WORKBENCH_DRAW_SIZE = (6, 3)    # the textures cover exactly the footprint
WORKBENCH_INTERACTION_OFFSET = (0, 0, -2)  # the cell just in front of a 3-deep bench
WORKBENCH_WORK_TO_BUILD = 4000 * 60  # 4000 in game
WORKBENCH_MAX_HIT_POINTS = 500
WORKBENCH_POWER_CONSUMPTION = 600
WORKBENCH_CONSTRUCTION_SKILL = 8
WORKBENCH_COST = {"Steel": 300, "Plasteel": 150, "ComponentSpacer": 8, "Gold": 50}
WORKBENCH_WORK_TYPE = "Smithing"  # work type whose colonists run its bills, like vanilla's fabrication bench

# C# classes in source/Astraltech, compiled to ASSEMBLY_SOURCE and copied into the mod by main.py
ASSEMBLY_SOURCE = "assets/Assemblies/Astraltech.dll"
ADDON_EXTENSION_CLASS = "Astraltech.AddonExtension"              # names the Astraltech part an addon needs
ADDON_INSTALL_WORKER = "Astraltech.Recipe_InstallAddon"          # addons only install on their Astraltech part
IMPLANT_REMOVE_WORKER = "Astraltech.Recipe_RemoveImplantWithAddons"  # removing an implant also gives back its addons
REMOVAL_WORK_AMOUNT = 2500      # same as vanilla implant removal
REMOVAL_MEDICINE_SKILL = 5      # same as vanilla implant removal

# Genes, drawn and written by modules/genes.py. Optional: every gene def carries MayRequire on Biotech,
# so the game skips them when Biotech isn't active
GENE_REQUIRED_MOD = "Ludeon.RimWorld.Biotech"
GENE_CATEGORY_DEF_NAME = "AST_Astraltech"   # groups the genes under their own heading in gene lists
GENE_CATEGORY_PRIORITY = 990                # just below vanilla's archite category (1000), above all others
GENE_ICON_DIR = "UI/Icons/Genes/Astraltech" # one icon per gene, named after its defName
GENE_CLASS = "Astraltech.Gene_Astraltech"   # C# gene class: lengthens the carrier's pregnancies
GESTATION_STAT_DEF_NAME = "AST_GestationTime"   # how long the carrier's pregnancies last; must match AstraltechDefOf in the C#
GESTATION_STAT_PRIORITY = 4190              # listed just below vanilla's fertility (4200)
GENE_MARKET_VALUE_STAT_PART = "Astraltech.StatPart_AstraltechGenes"  # patched into MarketValue: genes add to pawn value

# Define a preface that explains the Astraltech's superiority
ASTRALTECH_LORE = "Astraltech is a monumental leap in bionic technology, surpassing even the mysterious Archotech devices. Secretly developed by an advanced faction beyond known stars for the elite, these implants possess seemingly supernatural abilities that push physical limits. Their full capabilities are unknown, but their power is undeniable."

# Preface of every gene description
GENE_LORE = "Astraltech's makers rewrote the genomes of their chosen few so their bodies could carry implants beyond archotech. Only scattered fragments of that code have ever reached the Rim, preserved in genepacks."

# Valid body parts for bionics and addons targeted
BODY_PARTS = [
    'Torso', 'Neck', 'Skull', 'Brain', 'Eye', 'Ear', 'Nose', 'Jaw',
    'Spine', 'Ribcage', 'Stomach', 'Heart', 'Lung', 'Kidney',
    'Liver', 'Shoulder', 'Pelvis', 'Leg'
]

# Valid stats for bionics and addons targeted
# MeleeDPS is left out on purpose: the game computes it from the weapon and ignores hediff offsets.
# Use MeleeDamageFactor to raise melee damage.
VALID_STATS = [
    'WorkSpeedGlobal', 'ShootingAccuracyPawn', 'MeleeHitChance', 'MoveSpeed', 'AimingDelayFactor',
    'RangedCooldownFactor', 'MeleeCooldownFactor',
    'PainShockThreshold', 'GlobalLearningFactor', 'MedicalTendSpeed',
    'MedicalTendQuality', 'MedicalSurgerySuccessChance', 'ResearchSpeed', 'SocialImpact',
    'NegotiationAbility', 'TradePriceImprovement', 'ConstructionSpeed', 'MiningYield',
    'PlantWorkSpeed', 'ButcheryFleshSpeed', 'ButcheryFleshEfficiency', 'ButcheryMechanoidSpeed',
    'ButcheryMechanoidEfficiency', 'CookSpeed', 'EatSpeed', 'ImmunityGainSpeed',
    'TameAnimalChance', 'TrainAnimalChance', 'PawnBeauty', 'RestRateMultiplier', 'HungerRate',
    'PsychicSensitivity', 'PsychicEntropyRecoveryRate', 'MeditationFocusGain', 'SocialImpact',
    'AnimalGatherYield', 'AnimalProductYield', 'ConstructionSpeed',
    'ConstructSuccessChance', 'SurgerySuccessChanceFactor', 'HealingSpeed', 'FoodPoisonChance',
    'CarryWeight', 'ShootingAccuracyPawn', 'CaravanRidingSpeed', 'BedRestEffectiveness',
    'Beauty', 'PainFactor', 'MentalBreakThreshold', 'EatingSpeed', 'NegotiationAbility',
    'TradePriceImprovement', 'MeleeDodgeChance', 'RestFallRateFactor',
    'FoodPoisonChance', 'MeleeDodgeChance', 'ArrestSuccessChance',
    'ArmorRating_Sharp', 'ArmorRating_Blunt', 'ArmorRating_Heat', 'MedicalOperationSpeed', 'MaxNutrition',
    'MeleeDamageFactor', 'PawnTrapSpringChance', 'CarryingCapacity', 'StaggerDurationFactor', 'MiningSpeed',
    'IncomingDamageFactor', 'ToxicResistance', 'ComfyTemperatureMin', 'InjuryHealingFactor',
    'DrugSellPriceImprovement', 'BondAnimalChanceFactor', 'ToxicEnvironmentResistance', 'LifespanFactor',
    'Fertility', 'CancerRate', 'RawNutritionFactor',  # Biotech stats: only for genes, which need Biotech
]

# Valid capacities for bionics and addons targeted
VALID_CAPACITIES = [
    'Consciousness', 'Sight', 'Hearing', 'Moving', 'Manipulation', 'Talking', 'Eating', 'Breathing',
    'BloodPumping', 'BloodFiltration', 'Metabolism', 'Immunity'
]

def round_div(numerator, denominator):
    """Integer division rounded half up (10.5 -> 11), with no floats or banker's rounding involved."""
    return (2 * numerator + denominator) // (2 * denominator)

def round_to_step(numerator, denominator, step):
    """numerator / denominator rounded half up to the nearest multiple of step."""
    return round_div(numerator, denominator * step) * step

def crafting_cost(target_value):
    """Ingredients worth a fixed share of target_value each (about 55% of it together), in real item counts.

    The ThingDefs set their MarketValue separately (see market_value), so changing it
    leaves these ingredients alone. generate_crafting_recipe turns the counts into recipe units.
    All integer math, so a given target_value always maps to the same cost.
    """
    if not isinstance(target_value, int):
        raise TypeError(f"target_value must be an int, got {target_value!r}")
    components = max(COMPONENT_STEP, round_to_step(target_value * COMPONENT_COST_PERCENT,
                                                   100 * COMPONENT_SPACER_VALUE, COMPONENT_STEP))
    plasteel = max(PLASTEEL_STEP, round_to_step(target_value * PLASTEEL_COST_PERCENT,
                                                100 * PLASTEEL_VALUE, PLASTEEL_STEP))
    precious = target_value * PRECIOUS_METAL_PERCENT  # value in gold and silver, x100
    gold = max(GOLD_STEP, round_to_step(precious * GOLD_SHARE_PERCENT,
                                        100 * 100 * GOLD_VALUE, GOLD_STEP))
    silver = max(SILVER_STEP, round_to_step(precious * (100 - GOLD_SHARE_PERCENT),
                                            100 * 100 * SILVER_VALUE, SILVER_STEP))
    return {"Plasteel": plasteel, "ComponentSpacer": components, "Gold": gold, "Silver": silver}

def recipe_count(thing, count):
    """count items of thing as a recipe ingredient count, in RimWorld's units (see SMALL_VOLUME_INGREDIENTS)."""
    if thing not in SMALL_VOLUME_INGREDIENTS:
        return str(count)
    whole, tenths = divmod(count * 10 // SMALL_VOLUME_ITEMS_PER_UNIT, 10)
    return f"{whole}.{tenths}" if tenths else str(whole)

def generate_crafting_recipe(def_name, label, target_value):
    """RecipeDef that makes def_name at the Astraltech workbench from crafting_cost(target_value).

    Written out instead of coming from a recipeMaker so gold and silver can be given in recipe units.
    Same settings vanilla's recipeMaker gives bionics, and the same defName it would generate,
    so bills in existing saves keep working. Work comes from the product's WorkToMake.
    """
    cost = crafting_cost(target_value)
    ingredients = "".join(
        "    <li>\n"
        "      <filter>\n"
        "        <thingDefs>\n"
        f"          <li>{thing}</li>\n"
        "        </thingDefs>\n"
        "      </filter>\n"
        f"      <count>{recipe_count(thing, count)}</count>\n"
        "    </li>\n"
        for thing, count in cost.items()
    )
    fixed_filter = "".join(f"      <li>{thing}</li>\n" for thing in cost)
    return (
        "<RecipeDef>\n"
        f"  <defName>Make_{def_name}</defName>\n"
        f"  <label>make {label.lower()}</label>\n"
        f"  <description>Make {label.lower()}.</description>\n"
        f"  <jobString>Making {label.lower()}.</jobString>\n"
        "  <workSpeedStat>GeneralLaborSpeed</workSpeedStat>\n"
        "  <workSkill>Crafting</workSkill>\n"
        "  <effectWorking>Smith</effectWorking>\n"
        "  <soundWorking>Recipe_Smith</soundWorking>\n"
        f"  <unfinishedThingDef>{RECIPE_UNFINISHED_THING}</unfinishedThingDef>\n"
        "  <recipeUsers>\n"
        f"    <li>{WORKBENCH_DEF_NAME}</li>\n"
        "  </recipeUsers>\n"
        f"  <researchPrerequisite>{RESEARCH_DEF_NAME}</researchPrerequisite>\n"
        "  <skillRequirements>\n"
        f"    <Crafting>{CRAFTING_SKILL_REQUIRED}</Crafting>\n"
        "  </skillRequirements>\n"
        "  <displayPriority>300</displayPriority>\n"
        "  <ingredients>\n"
        f"{ingredients}"
        "  </ingredients>\n"
        "  <fixedIngredientFilter>\n"
        "    <thingDefs>\n"
        f"{fixed_filter}"
        "    </thingDefs>\n"
        "  </fixedIngredientFilter>\n"
        "  <products>\n"
        f"    <{def_name}>1</{def_name}>\n"
        "  </products>\n"
        "</RecipeDef>\n"
    )

def market_value(target_value):
    """MARKET_VALUE_PERCENT of target_value, rounded half up to MARKET_VALUE_STEP."""
    return round_to_step(target_value * MARKET_VALUE_PERCENT, 100, MARKET_VALUE_STEP)

def generate_removal_recipe(def_name, label, worker_class):
    """RecipeDef that surgically removes the implant-type hediff of def_name and gives its item back.

    Same values as vanilla's SurgeryRemoveImplantBase, written out in full so it doesn't depend on
    that abstract def existing in every supported game version.
    """
    return (
        "<RecipeDef ParentName=\"SurgeryFlesh\">\n"
        f"  <defName>Remove_{def_name}</defName>\n"
        f"  <label>remove {label.lower()}</label>\n"
        f"  <description>Remove the {label.lower()}.</description>\n"
        f"  <jobString>Removing {label.lower()}.</jobString>\n"
        "  <descriptionHyperlinks>\n"
        f"    <ThingDef>{def_name}</ThingDef>\n"
        f"    <HediffDef>{def_name}_hediff</HediffDef>\n"
        "  </descriptionHyperlinks>\n"
        f"  <workerClass>{worker_class}</workerClass>\n"
        "  <anesthetize>true</anesthetize>\n"
        f"  <workAmount>{REMOVAL_WORK_AMOUNT}</workAmount>\n"
        "  <isViolation>true</isViolation>\n"
        "  <skillRequirements>\n"
        f"    <Medicine>{REMOVAL_MEDICINE_SKILL}</Medicine>\n"
        "  </skillRequirements>\n"
        "  <recipeUsers>\n"
        "    <li>Human</li>\n"
        "  </recipeUsers>\n"
        "  <ingredients>\n"
        "    <li>\n"
        "      <filter>\n"
        "        <categories>\n"
        "          <li>Medicine</li>\n"
        "        </categories>\n"
        "      </filter>\n"
        "      <count>1</count>\n"
        "    </li>\n"
        "  </ingredients>\n"
        "  <fixedIngredientFilter>\n"
        "    <categories>\n"
        "      <li>Medicine</li>\n"
        "    </categories>\n"
        "  </fixedIngredientFilter>\n"
        f"  <removesHediff>{def_name}_hediff</removesHediff>\n"
        "</RecipeDef>\n"
    )

def write_xml_file(filename, content):
    relative_path = f"Astraltech/{filename}"
    os.makedirs(os.path.dirname(relative_path), exist_ok=True)
    with open(relative_path, "w", encoding='utf-8') as file:
        file.write(content)
    print(f"{relative_path} generated successfully.")

def write_published_file_id(published_file_id, mod_directory='Astraltech'):
    # Ensure the About folder exists
    about_folder = os.path.join(mod_directory, "About")
    if not os.path.exists(about_folder):
        os.makedirs(about_folder)

    # Define the path for PublishedFileId.txt
    file_path = os.path.join(about_folder, "PublishedFileId.txt")

    # Write the PublishedFileId.txt content
    with open(file_path, 'w') as file:
        file.write(f"{published_file_id}")

    print(f"PublishedFileId.txt created at: {file_path}")


def generate_about_xml():
    return (
        """<?xml version="1.0" encoding="utf-8"?>\n"""
        "<ModMetaData>\n"
        "\t<name>Astraltech Bionic Implants</name>\n"
        "\t<author>Anthony Therrien</author>\n"
        "\t<url></url>\n"
        "\t<description>Astraltech Bionic Implants introduces a new tier of advanced bionics to RimWorld...</description>\n"
        "\t<packageId>AnthonyTherrien.AstraltechBionics</packageId>\n"
        "\t<supportedVersions>\n"
        "\t\t<li>1.5</li>\n"
        "\t\t<li>1.6</li>\n"
        "\t\t<li>1.7</li>\n"
        "\t</supportedVersions>\n"
        "</ModMetaData>"
    )


def generate_research_xml():
    # Own tab: the Main tab next to Bionics is already filled by Royalty and Biotech projects
    return (
        """<?xml version="1.0" encoding="utf-8"?>\n"""
        "<Defs>\n"
        "  <ResearchTabDef>\n"
        f"    <defName>{RESEARCH_TAB_DEF_NAME}</defName>\n"
        "    <label>Astraltech</label>\n"
        "    <generalTitle>Astraltech research projects</generalTitle>\n"
        "    <generalDescription>Reverse-engineer the implants of a faction from beyond the known stars.</generalDescription>\n"
        "  </ResearchTabDef>\n"
        "  <ResearchProjectDef>\n"
        f"    <defName>{RESEARCH_DEF_NAME}</defName>\n"
        "    <label>astraltech bionics</label>\n"
        "    <description>Decode fragments of Astraltech design and build the Astraltech workbench, the only place implants and addons that surpass even archotech parts can be fabricated. Requires a skilled doctor to attach.</description>\n"
        f"    <baseCost>{RESEARCH_BASE_COST}</baseCost>\n"
        "    <techLevel>Spacer</techLevel>\n"
        "    <prerequisites>\n"
        "      <li>Bionics</li>\n"
        "      <li>AdvancedFabrication</li>\n"
        "    </prerequisites>\n"
        "    <requiredResearchBuilding>HiTechResearchBench</requiredResearchBuilding>\n"
        "    <requiredResearchFacilities>\n"
        "      <li>MultiAnalyzer</li>\n"
        "    </requiredResearchFacilities>\n"
        f"    <tab>{RESEARCH_TAB_DEF_NAME}</tab>\n"
        "    <researchViewX>0</researchViewX>\n"
        "    <researchViewY>0</researchViewY>\n"
        "  </ResearchProjectDef>\n"
        "</Defs>"
    )


def generate_workbench_xml():
    # Modeled on the vanilla FabricationBench. Bionic and addon recipes point their recipeUsers here,
    # so no other bench can craft them; ThingDefs are rotatable by default.
    size_x, size_z = WORKBENCH_SIZE
    draw_x, draw_z = WORKBENCH_DRAW_SIZE
    offset_x, offset_y, offset_z = WORKBENCH_INTERACTION_OFFSET
    cost_list = "".join(f"      <{thing}>{count}</{thing}>\n" for thing, count in WORKBENCH_COST.items())
    return (
        """<?xml version="1.0" encoding="utf-8"?>\n"""
        "<Defs>\n"
        "  <ThingDef ParentName=\"BenchBase\">\n"
        f"    <defName>{WORKBENCH_DEF_NAME}</defName>\n"
        "    <label>astraltech workbench</label>\n"
        "    <description>A sprawling workbench fitted with reverse-engineered Astraltech tooling. It is the only workbench able to fabricate Astraltech implants and addons.</description>\n"
        "    <thingClass>Building_WorkTable</thingClass>\n"
        "    <altitudeLayer>Building</altitudeLayer>\n"
        "    <passability>PassThroughOnly</passability>\n"
        "    <pathCost>50</pathCost>\n"
        "    <statBases>\n"
        f"      <MaxHitPoints>{WORKBENCH_MAX_HIT_POINTS}</MaxHitPoints>\n"
        f"      <WorkToBuild>{WORKBENCH_WORK_TO_BUILD}</WorkToBuild>\n"
        "      <Flammability>0.5</Flammability>\n"
        "    </statBases>\n"
        "    <minifiedDef />\n"
        "    <thingCategories Inherit=\"false\" />\n"
        f"    <size>({size_x},{size_z})</size>\n"
        "    <rotatable>true</rotatable>\n"
        "    <costList>\n"
        f"{cost_list}"
        "    </costList>\n"
        "    <comps>\n"
        "      <li Class=\"CompProperties_AffectedByFacilities\">\n"
        "        <linkableFacilities>\n"
        "          <li>ToolCabinet</li>\n"
        "        </linkableFacilities>\n"
        "      </li>\n"
        "      <li Class=\"CompProperties_Power\">\n"
        "        <compClass>CompPowerTrader</compClass>\n"
        f"        <basePowerConsumption>{WORKBENCH_POWER_CONSUMPTION}</basePowerConsumption>\n"
        "        <shortCircuitInRain>true</shortCircuitInRain>\n"
        "      </li>\n"
        "      <li Class=\"CompProperties_Flickable\"/>\n"
        "      <li Class=\"CompProperties_Breakdownable\"/>\n"
        "    </comps>\n"
        "    <graphicData>\n"
        f"      <texPath>{WORKBENCH_TEX_PATH}</texPath>\n"
        "      <graphicClass>Graphic_Multi</graphicClass>\n"
        "      <shaderType>Cutout</shaderType>\n"
        f"      <drawSize>({draw_x},{draw_z})</drawSize>\n"
        "      <damageData>\n"
        "        <cornerTL>Damage/Corner</cornerTL>\n"
        "        <cornerTR>Damage/Corner</cornerTR>\n"
        "        <cornerBL>Damage/Corner</cornerBL>\n"
        "        <cornerBR>Damage/Corner</cornerBR>\n"
        "      </damageData>\n"
        "    </graphicData>\n"
        "    <castEdgeShadows>true</castEdgeShadows>\n"
        "    <staticSunShadowHeight>0.20</staticSunShadowHeight>\n"
        "    <inspectorTabs>\n"
        "      <li>ITab_Bills</li>\n"
        "    </inspectorTabs>\n"
        "    <building>\n"
        "      <spawnedConceptLearnOpportunity>BillsTab</spawnedConceptLearnOpportunity>\n"
        "      <workTableRoomRole>Workshop</workTableRoomRole>\n"
        "      <workTableNotInRoomRoleFactor>0.8</workTableNotInRoomRoleFactor>\n"
        "    </building>\n"
        "    <fillPercent>0.5</fillPercent>\n"
        f"    <interactionCellOffset>({offset_x},{offset_y},{offset_z})</interactionCellOffset>\n"
        "    <hasInteractionCell>true</hasInteractionCell>\n"
        "    <terrainAffordanceNeeded>Heavy</terrainAffordanceNeeded>\n"
        "    <designationCategory>Production</designationCategory>\n"
        "    <uiOrder>2531</uiOrder>\n"
        "    <surfaceType>Item</surfaceType>\n"
        f"    <constructionSkillPrerequisite>{WORKBENCH_CONSTRUCTION_SKILL}</constructionSkillPrerequisite>\n"
        "    <placeWorkers>\n"
        "      <li>PlaceWorker_ShowFacilitiesConnections</li>\n"
        "      <li>PlaceWorker_PreventInteractionSpotOverlap</li>\n"
        "    </placeWorkers>\n"
        "    <researchPrerequisites>\n"
        f"      <li>{RESEARCH_DEF_NAME}</li>\n"
        "    </researchPrerequisites>\n"
        "  </ThingDef>\n"
        # Colonists only work bills at benches a WorkGiverDef lists; this is vanilla's
        # DoBillsFabricationBench pointed at the Astraltech workbench
        "  <WorkGiverDef>\n"
        f"    <defName>AST_DoBillsAstraltechWorkbench</defName>\n"
        "    <label>fabricate astraltech parts</label>\n"
        "    <giverClass>WorkGiver_DoBill</giverClass>\n"
        f"    <workType>{WORKBENCH_WORK_TYPE}</workType>\n"
        "    <priorityInType>50</priorityInType>\n"
        "    <fixedBillGiverDefs>\n"
        f"      <li>{WORKBENCH_DEF_NAME}</li>\n"
        "    </fixedBillGiverDefs>\n"
        "    <verb>fabricate astraltech parts at</verb>\n"
        "    <gerund>fabricating astraltech parts at</gerund>\n"
        "    <requiredCapacities>\n"
        "      <li>Manipulation</li>\n"
        "    </requiredCapacities>\n"
        "    <prioritizeSustains>true</prioritizeSustains>\n"
        "  </WorkGiverDef>\n"
        "</Defs>"
    )


def generate_language_keys():
    return (
        """<?xml version="1.0" encoding="utf-8" ?>\n"""
        "<LanguageData>\n"
        "\t<AstraltechDescription>Astraltech is the next leap in bionic technology, far beyond even the mysterious Archotech devices. Developed in secret by an advanced faction from beyond the known stars, these implants were created for only the most elite individuals. They are not only functional but also imbued with seemingly supernatural capabilities that push the very limits of physical performance. No one knows the full extent of their capabilities, but their power is unmistakable.</AstraltechDescription>\n"
        "</LanguageData>"
    )
