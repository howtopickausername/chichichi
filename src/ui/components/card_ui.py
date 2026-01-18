import re
from dataclasses import dataclass
from typing import List

import streamlit as st

import core.text_resource as txt
from core.cards import Card, IngredientCard, TechCard, ActionCard, Tag
from core.mechanics import BattleState, play_card, preview_card_effect, get_card_final_cost
from ui.components.common import clean_html


# --- 1. View Models ---

@dataclass
class CardTagView:
    name: str
    icon: str
    desc: str
    is_negative: bool = False
    is_suppressed: bool = False # 新增：已被抑制


@dataclass
class CardView:
    id: str
    name: str
    icon: str
    description: str  # Assuming this acts as Flavor Text now
    cost: int
    cost_text: str  # New: e.g. "⚡2"
    card_type_name: str
    stats_text: str = ""  # Functional description/Stats
    tags: List[CardTagView] = None
    border_color: str = "rgba(255, 255, 255, 0.2)"
    bg_color: str = "rgba(30, 30, 35, 0.95)"
    header_color: str = "#333"  # New: Header background color
    
    # New Fields for Dynamic Feedback
    stats_html: str = ""       # If set, overrides stats_text with custom HTML (colors, diffs)
    cost_html: str = ""        # If set, overrides cost_text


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


def _format_diff_val(base: int, effective: int, icon: str) -> str:
    """Helper to format value like '10' -> '15 (+50%)' with colors"""
    if base == effective:
        return f"{icon} {base}"
    
    diff = effective - base
    if diff > 0:
        color = "#4ade80" # Green
        arrow = "▲"
        diff_str = f" +{diff}"
    else:
        color = "#f87171" # Red
        arrow = "▼"
        diff_str = f" {diff}"
        
    return f"""
    <span style="display:inline-flex; align-items:center;">
        <span style="opacity:0.6; font-size:0.8em; margin-right:4px;"><s>{base}</s></span>
        <span style="color: {color}; font-weight: bold;">
             {icon} {effective} <span style="font-size:0.7em;">({arrow}{diff_str})</span>
        </span>
    </span>
    """


# --- 3. Converters (Model -> View) ---

def _create_tag_view(tag: Tag, is_suppressed: bool = False) -> CardTagView:
    return CardTagView(
        name=tag.name,
        icon=tag.icon,
        desc=tag.description,
        is_negative=tag.is_negative,
        is_suppressed=is_suppressed
    )


