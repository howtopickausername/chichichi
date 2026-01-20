from core.rules.engine import Rule, RuleContext

# --- 1. Basic Rules ---

def base_damage_logic(ctx: RuleContext):
    """
    If 'base_damage' exists, commit it to 'final_damage'
    This serves as the foundation for other rules to modify 'final_damage'
    """
    base = ctx.get("base_damage", 0)
    ctx.set("final_damage", base)
    if base > 0:
        ctx.log(f"Calc: Base Damage initialized to {base}")

BaseDamageRule = Rule(
    id="rule_base_damage",
    name="Base Damage Calculation",
    priority=0,  # Very high priority (run first)
    condition=lambda ctx: "base_damage" in ctx.data,
    action=base_damage_logic
)

# --- 2. Interaction Rules (Examples) ---

def tag_reaction_action(ctx: RuleContext):
    ctx.add_tag("Explosion")
    ctx.log("🔥 Reaction: Fire + Oil -> Explosion!")
    # Bonus damage for explosion
    ctx.modify("final_damage", 10)

TagReactionRule = Rule(
    id="rule_reaction_fire_oil",
    name="Fire + Oil Reaction",
    priority=50,
    condition=lambda ctx: ctx.has("Fire") and ctx.has("Oil"),
    action=tag_reaction_action
)

# --- 3. Time-Based Rules ---
# Example: Fermentation (increases acidity over time)
# Note: In real usage, this would likely check ctx.time or a specific 'age' stat

def fermentation_action(ctx: RuleContext):
    acidity = ctx.get("acidity", 0)
    ctx.modify("acidity", 1)
    ctx.log(f"🦠 Fermentation active. Acidity {acidity} -> {acidity + 1}")

FermentationRule = Rule(
    id="rule_fermentation",
    name="Fermentation Process",
    priority=50,
    condition=lambda ctx: ctx.has("Fermented") and ctx.get("age", 0) > 3,
    action=fermentation_action
)
