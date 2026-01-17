import re
from typing import List, Optional
from dataclasses import dataclass

import streamlit as st
from core.cards import Card, CardType, IngredientCard, TechCard, ActionCard, Tag
from core.mechanics import BattleState, play_card
import core.text_resource as txt
from ui.components.common import clean_html

# --- 1. View Models ---

@dataclass
class CardTagView:
    name: str
    icon: str
    desc: str
    is_negative: bool = False

@dataclass
class CardView:
    id: str
    name: str
    icon: str
    description: str
    cost: int
    card_type_name: str
    stats_text: str = "" # e.g. "⚔️ 10 | 🛡️ 5" or "Draw 2"
    tags: List[CardTagView] = None
    border_color: str = "rgba(255, 255, 255, 0.2)" # Default border
    bg_color: str = "rgba(30, 30, 35, 0.95)" # Default bg

# --- 2. Helper Functions ---

def _clean_html(html: str) -> str:
    """清理多行字符串中的换行和多余空格"""
    return re.sub(r'\s+', ' ', html).strip()

def _format_tag_desc(text: str, is_negative: bool) -> str:
    """格式化 Tag 描述文本，自动给数字染色"""
    if not text:
        return ""
    pattern = r"([+\-]?\d+(?:\.\d+)?%?)"
    span_class = "val-neg" if is_negative else "val-pos"
    def replacer(match):
        return f"<span class='{span_class}'>{match.group(1)}</span>"
    return re.sub(pattern, replacer, text)

# --- 3. Converters (Model -> View) ---

def _create_tag_view(tag: Tag) -> CardTagView:
    return CardTagView(
        name=tag.name,
        icon=tag.icon,
        desc=tag.description,
        is_negative=tag.is_negative
    )

def _card_to_view(card: Card) -> CardView:
    """Factory to convert any Card subclass into a unified View Model"""
    
    view = CardView(
        id=card.id,
        name=card.name,
        icon=card.icon,
        description=card.description,
        cost=card.cost,
        card_type_name="", 
        tags=[]
    )
    
    if isinstance(card, IngredientCard):
        view.card_type_name = txt.TYPE_INGREDIENT
        view.border_color = "rgba(255, 255, 255, 0.3)"
        
        # Stats Logic
        stats_parts = []
        if card.base_damage > 0: stats_parts.append(f"⚔️ {card.base_damage}")
        if card.base_block > 0: stats_parts.append(f"🛡️ {card.base_block}")
        view.stats_text = " | ".join(stats_parts)
        
        # Tags Logic
        view.tags = [_create_tag_view(t) for t in card.tags]
        
    elif isinstance(card, TechCard):
        view.card_type_name = txt.TYPE_TECHNIQUE
        view.border_color = "#4ade80" # Green for Tech
        
        # Customize Desc if empty
        if not view.description:
            view.description = f"Modifier: {card.modifier.name}"
            
        # Tech has no direct stats usually, maybe cost is enough
        view.stats_text = f"{txt.UI_COST_ENERGY}: {card.cost}"
        
    elif isinstance(card, ActionCard):
        view.card_type_name = txt.TYPE_ACTION
        view.border_color = "#60a5fa" # Blue for Action
        
        # Stats Logic for Actions (Draw/Energy)
        parts = []
        if card.draw_cards: parts.append(f"Draw {card.draw_cards}")
        if card.gain_energy: parts.append(f"Energy +{card.gain_energy}")
        view.stats_text = " | ".join(parts)
        
        if not view.description:
             view.description = "Immediate Effect"
             
    return view

# --- 4. HTML Generation ---

def _render_tag_badge(tag: CardTagView) -> str:
    style_cls = "tag-neg" if tag.is_negative else "tag-pos"
    desc_html = _format_tag_desc(tag.desc, tag.is_negative)
    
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
    return clean_html(raw_html)

def get_card_html(card: Card) -> str:
    """Unified HTML generator for all card types"""
    view = _card_to_view(card)
    
    # Generate Tags HTML
    tags_html = ""
    if view.tags:
        badges = "".join([_render_tag_badge(t) for t in view.tags])
        tags_html = clean_html(f"""
            <div class="tag-section">
                <div class="tag-row">
                    {badges}
                </div>
            </div>
        """)
    
    # Dynamic Border Style
    card_style = f"border: 1px solid {view.border_color};"
    
    # HTML Structure (Matches .ing-card in CSS)
    # Added min-height to ensure alignment
    html = clean_html(f"""
    <div class="ing-card" style="{card_style} min-height: 250px; position: relative;">
        <!-- Header -->
        <div class="ing-header">
            <div class="ing-emoji">{view.icon}</div>
            <div class="ing-title-area">
                <div class="ing-name">{view.name}</div>
                <div class="ing-desc">{view.description}</div>
                <div class="ing-stats" style="color: #ddd; font-weight: bold; margin-top: 4px;">
                   {view.stats_text}
                </div>
            </div>
        </div>
        
        <!-- Body (Tags) -->
        <div class="ing-body">
            {tags_html}
        </div>
        
        <!-- Footer / Type Label -->
        <div style="
            position: absolute; 
            bottom: 8px; 
            right: 12px; 
            font-size: 0.7em; 
            opacity: 0.5; 
            text-transform: uppercase;">
            {view.card_type_name}
        </div>
    </div>
    """)
    return html

# --- 5. Main Render Function ---

def render_card(state: BattleState, card: Card, index: int, key_prefix: str = ""):
    """
    渲染单张卡牌 (交互层)
    """
    
    # 1. View Layer: Generate HTML
    html = get_card_html(card)
    st.markdown(html, unsafe_allow_html=True)
    
    # 2. Interaction Layer: Play Button
    # Put button in a small container right below the card
    # To mimic "Action Bar", we use a full-width primary button
    
    if state:
        can_play = state.energy >= card.cost
        btn_key = f"play_{state.turn}_{index}_{card.id}_{key_prefix}"
        
        btn_label = f"{txt.UI_PLAY} ({card.cost} {txt.UI_COST_ENERGY})"
        if not can_play:
            btn_label = txt.UI_NOT_ENOUGH_ENERGY
            
        # Use primary for play, secondary for disabled
        type_ = "primary" if can_play else "secondary"
        
        if st.button(btn_label, key=btn_key, disabled=not can_play, type=type_, use_container_width=True):
            play_card(state, index)
            st.rerun()
    else:
        # Static mode
        st.button(f"{txt.UI_PLAY} ({card.cost})", disabled=True, key=f"static_{card.id}_{key_prefix}", use_container_width=True)