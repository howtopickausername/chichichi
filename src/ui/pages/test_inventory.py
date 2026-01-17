import streamlit as st

from core.cards import IngredientCard, Tag
from ui.components.common import ui_system_msg
from ui.components.inventory import render_ingredient_card

# --- 临时的测试数据构造 ---
# 这样不需要污染 core/gamedata.py 就能测试各种边缘情况

TAG_BURNING = Tag(name="燃烧", icon="🔥", description="每秒损失 5% 最大生命值。", is_negative=True)
TAG_FROZEN = Tag(name="极寒", icon="❄️", description="攻击速度降低 50%。", is_negative=True)
TAG_HOLY = Tag(name="神圣", icon="✨", description="对亡灵造成 200% 伤害。", is_negative=False)
TAG_LUCKY = Tag(name="幸运", icon="🍀", description="掉落率增加 10%。", is_negative=False)


def get_test_ingredients():
    return [
        # Case 1: 标准混合 (美杜莎)
        IngredientCard(
            id="test_ing_1",
            name="美杜莎蛇肉",
            cost=1,
            description="虽然被斩下，神经仍在抽动。表皮坚硬如石。",
            base_damage=8,
            tags=[
                Tag(name="中毒", icon="☠️", description="每秒受到 10 点伤害", is_negative=True),
                Tag(name="强壮", icon="💪", description="攻击力 +5", is_negative=False),
                Tag(name="石化", icon="🗿", description="减伤 90%", is_negative=False)  # 石化在这里算正面防御
            ]
        ),
        # Case 2: 纯负面 (地狱辣椒)
        IngredientCard(
            id="test_ing_2",
            name="地狱魔鬼椒",
            cost=1,
            description="仅仅是注视它，眼睛就会感到刺痛。",
            tags=[
                TAG_BURNING,
                Tag(name="致盲", icon="👁️", description="命中率降低 40%", is_negative=True)
            ]
        ),
        # Case 3: 纯正面 & 数值测试 (勇者之血)
        IngredientCard(
            id="test_ing_3",
            name="勇者之血",
            cost=1,
            description="闪耀着金色光芒的液体。",
            tags=[
                TAG_HOLY,
                TAG_LUCKY,
                Tag(name="全能", icon="👑", description="全属性 +10", is_negative=False)
            ]
        ),
        # Case 4: 之前的隐性测试项 -> 现在无隐性，视为普通Tag
        IngredientCard(
            id="test_ing_4",
            name="潘多拉的餐盒",
            cost=2,
            description="你听见里面传来了窃窃私晓晓harkar",
            tags=[
                TAG_BURNING,
                TAG_LUCKY,
                Tag(name="诅咒", icon="💀", description="立即死亡", is_negative=True)
            ]
        ),
        # Case 5: 描述很长 (上古卷轴)
        IngredientCard(
            id="test_ing_5",
            name="上古食谱残页",
            cost=0,
            description="这就只是一张纸，但是上面写满了密密麻麻的文字，看着就让人头大，这真的能吃吗？",
            tags=[
                Tag(name="智慧", icon="🧠",
                    description="获得 500 点经验值，并且学会相关的烹饪技能。如果在战斗中使用，会造成 3 秒晕眩。",
                    is_negative=False)
            ]
        )
    ]


def render_test_page():
    # 还原：移除这里的 load_global_styles()，由 app.py 统一管理环境

    st.title("🧪 食材图鉴组件测试")
    st.markdown("---")

    ui_system_msg("此页面用于测试 IngredientCard 组件的渲染效果 (Tag分类、数值染色、布局自适应)。", "info")

    col1, col2 = st.columns(2)

    ingredients = get_test_ingredients()

    # 双列瀑布流展示
    for i, ing in enumerate(ingredients):
        with col1 if i % 2 == 0 else col2:
            render_ingredient_card(ing)
