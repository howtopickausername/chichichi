import streamlit as st

from core import mechanics
from core.cards import Card, CardType, IngredientCard, TechCard, ActionCard
from core.flow import GameFlow
from core.mechanics import BattleState
from ui.components.common import ui_system_msg


def render_battle():
    # --- Sidebar: 调试菜单 ---
    with st.sidebar:
        st.title("⚙️ Debug Menu")
        if st.button("🏠 Force Return Title"):
            GameFlow.start_new_game()
        
        st.divider()
        st.write("Debug State:")
        if "battle_state" in st.session_state:
            s = st.session_state.battle_state
            st.write(f"Turn: {s.turn}")
            st.write(f"Phase: Player")

    # 1. 获取状态
    state = st.session_state.battle_state

    # 2. 检查游戏结束
    if state.is_game_over:
        render_game_over(state)
        return

    # 3. 布局：分为 Top(Boss), Middle(Pot), Bottom(Player)
    
    # --- TOP: BOSS AREA ---
    with st.container():
        c1, c2 = st.columns([1, 3])
        with c1:
            st.image("https://api.dicebear.com/9.x/bottts-neutral/svg?seed=Boss", width=100)
        
        with c2:
            st.subheader(f"BOSS (HP: {state.boss_hp}/{state.boss_max_hp})")
            
            # HP Bar
            boss_pct = max(0.0, min(1.0, state.boss_hp / state.boss_max_hp))
            st.progress(boss_pct)
            
            # Intent Display
            intent_icon = "⚔️" if state.boss_next_damage > 0 else "💤"
            dmg_text = f"{state.boss_next_damage} DMG" if state.boss_next_damage > 0 else "Prepare"
            st.info(f"**Intent**: {intent_icon} {state.boss_intent} ({dmg_text})")
            
    st.divider()

    # --- MIDDLE: THE POT (Modifiers) ---
    with st.container():
        st.markdown("### 🥘 The Pot (Active Modifiers)")
        
        if not state.pot_modifiers:
            st.caption("The pot is clean. Add ingredients directly or use Tech to spice it up.")
        else:
            # 使用横向排列展示锅里的 Modifier
            cols = st.columns(len(state.pot_modifiers) + 1)
            for i, mod in enumerate(state.pot_modifiers):
                with cols[i]:
                    st.success(f"**{mod.name}**\n\n×{mod.damage_multiplier} DMG")
    
    st.divider()

    # --- BOTTOM: PLAYER AREA ---
    with st.container():
        # Player Stats
        p_c1, p_c2, p_c3 = st.columns(3)
        with p_c1:
            st.metric("❤️ HP", f"{state.player_hp}/{state.player_max_hp}")
        with p_c2:
            st.metric("🛡️ Block", f"{state.player_block}")
        with p_c3:
            # Energy Visualization
            e_str = "🔵" * state.energy + "⚪" * (state.max_energy - state.energy)
            st.metric("⚡ Energy", f"{state.energy}/{state.max_energy}", delta=None)
            st.caption(e_str)

        st.markdown("#### 🃏 Hand")
        
        if not state.hand:
            st.caption("No cards in hand.")
        else:
            # 渲染手牌
            # Streamlit 的 Columns 不能太多，如果手牌很多可能需要换行
            # 这里简单处理，假设手牌上限 10 张，分行显示
            
            row1 = st.columns(5)
            row2 = st.columns(5)
            all_cols = row1 + row2
            
            for i, card in enumerate(state.hand):
                if i >= 10: break # Safety break
                
                with all_cols[i]:
                    render_card(state, card, i)

    st.divider()
    
    # --- FOOTER: CONTROLS & LOGS ---
    f_c1, f_c2 = st.columns([1, 3])
    with f_c1:
        st.write(f"📚 Deck: {len(state.draw_pile)}")
        st.write(f"🗑️ Discard: {len(state.discard_pile)}")
        
        if st.button("End Turn ⏳", type="primary", use_container_width=True):
            mechanics.end_turn(state)
            st.rerun()
            
    with f_c2:
        with st.expander("📜 Battle Logs", expanded=True):
            # 显示最近 5 条日志
            for log in reversed(state.logs[-5:]):
                st.text(log)


def render_card(state: BattleState, card: Card, index: int):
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
        can_play = state.energy >= card.cost
        if st.button("Play", key=f"play_{state.turn}_{index}_{card.id}", disabled=not can_play, use_container_width=True):
            mechanics.play_card(state, index)
            st.rerun()


def render_game_over(state: BattleState):
    st.title("Battle Ended")
    
    if state.is_win:
        ui_system_msg("🎉 VICTORY! The dish is served!", "success")
        st.balloons()
        if st.button("Return to Camp"):
            GameFlow.battle_victory_to_camp()
    else:
        ui_system_msg("💀 DEFEAT... You became the ingredient.", "error")
        if st.button("Try Again"):
            # Reset logic should be in GameFlow or here
            # For MVP, simpler to just start new game or reset state
            GameFlow.start_new_game()