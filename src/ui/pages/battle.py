import streamlit as st

from core import mechanics
from core.cards import Card, CardType, IngredientCard, TechCard, ActionCard
from core.flow import GameFlow
from core.mechanics import BattleState
from ui.components.common import ui_system_msg
from ui.components.card_ui import render_card
from ui.components.hud import render_boss_hud, render_player_hud
import core.text_resource as txt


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
    render_boss_hud(state)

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
    render_player_hud(state)

    with st.container():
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
        st.write(f"📚 {txt.UI_DECK}: {len(state.draw_pile)}")
        st.write(f"🗑️ {txt.UI_DISCARD}: {len(state.discard_pile)}")
        
        if st.button(f"{txt.UI_TURN_END} ⏳", type="primary", use_container_width=True):
            mechanics.end_turn(state)
            st.rerun()
            
    with f_c2:
        with st.expander("📜 Battle Logs", expanded=True):
            # 显示最近 5 条日志
            for log in reversed(state.logs[-5:]):
                st.text(log)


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