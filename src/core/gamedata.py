from dataclasses import dataclass
from typing import List, Dict

from core import text_resource as T


# --- 核心定义 ---

@dataclass
class KnifeTech:
    """刀工技术定义"""
    name: str       # UI 显示文本 (来自 text_resource)
    duration: int   # 持续时间 (秒)

@dataclass
class CookTech:
    """烹饪技术定义"""
    name: str       # UI 显示文本 (来自 text_resource)
    strategy: str   # 逻辑策略: "PURE"(纯净), "ALL"(全部), "VISIBLE"(显性), "DEFAULT"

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
    description="无法行动，防御力大幅提升(+900)。", 
    polarity=-1,
    defense_mod=900.0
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

# --- 新增 Tag ---
TAG_ROT = Tag(
    name="腐败",
    icon="🦠",
    description="每秒受到 2 点伤害，持续 20 秒。",
    polarity=-1,
    dot_damage=2
)

TAG_SATIETY = Tag(
    name="充饥",
    icon="🍞",
    description="每秒恢复 2 点生命，持续 30 秒。",
    polarity=1,
    dot_damage=-2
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

# --- 新增序章食材 ---
def get_rock_mouse():
    return Ingredient(
        name="石化岩鼠",
        description="这种老鼠长期啃食石化岩层。皮肉坚硬如铁，但富含能量。",
        tags=[
            # 显性：中毒，强壮
            IngredientTag(TAG_POISON, is_hidden=False),
            IngredientTag(TAG_STRONG, is_hidden=False),
            # 隐性：石化 (因为皮太硬，不处理吃下去会消化不良/崩牙，或者就是石化效果)
            # 按照教程剧情 -> "虽然硬得能砸核桃...那是肉"，说明石化是阻碍，需要处理
            IngredientTag(TAG_PETRIFY, is_hidden=True)
        ]
    )

def get_moldy_ration():
    return Ingredient(
        name="发霉的干粮",
        description="一块不知道放了多少年的压缩饼干，上面长满了绿毛。",
        tags=[
            # 显性：腐败 (直接吃掉血)
            IngredientTag(TAG_ROT, is_hidden=False),
            # 隐性：保质 (煮熟后能回血)
            IngredientTag(TAG_SATIETY, is_hidden=True)
        ]
    )

ALL_INGREDIENTS = {
    "美杜莎蛇肉": get_medusa_meat,
    "史莱姆果冻": get_slime_jelly,
    "石化岩鼠":   get_rock_mouse,
    "发霉的干粮": get_moldy_ration
}

# 3. 技术定义 (Techs)
# 注册表：建立 UI 文本到逻辑对象的映射
# 这样逻辑代码就不再依赖具体的字符串内容，而是依赖对象的属性

KNOWN_KNIFE_TECHS: Dict[str, KnifeTech] = {
    T.KNIFE_FINE_CHOP:  KnifeTech(T.KNIFE_FINE_CHOP, duration=3),
    T.KNIFE_ROUGH_CHOP: KnifeTech(T.KNIFE_ROUGH_CHOP, duration=20),
}

KNOWN_COOK_TECHS: Dict[str, CookTech] = {
    T.COOK_STIR_FRY:    CookTech(T.COOK_STIR_FRY, strategy="PURE"),
    T.COOK_STEW:        CookTech(T.COOK_STEW, strategy="ALL"),
    T.COOK_SALAD:       CookTech(T.COOK_SALAD, strategy="VISIBLE"),
}

# 4. 预定义技术列表 (供 UI format_func 使用)
# 统一列表，全游戏通用

ALL_KNIFE_TECHS_LIST = [
    KNOWN_KNIFE_TECHS[T.KNIFE_FINE_CHOP],
    KNOWN_KNIFE_TECHS[T.KNIFE_ROUGH_CHOP]
]

ALL_COOK_TECHS_LIST = [
    KNOWN_COOK_TECHS[T.COOK_STIR_FRY],
    KNOWN_COOK_TECHS[T.COOK_STEW],
    KNOWN_COOK_TECHS[T.COOK_SALAD]
]