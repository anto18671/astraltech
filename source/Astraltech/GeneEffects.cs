using System.Collections.Generic;
using RimWorld;
using UnityEngine;
using Verse;

namespace Astraltech
{
    [DefOf]
    public static class AstraltechDefOf
    {
        // Written by modules/genes.py, only when Biotech is active
        [MayRequireBiotech]
        public static StatDef AST_GestationTime;

        static AstraltechDefOf()
        {
            DefOfHelper.EnsureInitializedInCtor(typeof(AstraltechDefOf));
        }
    }

    /// <summary>
    /// The class of every Astraltech gene. Together they lengthen their carrier's pregnancies by the carrier's
    /// AST_GestationTime stat, which adds up the genes' offsets to it: four genes at +50% each make a human
    /// pregnancy last three times as long, 54 days instead of 18.
    ///
    /// Vanilla Hediff_Pregnant grows by BodyResourceGrowthSpeed / gestation ticks every tick and reads no stat,
    /// so this takes back the share of that progress the longer gestation time removes. The time has to be
    /// turned into a speed as a whole, so only the carrier's first active Astraltech gene does it.
    /// Genes tick only while active. Gene.Tick (rather than TickInterval) exists in 1.5 as well as 1.6 and 1.7.
    /// </summary>
    public class Gene_Astraltech : Gene
    {
        private const int GestationInterval = 250;  // ticks between pregnancy updates

        public override void Tick()
        {
            base.Tick();
            if (!pawn.IsHashIntervalTick(GestationInterval))
            {
                return;
            }
            Hediff_Pregnant pregnancy = pawn.health.hediffSet.GetFirstHediff<Hediff_Pregnant>();
            if (pregnancy == null || !IsFirstActiveAstraltechGene())
            {
                return;
            }
            float gestationTime = pawn.GetStatValue(AstraltechDefOf.AST_GestationTime);
            if (gestationTime <= 0f || Mathf.Approximately(gestationTime, 1f))
            {
                return;
            }
            // GestationProgress is the hediff's severity; vanilla adds progressPerTick to it every tick and
            // starts labor at 1. At gestation time T the pregnancy should only grow by progressPerTick / T.
            float progressPerTick = PawnUtility.BodyResourceGrowthSpeed(pawn) / (pawn.RaceProps.gestationPeriodDays * GenDate.TicksPerDay);
            float extraProgress = (1f / gestationTime - 1f) * progressPerTick * GestationInterval;
            // Never below where a pregnancy starts: a severity of 0 would remove the hediff and end it
            pregnancy.Severity = Mathf.Max(pregnancy.Severity + extraProgress, pregnancy.def.initialSeverity);
        }

        private bool IsFirstActiveAstraltechGene()
        {
            List<Gene> genes = pawn.genes.GenesListForReading;
            for (int i = 0; i < genes.Count; i++)
            {
                if (genes[i] is Gene_Astraltech && genes[i].Active)
                {
                    return genes[i] == this;
                }
            }
            return false;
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
