import streamlit as st
from ui.components.common import ui_system_msg
from ui.components.inventory import render_ingredient_card
from ui.styles import load_global_styles
from core.gamedata import Ingredient, IngredientTag, Tag

# --- 临时的测试数据构造 ---
# 这样不需要污染 core/gamedata.py 就能测试各种边缘情况

TAG_BURNING = Tag(name="燃烧", icon="🔥", description="每秒损失 5% 最大生命值。", polarity=-1)
TAG_FROZEN = Tag(name="极寒", icon="❄️", description="攻击速度降低 50%。", polarity=-1)
TAG_HOLY = Tag(name="神圣", icon="✨", description="对亡灵造成 200% 伤害。", polarity=1)
TAG_LUCKY = Tag(name="幸运", icon="🍀", description="掉落率增加 10%。", polarity=1)

def get_test_ingredients():
    return [
        # Case 1: 标准混合 (美杜莎)
        Ingredient(
            name="美杜莎蛇肉",
            description="虽然被斩下，神经仍在抽动。表皮坚硬如石。",
            tags=[
                IngredientTag(Tag(name="中毒", icon="☠️", description="每秒受到 10 点伤害", polarity=-1), is_hidden=False),
                IngredientTag(Tag(name="强壮", icon="💪", description="攻击力 +5", polarity=1), is_hidden=False),
                IngredientTag(Tag(name="石化", icon="🗿", description="减伤 90%", polarity=1), is_hidden=True) # 石化在这里算正面防御
            ]
        ),
        # Case 2: 纯负面 (地狱辣椒)
        Ingredient(
            name="地狱魔鬼椒",
            description="仅仅是注视它，眼睛就会感到刺痛。",
            tags=[
                IngredientTag(TAG_BURNING, is_hidden=False),
                IngredientTag(Tag(name="致盲", icon="👁️", description="命中率降低 40%", polarity=-1), is_hidden=False)
            ]
        ),
        # Case 3: 纯正面 & 数值测试 (勇者之血)
        Ingredient(
            name="勇者之血",
            description="闪耀着金色光芒的液体。",
            tags=[
                IngredientTag(TAG_HOLY, is_hidden=False),
                IngredientTag(TAG_LUCKY, is_hidden=False),
                IngredientTag(Tag(name="全能", icon="👑", description="全属性 +10", polarity=1), is_hidden=False)
            ]
        ),
        # Case 4: 全隐性 (神秘盒子)
        Ingredient(
            name="潘多拉的餐盒",
            description="你听见里面传来了窃窃私晓晓harkar",
            tags=[
                IngredientTag(TAG_BURNING, is_hidden=True),
                IngredientTag(TAG_LUCKY, is_hidden=True),
                IngredientTag(Tag(name="诅咒", icon="💀", description="立即死亡", polarity=-1), is_hidden=True)
            ]
        ),
         # Case 5: 描述很长 (上古卷轴)
        Ingredient(
            name="上古食谱残页",
            description="这就只是一张纸，但是上面写满了密密麻麻的文字，看着就让人头大，这真的能吃吗？",
            tags=[
                 IngredientTag(Tag(name="智慧", icon="🧠", description="获得 500 点经验值，并且学会相关的烹饪技能。如果在战斗中使用，会造成 3 秒晕眩。", polarity=1), is_hidden=False)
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