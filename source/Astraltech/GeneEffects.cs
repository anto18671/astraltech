using System.Collections.Generic;
using RimWorld;
using Verse;

namespace Astraltech
{
    [DefOf]
    public static class AstraltechDefOf
    {
        // Written by modules/genes.py, only when Biotech is active
        [MayRequireBiotech]
        public static StatDef AST_GestationSpeed;

        static AstraltechDefOf()
        {
            DefOfHelper.EnsureInitializedInCtor(typeof(AstraltechDefOf));
        }
    }

    /// <summary>
    /// The class of every Astraltech gene. Each one speeds up its carrier's pregnancies by its own
    /// AST_GestationSpeed stat offset: four genes at +50% each make a pregnancy three times as fast.
    ///
    /// Vanilla Hediff_Pregnant grows by BodyResourceGrowthSpeed / gestation ticks every tick and reads no stat,
    /// so this adds the extra share of that same progress itself. Genes tick only while active, so an overridden
    /// gene does nothing. Gene.Tick (rather than TickInterval) exists in 1.5 as well as 1.6 and 1.7.
    /// </summary>
    public class Gene_Astraltech : Gene
    {
        private const int GestationInterval = 250;  // ticks between pregnancy updates

        public override void Tick()
        {
            base.Tick();
            if (!pawn.IsHashIntervalTick(GestationInterval) || def.statOffsets == null)
            {
                return;
            }
            float speedOffset = def.statOffsets.GetStatOffsetFromList(AstraltechDefOf.AST_GestationSpeed);
            if (speedOffset <= 0f)
            {
                return;
            }
            Hediff_Pregnant pregnancy = pawn.health.hediffSet.GetFirstHediff<Hediff_Pregnant>();
            if (pregnancy == null)
            {
                return;
            }
            // GestationProgress is the hediff's severity; at 1 the pregnancy's own tick starts labor
            float progressPerTick = PawnUtility.BodyResourceGrowthSpeed(pawn) / (pawn.RaceProps.gestationPeriodDays * GenDate.TicksPerDay);
            pregnancy.Severity += speedOffset * progressPerTick * GestationInterval;
        }
    }

    /// <summary>
    /// Patched into the MarketValue stat: adds the MarketValue stat offsets of a pawn's active Astraltech genes.
    ///
    /// Vanilla prices a pawn from its race, skills, health, traits and implants. It never reads gene stat offsets
    /// for market value (GeneDef.marketValueFactor only prices genepacks and xenogerms), so this adds them.
    /// </summary>
    public class StatPart_AstraltechGenes : StatPart
    {
        private const string ExplanationLabel = "Astraltech genes";

        public override void TransformValue(StatRequest req, ref float val)
        {
            val += GenesOffset(req);
        }

        public override string ExplanationPart(StatRequest req)
        {
            float offset = GenesOffset(req);
            return offset != 0f ? ExplanationLabel + ": " + offset.ToStringMoneyOffset() : null;
        }

        private float GenesOffset(StatRequest req)
        {
            if (!ModsConfig.BiotechActive || !(req.Thing is Pawn pawn) || pawn.genes == null)
            {
                return 0f;
            }
            float offset = 0f;
            List<Gene> genes = pawn.genes.GenesListForReading;
            for (int i = 0; i < genes.Count; i++)
            {
                if (genes[i] is Gene_Astraltech && genes[i].Active && genes[i].def.statOffsets != null)
                {
                    offset += genes[i].def.statOffsets.GetStatOffsetFromList(parentStat);
                }
            }
            return offset;
        }
    }
}
