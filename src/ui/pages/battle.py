import streamlit as st

import core.text_resource as txt
from core import mechanics
from core.flow import GameFlow
from core.mechanics import BattleState
from ui.components.card_ui import render_card
from ui.components.common import ui_system_msg, clean_html
from ui.components.hud import render_boss_hud, render_player_hud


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

    # --- TOP: SETTINGS & BOSS AREA ---
    # Compact settings button
    c_set_space, c_set_btn = st.columns([1, 0.1])
    with c_set_btn:
        if st.button("⚙️", help="Settings / Menu"):
             ui_system_msg("Game Paused. (Use '>' top-left for menu)", "info")

    render_boss_hud(state)

    st.divider()

    # --- MIDDLE: THE POT (Modifiers) ---
    with st.container():
        st.markdown("### 🥘 The Pot (Active Modifiers)")

        pot_html = '<div class="pot-compact-container">'
        
        if not state.pot_modifiers:
             pot_html += '<div style="color:#888; font-style:italic; padding: 4px;">The pot is clean. Add ingredients!</div>'
        else:
             for mod in state.pot_modifiers:
                 pot_html += f"""
                 <div class="pot-item-compact">
                    <div class="pot-icon">🍲</div>
                    <div class="pot-text" style="font-weight:bold;">{mod.name}</div>
                    <div class="pot-text" style="color:#ff6b6b">x{mod.damage_multiplier}</div>
                 </div>
                 """
        pot_html += '</div>'
        
        st.markdown(clean_html(pot_html), unsafe_allow_html=True)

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
                if i >= 10: break  # Safety break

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