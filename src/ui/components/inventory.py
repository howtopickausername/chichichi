import re

import streamlit as st

from core.gamedata import Ingredient, IngredientTag


def _clean_html(html: str) -> str:
    """
    清理多行字符串中的换行和多余空格，防止 Markdown 将其解析为代码块。
    """
    return re.sub(r'\s+', ' ', html).strip()

def _format_tag_desc(text: str, polarity: int) -> str:
    """
    格式化 Tag 描述文本，自动给数字染色。
    :param text: 原始描述文本 (如 "攻击力 +30%")
    :param polarity: 1 (正面), -1 (负面)
    """
    if not text:
        return ""
        
    # 定义数值匹配正则：匹配 整数、小数、百分比
    # 例如: 10, 3.5, 30%, +5
    pattern = r"([+\-]?\d+(?:\.\d+)?%?)"
    
    # 决定颜色类
    span_class = "val-pos" if polarity > 0 else "val-neg"
    
    def replacer(match):
        return f"<span class='{span_class}'>{match.group(1)}</span>"
        
    return re.sub(pattern, replacer, text)


def _render_tag_badge(ing_tag: IngredientTag) -> str:
    """
    生成单个 Tag 的 HTML (长条形，无需 Tooltip)
    """
    tag = ing_tag.tag
    
    # 样式类
    if ing_tag.is_hidden:
        style_cls = "tag-hidden"
    else:
        style_cls = "tag-pos" if tag.polarity > 0 else "tag-neg"
    
    # 格式化描述 (数值染色)
    desc_html = _format_tag_desc(tag.description, tag.polarity)
    
    # 组装长条
    # 结构: [图标+名字]  |  [描述]
    raw_html = f"""
        <div class="game-tag-long {style_cls}">
            <div class="tag-meta">
                <span>{tag.icon}</span>
                <span>{tag.name}</span>
            </div>
            <div class="tag-desc-text">
                {desc_html}
            </div>
        </div>
    """
    return _clean_html(raw_html)


def render_ingredient_card(ingredient: Ingredient):
    """
    渲染食材展示卡片
    :param ingredient: Ingredient 数据对象
    """
    
    # 1. 整理 Tags
    visible_tags = []
    hidden_tags = []
    
    for t in ingredient.tags:
        if t.is_hidden:
            hidden_tags.append(t)
        else:
            visible_tags.append(t)
            
    # 2. 生成 Tags HTML
    visible_html = ""
    if visible_tags:
        badges = "".join([_render_tag_badge(t) for t in visible_tags])
        visible_html = _clean_html(f"""
            <div class="tag-section">
                <span class="tag-group-label">显性特性</span>
                <div class="tag-row">
                    {badges}
                </div>
            </div>
        """)
        
    hidden_html = ""
    if hidden_tags:
        badges = "".join([_render_tag_badge(t) for t in hidden_tags])
        hidden_html = _clean_html(f"""
            <div class="tag-section">
                <span class="tag-group-label">隐性 / 潜在特性</span>
                <div class="tag-row">
                    {badges}
                </div>
            </div>
        """)

    # 3. 组装卡片 HTML
    # 注意：Emoji 目前没有 dedicated field, 暂时用 🍖 作为通用图标，
    # 或者如果 gamedata 里将来有 icon 字段可以使用。
    # 为了演示，根据名字简单 mock 一个图标
    icon_map = {
        "美杜莎蛇肉": "🐍",
        "史莱姆果冻": "💧",
        "石化岩鼠": "🐀"
    }
    main_icon = icon_map.get(ingredient.name, "🍖")

    card_html = _clean_html(f"""
    <div class="ing-card">
        <div class="ing-header">
            <div class="ing-emoji">{main_icon}</div>
            <div class="ing-title-area">
                <div class="ing-name">{ingredient.name}</div>
                <div class="ing-desc">{ingredient.description}</div>
            </div>
        </div>
        <div class="ing-body">
            {visible_html}
            {hidden_html}
        </div>
    </div>
    """)
    
    st.markdown(card_html, unsafe_allow_html=True)