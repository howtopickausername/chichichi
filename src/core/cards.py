from dataclasses import dataclass, field
from enum import Enum, auto
from typing import List


# --- 1. 基础 Enums & Payloads ---

class CardType(Enum):
    INGREDIENT = auto()  # 食材: 造成的伤害/回复
    TECH = auto()  # 技法: 修饰下一张食材 (Modifier)
    ACTION = auto()  # 动作: 抽牌/回费/投喂等


class EffectShape(Enum):
    RECT = "RECT"  # 矩形 (持续生效)
    PULSE = "PULSE"  # 脉冲 (瞬时)
    DECAY = "DECAY"  # 衰减 (随回合递减)


class EffectType(Enum):
    """效果类型枚举 - 决定 Buff 结算时的行为"""
    DAMAGE = auto()      # 直接伤害（一次性）
    POISON = auto()      # 中毒 DoT（持续掉血）
    BURN = auto()        # 灼烧 DoT（持续掉血）
    HEAL = auto()        # 直接治疗（一次性）
    REGEN = auto()       # 持续回血 HoT
    BLOCK = auto()       # 获得护盾/格挡
    # 可扩展：STUN, WEAKEN, STRENGTHEN 等


@dataclass
class EffectPayload:
    """描述一个数值效果的形态 (Tag, Buff, or Modifier)"""
    effect_type: EffectType  # 效果类型（必填）- 决定结算行为
    value: float  # 基础数值（正数，具体含义由 effect_type 决定）
    shape: EffectShape = EffectShape.RECT

    # 时序参数 (基于 Turn)
    duration: int = 0  # 持续回合数 (0=瞬时/单回合)
    delay: int = 0  # 延迟生效回合数
    decay_rate: float = 1.0  # 衰减率 (For DECAY)

    # 标识（用于日志显示，不再用于逻辑判断）
    tag_name: str = ""  # 关联的Tag名称 (如 "中毒")


@dataclass
class Tag:
    """食材上的标签"""
    name: str
    icon: str
    description: str
    is_negative: bool = False  # 是否为负面效果 (用于 Filter 逻辑)
    is_hidden: bool = False  # 是否为隐性效果 (默认不生效，需特定技法激活)

    # 核心效果 (一个 Tag 可能包含多个 payload，如既造成伤害又带毒)
    payloads: List[EffectPayload] = field(default_factory=list)


# --- 2. 核心卡牌定义 ---

@dataclass
class Card:
    """所有卡牌的基类"""
    id: str  # 唯一标识
    name: str  # 显示名称
    cost: int  # 能量消耗
    type: CardType
    description: str = ""
    icon: str = "📄"
    is_exhaust: bool = False  # 打出后是否消耗 (移除出本场战斗)
    is_retain: bool = False  # 回合结束是否保留


@dataclass
class IngredientCard(Card):
    """
    食材卡: 承载 Tag 的容器。
    打出时，会结合 Pot 中的 Modifiers 计算最终效果。
    """
    type: CardType = CardType.INGREDIENT
    tags: List[Tag] = field(default_factory=list)

    # 基础属性 (即便没有 Tag 也有的基础值)
    base_damage: int = 0
    base_block: int = 0


@dataclass
class TechModifier:
    """技法卡产生的修饰效果"""
    name: str = ""
    # 简单的数值乘区
    damage_multiplier: float = 1.0
    block_multiplier: float = 1.0
    cost_reduction: int = 0  # 能量消耗减少

    # 逻辑开关
    remove_negative_tags: bool = False  # 移除所有负面 Tag
    activate_hidden_tags: bool = False  # 激活隐性 Tag (MVP暂不涉及隐性Tag逻辑，先占位)

    # 附加 Payload (例如: "给食材附加一层毒")
    add_payloads: List[EffectPayload] = field(default_factory=list)


@dataclass
class TechCard(Card):
    """
    技法卡: 打出后不直接生效，而是向 State.pot 添加 Modifier。
    """
    type: CardType = CardType.TECH
    modifier: TechModifier = field(default_factory=TechModifier)
    on_play_draw: int = 0  # 打出时立即抽牌数 (用于凉拌等过牌技法)


@dataclass
class ActionCard(Card):
    """
    动作卡: 立即执行特定逻辑 (Draw, Energy, Feed)
    """
    type: CardType = CardType.ACTION

    # 简单逻辑标识，复杂逻辑在 mechanics.py 中实现
    draw_cards: int = 0
    gain_energy: int = 0
    is_feed: bool = False  # 是否是投喂动作 (配合 Target 使用)