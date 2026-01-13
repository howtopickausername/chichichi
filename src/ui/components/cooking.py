import streamlit as st

from core import gamedata, mechanics
from core.gamedata import Ingredient
from ui.components.common import ui_system_msg
from ui.components.inventory import render_ingredient_card


def render_food_config(ingredient: Ingredient, key_prefix: str, label: str = None) -> tuple:
    """
    烹饪配置组件。
    包含：食材展示(外部传入) -> 刀工选择 -> 烹饪法选择 -> 实时结果预览。
    
    :param ingredient: 待处理的食材对象
    :param key_prefix: 控件 key 前缀
    :param label: 标题
    :return: (knife_tech, cook_tech, final_tags, duration)
    """
    if label:
        st.subheader(label)
    
    # 1. 待处理食材卡片
    render_ingredient_card(ingredient)
    st.caption("👇 选择处理工艺")
    
    # 2. 选择工艺 (并列显示)
    k_knife = f"{key_prefix}_knife"
    k_cook = f"{key_prefix}_cook"

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**🔪 刀工**")
        knife_tech = st.radio(
            "选择刀工", 
            gamedata.ALL_KNIFE_TECHS_LIST, 
            key=k_knife,
            format_func=lambda t: t.name,
            horizontal=False,
            label_visibility="collapsed"
        )
    
    with c2:
        st.markdown("**🔥 烹饪**")
        cook_tech = st.radio(
            "选择烹饪", 
            gamedata.ALL_COOK_TECHS_LIST, 
            key=k_cook,
            format_func=lambda t: t.name,
            horizontal=False,
            label_visibility="collapsed"
        )
    
    # 3. 核心计算 (仅计算，不再展示，由外部决定如何展示)
    final_tags = []
    duration = 0
    logs = []  # Added logs
    
    if knife_tech and cook_tech:
        # Update: capture 3 return values
        final_tags, duration, logs = mechanics.process_ingredient(ingredient, knife_tech, cook_tech)
        
    return knife_tech, cook_tech, final_tags, duration, logs # Return 5 items now


def render_cooking_result(
    original_ingredient: Ingredient,
    knife_tech: gamedata.KnifeTech,
    cook_tech: gamedata.CookTech,
    final_tags: list[gamedata.IngredientTag],
    duration: int,
    logs: list[mechanics.CookingLog]
):
    """
    渲染烹饪结果的详细展示卡片 (Feedback Loop)
    """
    if not (knife_tech and cook_tech):
        st.info("👈 请先选择处理工艺...")
        return

    # 1. 动态生成菜名
    # 简单的生成逻辑:  [Cook ADJ] + [Knife ADJ] + [Ingredient Name]
    # 例：爆炒的 切丝的 岩鼠肉
    # 既然 gamedata 里没有，我们临时 mock 一下，实际项目可以放进 gamedata
    cook_adj_map = {
        "爆炒": "香辣排挤",
        "慢炖": "浓汤慢炖",
        "凉拌": "爽口凉拌"
    }
    knife_adj_map = {
        "粗切": "大块",
        "细切": "肉丝",
        "整只": "整只"
    }
    
    cook_adj = cook_adj_map.get(cook_tech.name, cook_tech.name)
    knife_adj = knife_adj_map.get(knife_tech.name, "")
    
    # 移除食材名中的"肉"字避免重复 (e.g. 岩鼠肉 -> 岩鼠) - 这里简单处理，只显示全名
    final_name = f"{cook_adj}{knife_adj}{original_ingredient.name}"
    
    # 图标生成 (临时逻辑：沿用原材料图标 + 火/刀的修饰)
    icon_map = {"美杜莎蛇肉": "🐍", "史莱姆果冻": "💧", "石化岩鼠": "🐀", "发霉的干粮": "🍞"}
    base_icon = icon_map.get(original_ingredient.name, "🍖")
    
    # 2. 渲染 Header
    st.markdown("---")
    st.markdown(f"#### 🍽️ 成品：{final_name}")
    st.caption(f"由 {original_ingredient.name} 经过 {knife_tech.name} 和 {cook_tech.name} 处理而成。")
    
    # 3. 渲染变化流 (Log Visualization)
    st.markdown("##### 🔍 调理分析")
    
    # CSS 样式注入 (局部)
    st.markdown("""
    <style>
    .log-row { display: flex; align-items: center; margin-bottom: 8px; font-size: 0.9em; }
    .log-arrow { margin: 0 10px; color: #888; }
    .log-reason { margin-left: auto; color: #666; font-style: italic; font-size: 0.8em; }
    .tag-pill { padding: 2px 8px; border-radius: 4px; background: #333; border: 1px solid #555; }
    .tag-removed { text-decoration: line-through; opacity: 0.6; }
    .tag-new { border-color: #4CAF50; color: #4CAF50; }
    </style>
    """, unsafe_allow_html=True)
    
    if not logs:
        st.info("没有任何变化发生。")
    else:
        for log in logs:
            # Source
            if log.source_tag:
                src_txt = f"{log.source_tag.tag.icon}{log.source_tag.tag.name}"
                if log.source_tag.is_hidden:
                    src_txt += " (隐)"
            else:
                src_txt = "(无)"
                
            # Result
            if log.result_tag:
                res_txt = f"{log.result_tag.tag.icon}{log.result_tag.tag.name}"
            else:
                res_txt = "❌ 移除"
            
            # Action Icon
            if log.action == "removed":
                arrow = "🚫"
            elif log.action == "transformed":
                arrow = "✨ 激活 ->"
            elif log.action == "added":
                arrow = "➕ 新增 ->"
            else:
                arrow = "➡️ 保留 ->"
            
            # 使用 Streamlit columns 模拟 Flexbox
            c_src, c_arrow, c_res, c_reason = st.columns([2, 1.5, 2, 3])
            c_src.markdown(f"`{src_txt}`")
            c_arrow.markdown(arrow)
            c_res.markdown(f"**{res_txt}**" if log.result_tag else f"~~{src_txt}~~")
            c_reason.caption(f"{log.reason}")

    # 4. 最终属性汇总
    st.markdown("##### 🍱 营养成分")
    if final_tags:
        tags_html = " ".join([f"`{t.tag.icon}{t.tag.name}`" for t in final_tags])
        st.markdown(f"{tags_html} (⏱️ **{duration}s**)")
    else:
        st.warning("⚠️ 这坨东西似乎没有任何营养价值...")