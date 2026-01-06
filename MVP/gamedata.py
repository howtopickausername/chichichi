from dataclasses import dataclass
from typing import List

# --- 核心定义 ---

@dataclass
class Tag:
    name: str
    icon: str
    description: str
    polarity: int  # 1: 正面, -1: 负面
    # 效果参数 (简化版数值)
    defense_mod: float = 0.0   # 减伤比例 (0.9 = 减伤90%)
    dot_damage: int = 0        # 每回合掉血 (正数=扣血, 负数=回血)
    attack_mod: int = 0        # 增加攻击力
    
    def __repr__(self):
        return f"{self.icon} {self.name}"

@dataclass
class IngredientTag:
    tag: Tag
    is_hidden: bool = False  # 是否是隐性词条
    is_active: bool = True   # 是否被激活 (经过烹饪后)

@dataclass
class Ingredient:
    name: str
    description: str
    tags: List[IngredientTag]

# --- 数据实例 ---

# 1. 标签定义
TAG_PETRIFY = Tag(
    name="石化", 
    icon="🗿", 
    description="无法行动，受到的伤害降低 90%。", 
    polarity=-1,
    defense_mod=0.9
)

TAG_POISON = Tag(
    name="中毒", 
    icon="☠️", 
    description="每秒受到 10 点伤害。", 
    polarity=-1,
    dot_damage=10
)

TAG_STRONG = Tag(
    name="强壮", 
    icon="💪", 
    description="攻击力 +5。", 
    polarity=1,
    attack_mod=5
)

TAG_REGEN = Tag(
    name="回血", 
    icon="❤️", 
    description="每秒恢复 5 点生命。", 
    polarity=1,
    dot_damage=-5 
)

TAG_SLOW = Tag(
    name="减速", 
    icon="🐢", 
    description="行动变慢。", 
    polarity=-1
)

# 2. 食材定义
def get_medusa_meat():
    # 使用函数返回新实例，避免修改污染原始数据
    return Ingredient(
        name="美杜莎蛇肉",
        description="虽然被斩下，神经仍在抽动。表皮坚硬如石。",
        tags=[
            IngredientTag(TAG_POISON, is_hidden=False),
            IngredientTag(TAG_STRONG, is_hidden=False),
            IngredientTag(TAG_PETRIFY, is_hidden=True)
        ]
    )

def get_slime_jelly():
    return Ingredient(
        name="史莱姆果冻",
        description="黏糊糊的半透明胶质。",
        tags=[
            IngredientTag(TAG_REGEN, is_hidden=False),
            IngredientTag(TAG_SLOW, is_hidden=False)
        ]
    )

ALL_INGREDIENTS = {
    "美杜莎蛇肉": get_medusa_meat,
    "史莱姆果冻": get_slime_jelly
}