def _card_to_view(card: Card, state: BattleState = None) -> CardView:
    """Factory to convert any Card subclass into a unified View Model"""

    # Base cost calculation
    final_cost = card.cost
    if state:
        final_cost = get_card_final_cost(state, card)
        
    cost_str = f"⚡{card.cost}"
    cost_html = ""
    
    if final_cost != card.cost:
        cost_html = f"<span style='color:#4ade80'>⚡{final_cost}</span>" # Green if reduced
    else:
        cost_html = f"⚡{final_cost}"

    # Default type name (Fallback)
    type_name = "Card"

    if isinstance(card, IngredientCard):
        type_name = txt.TYPE_INGREDIENT
    elif isinstance(card, TechCard):
        type_name = txt.TYPE_TECHNIQUE
    elif isinstance(card, ActionCard):
        type_name = txt.TYPE_ACTION

    view = CardView(
        id=card.id,
        name=card.name,
        icon=card.icon,
        description=card.description,
        cost=card.cost,
        cost_text=cost_str,
        cost_html=cost_html,
        card_type_name=type_name,
        tags=[],
        header_color="#444"  # Fallback
    )

    if isinstance(card, IngredientCard):
        view.border_color = "rgba(255, 255, 255, 0.3)"
        view.header_color = "#3a5a40"  # Organic Green

        # Stats Logic (Base stats)
        stats_parts = []
        
        # Calculate Effective Values
        final_damage = card.base_damage
        final_block = card.base_block
        active_tags = card.tags # Default
        suppressed_tags = [] # Default
        
        if state:
            preview = preview_card_effect(state, card)
            final_damage = preview.final_damage
            final_block = preview.final_block
            active_tags = preview.active_tags
            suppressed_tags = preview.suppressed_tags
        
        # Build Stats HTML
        stats_html_buffer = []
        
        if card.base_damage > 0 or final_damage > 0:
            if state:
                 stats_html_buffer.append(_format_diff_val(card.base_damage, final_damage, "⚔️"))
            else:
                 stats_html_buffer.append(f"⚔️ {card.base_damage}")
                 
        if card.base_block > 0 or final_block > 0:
             if state:
                 stats_html_buffer.append(_format_diff_val(card.base_block, final_block, "🛡️"))
             else:
                 stats_html_buffer.append(f"🛡️ {card.base_block}")
        
        if not state:
            view.stats_text = "   ".join(stats_parts) # Fallback for no state
        else:
            view.stats_html = " &nbsp;&nbsp; ".join(stats_html_buffer)

        # Tags Logic
        # 1. 正常 Tags
        view_tags = [_create_tag_view(t) for t in active_tags]
        # 2. 被抑制 Tags (显示在后面)
        view_tags.extend([_create_tag_view(t, is_suppressed=True) for t in suppressed_tags])
        
        view.tags = view_tags

    elif isinstance(card, TechCard):
        view.card_type_name = txt.TYPE_TECHNIQUE
        view.border_color = "#ef4444"  # Red
        view.header_color = "#991b1b"  # Deep Red/Metal

        # Logic: Extract stats from modifier
        stats = []
        mod = card.modifier
        if mod.damage_multiplier != 1.0:
            stats.append(f"⚔️ x{mod.damage_multiplier}")
        if mod.block_multiplier != 1.0:
            stats.append(f"🛡️ x{mod.block_multiplier}")
        if mod.remove_negative_tags:
            stats.append("Purify")

        view.stats_text = " | ".join(stats) if stats else "Utility"

    elif isinstance(card, ActionCard):
        view.card_type_name = txt.TYPE_ACTION
        view.border_color = "#3b82f6"  # Blue
        view.header_color = "#1e3a8a"  # Dark Blue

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

    # 如果被抑制，添加特殊样式
    suppressed_style = ""
    if tag.is_suppressed:
        style_cls += " tag-suppressed" # 添加 CSS 类以便后续可能的 CSS 扩展
        suppressed_style = "opacity: 0.5; text-decoration: line-through; filter: grayscale(100%);"
        # 也可以加个小图标
        desc_html = f"<span style='color:inherit'>🚫</span> {desc_html}"

    raw_html = f"""
        <div class="game-tag-long {style_cls}" style="{suppressed_style}">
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


def get_card_html(card: Card, state: BattleState = None) -> str:
    """Unified HTML generator for all card types"""
    view = _card_to_view(card, state)

    # Generate Tags HTML
    tags_html = ""
    if view.tags:
        badges = "".join([_render_tag_badge(t) for t in view.tags])
        tags_html = clean_html(f"""
            <div class="tag-section">
                {badges}
            </div>
        """)

    # Dynamic Styles
    card_border = f"border: 2px solid {view.border_color};"
    header_bg = f"background: {view.header_color};"
    
    # Use cost_html if available, else cost_text
    display_cost = view.cost_html if view.cost_html else view.cost_text
    
    # Use stats_html if available, else stats_text
    display_stats = view.stats_html if view.stats_html else view.stats_text

    # HTML Structure
    html = clean_html(f"""
    <div class="ing-card" style="{card_border} min-height: 260px; display: flex; flex-direction: column; overflow: hidden; background: #222;">
        
        <!-- Header: Name + Cost -->
        <div class="card-header" style="{header_bg} padding: 8px 12px; display: flex; justify-content: space-between; align-items: center; color: white;">
            <div style="display: flex; flex-direction: column; line-height: 1.1;">
                <div style="font-weight: bold; font-size: 1.1em; display: flex; align-items: center; gap: 6px;">
                     <span>{view.icon}</span>
                     <span>{view.name}</span>
                </div>
                <div style="font-size: 0.65em; opacity: 0.8; margin-left: 2px; text-transform: uppercase; letter-spacing: 0.5px;">
                    {view.card_type_name}
                </div>
            </div>
            <div style="font-family: monospace; font-size: 1.25em; font-weight: bold; background: rgba(0,0,0,0.3); padding: 4px 8px; border-radius: 4px; border: 1px solid rgba(255,255,255,0.1);">
                {display_cost}
            </div>
        </div>
        
        <!-- Body: Stats -> Tags -> Flavor -->
        <div class="card-body" style="padding: 10px; flex-grow: 1; display: flex; flex-direction: column; gap: 8px;">
            
            <!-- Stats / Effects (Prominent) -->
            <div class="stats-box" style="font-weight: bold; color: #fff; font-size: 1.2em; background: rgba(0,0,0,0.3); padding: 8px; border-radius: 6px; text-align: center; border: 1px solid rgba(255,255,255,0.05); margin-bottom: 4px;">
                {display_stats}
            </div>

            <!-- Tags (Ingredients only usually) -->
            {tags_html}
            
            <!-- Spacer to push flavor to bottom -->
             <div style="flex-grow: 1;"></div>

            <!-- Flavor Text (Demoted) -->
             <div style="border-top: 1px solid rgba(255,255,255,0.1); margin: 4px 0;"></div>
            <div style="font-size: 0.85em; color: #888; font-style: italic; opacity: 0.7; padding-top: 2px;">
                {view.description}
            </div>
            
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
    html = get_card_html(card, state)
    st.markdown(html, unsafe_allow_html=True)

    # 2. Interaction Layer: Play Button
    # Put button in a small container right below the card
    # To mimic "Action Bar", we use a full-width primary button

    if state:
        real_cost = get_card_final_cost(state, card)
        can_play = state.energy >= real_cost
        btn_key = f"play_{state.turn}_{index}_{card.id}_{key_prefix}"

        btn_label = f"{txt.UI_PLAY} ({real_cost} {txt.UI_COST_ENERGY})"
        if not can_play:
            btn_label = txt.UI_NOT_ENOUGH_ENERGY

        # Use primary for play, secondary for disabled
        type_ = "primary" if can_play else "secondary"

        if st.button(btn_label, key=btn_key, disabled=not can_play, type=type_, use_container_width=True):
            play_card(state, index)
            st.rerun()
    else:
        # Static mode
        st.button(f"{txt.UI_PLAY} ({card.cost})", disabled=True, key=f"static_{card.id}_{key_prefix}",
                  use_container_width=True)