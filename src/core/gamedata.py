from typing import List

from core.cards import (
    Card, IngredientCard, TechCard, ActionCard,
    Tag, EffectPayload, EffectShape, EffectType, TechModifier
)

# --- 1. Tag 定义 ---

TAG_POISON = Tag(
    name="中毒",
    icon="☠️",
    description="每回合受到伤害。",
    is_negative=True,
    payloads=[EffectPayload(
        effect_type=EffectType.POISON,
        value=5,
        shape=EffectShape.DECAY,
        duration=3,
        decay_rate=0.8,
        tag_name="中毒"
    )]
)

TAG_PETRIFY = Tag(
    name="石化",
    icon="🗿",
    description="无法行动但防御极高。",
    is_negative=True,  # 这里的极性视情况而定，暂定负面
    payloads=[EffectPayload(
        effect_type=EffectType.BLOCK,
        value=99,
        shape=EffectShape.RECT,
        duration=2,
        tag_name="石化"
    )]
)

TAG_REGEN = Tag(
    name="回血",
    icon="❤️",
    description="持续恢复生命值。",
    is_negative=False,
    payloads=[EffectPayload(
        effect_type=EffectType.REGEN,
        value=2,
        shape=EffectShape.RECT,
        duration=5,
        tag_name="回血"
    )]
)

TAG_PETRIFY_HIDDEN = Tag(
    name="石化(隐)",
    icon="🗿",
    description="无法行动但防御极高。",
    is_negative=True,
    is_hidden=True,
    payloads=[EffectPayload(
        effect_type=EffectType.BLOCK,
        value=99,
        shape=EffectShape.RECT,
        duration=2,
        tag_name="石化"
    )]
)

# --- 2. 卡牌定义工厂 ---

# --- 食材卡 ---

def get_rock_mouse() -> IngredientCard:
    return IngredientCard(
        id="ing_rock_mouse",
        name="石化岩鼠",
        cost=1,
        description="虽然硬得能砸核桃，但相信我……那是肉。",
        icon="🐀",
        base_damage=10,  # 硬，伤害高
        base_block=10,  # 硬，防御高
        tags=[TAG_POISON, TAG_PETRIFY]
    )


def get_moldy_ration() -> IngredientCard:
    return IngredientCard(
        id="ing_moldy_ration",
        name="发霉的口粮",
        cost=1,
        description="虽然它很难吃，但能让你多活几分钟。",
        icon="🍞",
        base_damage=1,
        base_block=2,
        tags=[TAG_REGEN]
    )


def get_snake_meat() -> IngredientCard:
    return IngredientCard(
        id="ing_snake_meat",
        name="美杜莎蛇肉",
        cost=1,
        description="虽然有毒，但肉质紧实。",
        icon="🍖",
        base_damage=8,
        tags=[TAG_POISON, TAG_PETRIFY_HIDDEN]
    )


def get_slime_jelly() -> IngredientCard:
    return IngredientCard(
        id="ing_slime",
        name="史莱姆凝胶",
        cost=1,
        description="Q弹的口感，适合做防御料理。",
        icon="💧",
        base_damage=0,
        base_block=6
    )


def get_hardtack() -> IngredientCard:
    return IngredientCard(
        id="ing_hardtack",
        name="铁板干粮",
        cost=1,
        description="硬得像砖头，攻防一体。",
        icon="🧱",
        base_damage=4,
        base_block=4
    )


# --- 技法卡 ---

def get_tech_chop() -> TechCard:
    return TechCard(
        id="tech_chop",
        name="精切",
        cost=1,
        description="精细处理下一份食材。伤害 x1.5。",
        icon="🔪",
        modifier=TechModifier(
            name="精切处理",
            damage_multiplier=1.5
        )
    )


def get_tech_stir_fry() -> TechCard:
    return TechCard(
        id="tech_stir_fry",
        name="爆炒",
        cost=1,
        description="净化！移除下一张食材的负面Tag。",
        icon="🔥",
        modifier=TechModifier(
            name="爆炒(净化)",
            remove_negative_tags=True,
            damage_multiplier=1.0,  # 不再翻倍伤害，回归纯净定位
            block_multiplier=1.0
        )
    )


def get_tech_stew() -> TechCard:
    return TechCard(
        id="tech_stew",
        name="慢炖",
        cost=2,
        description="催化！激活下一张食材的隐性Tag。",
        icon="🍲",
        modifier=TechModifier(
            name="慢炖(催化)",
            activate_hidden_tags=True,
            damage_multiplier=1.0, 
            block_multiplier=1.0
        )
    )


def get_tech_salad() -> TechCard:
    return TechCard(
        id="tech_salad",
        name="凉拌",
        cost=0,
        description="过牌且减费。抽1张，下一张食材0费。",
        icon="🥗",
        on_play_draw=1,
        modifier=TechModifier(
            name="凉拌(爽口)",
            cost_reduction=10, # 足够大以抵消任何费用
            damage_multiplier=1.0,
            block_multiplier=1.0
        )
    )


def get_tech_plating() -> TechCard:
    return TechCard(
        id="tech_plating",
        name="精致摆盘",
        cost=1,
        description="让防御效果翻倍。",
        icon="✨",
        modifier=TechModifier(
            name="摆盘艺术",
            block_multiplier=2.0,
            damage_multiplier=0.5  # 牺牲伤害
        )
    )


# --- 动作卡 ---

def get_act_taste() -> ActionCard:
    return ActionCard(
        id="act_taste",
        name="尝味",
        cost=0,
        description="抽 2 张牌。",
        icon="👅",
        draw_cards=2,
        is_exhaust=True  # 尝一口就没了
    )


def get_act_water() -> ActionCard:
    return ActionCard(
        id="act_water",
        name="喝水",
        cost=0,
        description="获得 1 点能量。",
        icon="🥤",
        gain_energy=1,
        is_exhaust=True
    )


# --- 3. 初始牌库 ---

def get_starter_deck() -> List[Card]:
    """生成初始牌库"""
    deck = []
    # 5张食材
    deck.extend([get_snake_meat() for _ in range(3)])
    deck.extend([get_slime_jelly() for _ in range(2)])
    deck.extend([get_hardtack() for _ in range(2)])

    # 3张技法
    deck.append(get_tech_stir_fry())
    deck.append(get_tech_stew())
    deck.append(get_tech_salad())

    # 2张动作
    deck.append(get_act_taste())
    deck.append(get_act_water())

    return deck