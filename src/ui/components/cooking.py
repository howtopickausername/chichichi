import streamlit as st

from core import gamedata, mechanics
from ui.components.common import ui_system_msg


def render_food_config(key_prefix, label, compact=False) -> tuple[list, int]:
    """
    烹饪配置组件。
    包含：食材选择 -> 刀工选择 -> 烹饪法选择 -> 实时结果预览。
    
    :param key_prefix: 控件 key 前缀，用于区分同一页面多个组件
    :param compact: 是否使用紧凑模式 (适合移动端主屏或嵌入小区域)
    :return: (final_tags: List[IngredientTag], duration: int) 计算后的结果
    """
    if not compact:
        st.subheader(label)
    else:
        st.markdown(f"**{label}**")
    
    # 1. 选择食材
    k_ing = f"{key_prefix}_ing"
    # 获取所有食材名称列表
    ing_options = list(gamedata.ALL_INGREDIENTS.keys())
    
    ing_name = st.selectbox(
        f"食材", 
        ing_options, 
        key=k_ing, 
        label_visibility="collapsed" if compact else "visible"
    )
    
    ingredient_func = gamedata.ALL_INGREDIENTS[ing_name]
    ingredient = ingredient_func()
    
    if not compact:
        ui_system_msg(f"_{ingredient.description}_", "concept")
        tags_preview = [f"{t.tag.icon} {t.tag.name}" for t in ingredient.tags if not t.is_hidden]
        if tags_preview:
            st.markdown(f"Tags: {', '.join(tags_preview)}")
        st.markdown("---")
    
    # 2. 选择工艺
    k_knife = f"{key_prefix}_knife"
    k_cook = f"{key_prefix}_cook"

    knife_tech = st.radio(
        f"刀工 ({key_prefix})", 
        gamedata.ALL_KNIFE_TECHS_LIST, 
        key=k_knife,
        format_func=lambda t: t.name,
        horizontal=compact,
        label_visibility="collapsed" if compact else "visible"
    )
    
    cook_tech = st.radio(
        f"烹饪 ({key_prefix})", 
        gamedata.ALL_COOK_TECHS_LIST, 
        key=k_cook,
        format_func=lambda t: t.name,
        horizontal=compact,
        label_visibility="collapsed" if compact else "visible"
    )
    
    # 3. 核心计算
    if knife_tech and cook_tech:
        final_tags, duration = mechanics.process_ingredient(ingredient, knife_tech, cook_tech)
    else:
        final_tags, duration = [], 0
    
    # 4. 展示结果
    if not compact:
        st.markdown("##### 🍱 效果预览")
        
    preview_strs = []
    if final_tags:
        for itag in final_tags:
            tag = itag.tag
            color = "green" if tag.polarity > 0 else "red"
            preview_strs.append(f":{color}[{tag.icon}{tag.name}]")
        
        effect_str = " ".join(preview_strs) + f" ⏱️{duration}s"
        if compact:
            ui_system_msg(effect_str, "info")
        else:
            st.markdown(effect_str)
            for itag in final_tags: 
                 ui_system_msg(f"{itag.tag.name}: {itag.tag.description}", "concept")
    else:
        if compact:
            ui_system_msg("⚠️ 无效果", "warning")
        else:
            ui_system_msg("无有效效果", "warning")
        
    return final_tags, duration
