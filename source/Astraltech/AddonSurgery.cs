using System.Collections.Generic;
using RimWorld;
using Verse;

namespace Astraltech
{
    /// <summary>
    /// Set on every addon's HediffDef: the hediff of the Astraltech part the addon is installed on.
    /// </summary>
    public class AddonExtension : DefModExtension
    {
        public HediffDef requiredHediff;
    }

    /// <summary>
    /// Installs an addon, but only on a body part that carries its Astraltech part.
    ///
    /// Vanilla Recipe_InstallImplant refuses any part that has an added part on it or above it. That would block
    /// every addon whose Astraltech part replaces the body part (eye, ear, arm, spine, heart, stomach, leg), so this
    /// offers exactly the parts that carry the required hediff instead. Bill_Medical re-checks this list before the
    /// surgery runs, so a queued addon surgery is dropped if the Astraltech part is removed first.
    /// </summary>
    public class Recipe_InstallAddon : Recipe_InstallImplant
    {
        public override IEnumerable<BodyPartRecord> GetPartsToApplyOn(Pawn pawn, RecipeDef recipe)
        {
            HediffDef required = recipe.addsHediff.GetModExtension<AddonExtension>().requiredHediff;
            List<Hediff> hediffs = pawn.health.hediffSet.hediffs;
            List<BodyPartRecord> parts = new List<BodyPartRecord>();
            for (int i = 0; i < hediffs.Count; i++)
            {
                BodyPartRecord part = hediffs[i].Part;
                if (hediffs[i].def == required && part != null && !AddonSurgeryUtility.HasHediffOn(pawn, recipe.addsHediff, part))
                {
                    parts.Add(part);
                }
            }
            return parts;
        }
    }

    /// <summary>
    /// Removes an Astraltech implant (a part added on top of the natural one, like the Astraltech Brain) and gives
    /// back the addons installed on it, so they never stay behind without it.
    ///
    /// Astraltech parts that replace the body part don't need this: vanilla's remove-part and replace-part surgeries
    /// already give back every item installed on the part.
    /// </summary>
    public class Recipe_RemoveImplantWithAddons : Recipe_RemoveImplant
    {
        public override void ApplyOnPawn(Pawn pawn, BodyPartRecord part, Pawn billDoer, List<Thing> ingredients, Bill bill)
        {
            base.ApplyOnPawn(pawn, part, billDoer, ingredients, bill);

            // Still installed: the surgery failed, so the addons stay too
            if (billDoer == null || AddonSurgeryUtility.HasHediffOn(pawn, recipe.removesHediff, part))
            {
                return;
            }

            List<Hediff> hediffs = pawn.health.hediffSet.hediffs;
            List<Hediff> addons = new List<Hediff>();
            for (int i = 0; i < hediffs.Count; i++)
            {
                AddonExtension extension = hediffs[i].def.GetModExtension<AddonExtension>();
                if (hediffs[i].Part == part && extension != null && extension.requiredHediff == recipe.removesHediff)
                {
                    addons.Add(hediffs[i]);
                }
            }
            foreach (Hediff addon in addons)
            {
                if (addon.def.spawnThingOnRemoved != null)
                {
                    GenSpawn.Spawn(addon.def.spawnThingOnRemoved, billDoer.Position, billDoer.Map);
                }
                pawn.health.RemoveHediff(addon);
            }
        }
    }

    public static class AddonSurgeryUtility
    {
        public static bool HasHediffOn(Pawn pawn, HediffDef def, BodyPartRecord part)
        {
            List<Hediff> hediffs = pawn.health.hediffSet.hediffs;
            for (int i = 0; i < hediffs.Count; i++)
            {
                if (hediffs[i].def == def && hediffs[i].Part == part)
                {
                    return true;
                }
            }
            return false;
        }
    }
}
