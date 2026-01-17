import re

import streamlit as st

from core.cards import IngredientCard, Tag


def _clean_html(html: str) -> str:
    """
    清理多行字符串中的换行和多余空格，防止 Markdown 将其解析为代码块。
    """
    return re.sub(r'\s+', ' ', html).strip()

def _format_tag_desc(text: str, is_negative: bool) -> str:
    """
    格式化 Tag 描述文本，自动给数字染色。
    :param text: 原始描述文本 (如 "攻击力 +30%")
    :param is_negative: True (负面), False (正面)
    """
    if not text:
        return ""
        
    # 定义数值匹配正则：匹配 整数、小数、百分比
    # 例如: 10, 3.5, 30%, +5
    pattern = r"([+\-]?\d+(?:\.\d+)?%?)"
    
    # 决定颜色类
    span_class = "val-neg" if is_negative else "val-pos"
    
    def replacer(match):
        return f"<span class='{span_class}'>{match.group(1)}</span>"
        
    return re.sub(pattern, replacer, text)


def _render_tag_badge(tag: Tag) -> str:
    """
    生成单个 Tag 的 HTML (长条形，无需 Tooltip)
    """
    
    # 样式类
    # 目前没有 is_hidden 属性，全部默认显示
    style_cls = "tag-neg" if tag.is_negative else "tag-pos"
    
    # 格式化描述 (数值染色)
    desc_html = _format_tag_desc(tag.description, tag.is_negative)
    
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


def render_ingredient_card(ingredient: IngredientCard):
    """
    渲染食材展示卡片
    :param ingredient: IngredientCard 数据对象
    """
    html = get_ingredient_card_html(ingredient)
    st.markdown(html, unsafe_allow_html=True)

def get_ingredient_card_html(ingredient: IngredientCard) -> str:
    """
    生成食材展示卡片的 HTML
    :param ingredient: IngredientCard 数据对象
    :return: HTML string
    """
    
    # 1. 整理 Tags
    # 目前版本暂无 hidden 逻辑
    visible_tags = ingredient.tags
            
    # 2. 生成 Tags HTML
    visible_html = ""
    if visible_tags:
        badges = "".join([_render_tag_badge(t) for t in visible_tags])
        visible_html = _clean_html(f"""
            <div class="tag-section">
                <span class="tag-group-label">特性</span>
                <div class="tag-row">
                    {badges}
                </div>
            </div>
        """)
        
    # 3. 组装卡片 HTML
    main_icon = ingredient.icon

    card_html = _clean_html(f"""
    <div class="ing-card">
        <div class="ing-header">
            <div class="ing-emoji">{main_icon}</div>
            <div class="ing-title-area">
                <div class="ing-name">{ingredient.name}</div>
                <div class="ing-desc">{ingredient.description}</div>
                <div class="ing-stats">⚔️ {ingredient.base_damage} | 🛡️ {ingredient.base_block}</div>
            </div>
        </div>
        <div class="ing-body">
            {visible_html}
        </div>
    </div>
    """)
    
    return card_html