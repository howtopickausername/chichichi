import re
from textwrap import dedent

from core.cards import Card, CardType, IngredientCard, TechCard, ActionCard
from core.mechanics import BattleState
import streamlit as st
import core.mechanics as mechanics
from ui.components.inventory import get_ingredient_card_html

def _clean_html(html: str) -> str:
    """清理多行字符串中的换行和多余空格"""
    return re.sub(r'\s+', ' ', html).strip()

def _get_common_card_html(card: Card, border_color: str, type_lbl: str, body_html: str) -> str:
    """内部通用卡片 HTML 生成器"""
    return _clean_html(f"""
    <div style="
        border: 1px solid {border_color};
        background-color: rgba(255, 255, 255, 0.05);
        border-radius: 8px;
        padding: 12px;
        margin-bottom: 8px;
        color: white;
        font-family: sans-serif;
    ">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px;">
            <div style="font-weight: bold; font-size: 1.1em;">
                {card.icon} {card.name}
            </div>
            <div style="font-size: 0.8em; opacity: 0.8; background: rgba(0,0,0,0.3); padding: 2px 6px; border-radius: 4px;">
                {card.cost} ENERGY
            </div>
        </div>
        
        <div style="font-size: 0.85em; opacity: 0.7; margin-bottom: 8px; text-transform: uppercase; letter-spacing: 1px;">
            {type_lbl}
        </div>
        
        <div style="font-size: 0.9em; line-height: 1.4; color: #ddd;">
            {body_html}
        </div>
    </div>
    """)

def get_tech_card_html(card: TechCard) -> str:
    """生成技法卡 HTML"""
    desc = card.description or f"Mod: {card.modifier.name}"
    # Tech card specific styling (Green theme)
    return _get_common_card_html(
        card, 
        border_color="#4ade80", 
        type_lbl="TECHNIQUE", 
        body_html=desc
    )

def get_action_card_html(card: ActionCard) -> str:
    """生成动作卡 HTML"""
    desc = card.description
    if not desc:
        parts = []
        if card.draw_cards: parts.append(f"Draw {card.draw_cards}")
        if card.gain_energy: parts.append(f"Energy +{card.gain_energy}")
        desc = " | ".join(parts)
        
    return _get_common_card_html(
        card, 
        border_color="#60a5fa", 
        type_lbl="ACTION", 
        body_html=desc
    )


def render_card(state: BattleState, card: Card, index: int, key_prefix: str = ""):
    """
    渲染单张卡牌 (交互层)
    负责调用对应的 HTML 生成器进行展示，并处理 Play 按钮逻辑。
    """
    
    # 1. View Layer: Generate HTML
    if isinstance(card, IngredientCard):
        html = get_ingredient_card_html(card)
    elif isinstance(card, TechCard):
        html = get_tech_card_html(card)
    elif isinstance(card, ActionCard):
        html = get_action_card_html(card)
    else:
        # Fallback
        html = _get_common_card_html(card, "#ccc", "UNKNOWN", card.description)
        
    st.markdown(html, unsafe_allow_html=True)
    
    # 2. Interaction Layer: Play Button
    if state:
        can_play = state.energy >= card.cost
        # Unique key is critical
        btn_key = f"play_{state.turn}_{index}_{card.id}_{key_prefix}"
        
        # 按钮文本，附加费用提示
        btn_label = f"Play ({card.cost} E)"
        if not can_play:
            btn_label = "Not Enough Energy"
            
        if st.button(btn_label, key=btn_key, disabled=not can_play, use_container_width=True):
            mechanics.play_card(state, index)
            st.rerun()
    else:
        # 仅展示模式 (Mock Play)
        st.button(f"Play ({card.cost} E)", disabled=True, key=f"static_{card.id}_{key_prefix}", use_container_width=True)