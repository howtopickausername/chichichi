from core.cards import Card, CardType, IngredientCard, TechCard, ActionCard
from core.mechanics import BattleState
import streamlit as st
import core.mechanics as mechanics

def render_card(state: BattleState, card: Card, index: int, key_prefix: str = ""):
    """渲染单张卡牌"""
    
    # 样式配置
    border_color = "#ccc"
    bg_color = "#f0f2f6"
    emoji = card.icon
    
    if card.type == CardType.INGREDIENT:
        border_color = "#ffcccc" # Reddish
        type_lbl = "Ingredient"
    elif card.type == CardType.TECH:
        border_color = "#ccffcc" # Greenish
        type_lbl = "Tech"
    elif card.type == CardType.ACTION:
        border_color = "#ccccff" # Blueish
        type_lbl = "Action"
    else:
        type_lbl = "Card"
        
    # Card Container
    with st.container(border=True):
        st.markdown(f"**{emoji} {card.name}**")
        st.caption(f"{card.cost} Energy | {type_lbl}")
        
        # Description Construction
        desc = card.description
        if not desc:
            if isinstance(card, IngredientCard):
                desc = f"DMG: {card.base_damage} | BLK: {card.base_block}"
                if card.tags:
                    desc += "\n" + ", ".join([f"[{t.name}]" for t in card.tags])
            elif isinstance(card, TechCard):
                desc = f"Mod: {card.modifier.name}"
            elif isinstance(card, ActionCard):
                if card.draw_cards: desc = f"Draw {card.draw_cards}"
                if card.gain_energy: desc = f"Energy +{card.gain_energy}"
        
        st.markdown(f"<small>{desc}</small>", unsafe_allow_html=True)
        
        # Play Button
        # 如果是 Mock 状态 (index = -1)，可能不需要 play 逻辑，或者由外部控制
        if state:
            can_play = state.energy >= card.cost
            # Unique key is critical
            btn_key = f"play_{state.turn}_{index}_{card.id}_{key_prefix}"
            
            if st.button("Play", key=btn_key, disabled=not can_play, use_container_width=True):
                mechanics.play_card(state, index)
                st.rerun()
        else:
            # 仅展示模式
            st.button("Play", disabled=True, key=f"static_{card.id}_{key_prefix}")
