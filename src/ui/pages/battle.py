import streamlit as st

from core import mechanics, gamedata
from core.flow import GameFlow
from core.mechanics import BattleState
from ui.components.common import ui_system_msg
from ui.components.cooking import render_food_config


def render_battle():
    # --- Sidebar: 仅保留辅助功能 ---
    with st.sidebar:
        st.title("⚙️ 系统菜单")
        if st.button("🏠 返回标题"):
            GameFlow.start_new_game()

    history = st.session_state.history
    state = st.session_state.battle_state

    # 使用 Tabs 分离关注点
    tab_battle, tab_pocket, tab_lunch = st.tabs(["⚔️ 战斗 (Main)", "🎒 战术口袋 (Pocket)", "🍱 后勤饭盒 (Lunch)"])

    # --- 1. 先渲染配置 Tab，以便获取当前配置数据给战斗页使用 ---

    with tab_lunch:
        ui_system_msg("💡 饭盒里的食物会在 **每回合开始时** 自动食用。适合放置持续回血或叠甲的 Buff。", "concept")
        
        # 选择食材
        l_ing_key = "lunch_select_ing"
        l_ing_options = list(gamedata.ALL_INGREDIENTS.keys())
        l_ing_name = st.selectbox("选择饭盒食材", l_ing_options, key=l_ing_key)
        
        lunch_ing = gamedata.ALL_INGREDIENTS[l_ing_name]() # 实例化
        
        lunch_k, lunch_c, lunch_tags, lunch_duration, lunch_logs = render_food_config(lunch_ing, "lunch", "饭盒配置")

        from ui.components.cooking import render_cooking_result
        if lunch_k and lunch_c:
             render_cooking_result(lunch_ing, lunch_k, lunch_c, lunch_tags, lunch_duration, lunch_logs)

        # 数据同步：如果是第0回合，强制更新 pending_lunch
        if state.time == 0:
            state.pending_lunch = (lunch_tags, lunch_duration)

    with tab_pocket:
        ui_system_msg("💡 战术口袋是你的 **主动手牌**。在战斗 Tab 点击 [战术口袋] 时生效。", "concept")
        
        # 选择食材
        p_ing_key = "pocket_select_ing"
        p_ing_options = list(gamedata.ALL_INGREDIENTS.keys())
        # 默认选中一个如果不为空
        p_ing_name = st.selectbox("选择战术口袋食材", p_ing_options, key=p_ing_key)
        
        pocket_ing = gamedata.ALL_INGREDIENTS[p_ing_name]()
        
        pocket_k, pocket_c, pocket_tags, pocket_duration, pocket_logs = render_food_config(pocket_ing, "pocket", "口袋配置")

        from ui.components.cooking import render_cooking_result
        if pocket_k and pocket_c:
             render_cooking_result(pocket_ing, pocket_k, pocket_c, pocket_tags, pocket_duration, pocket_logs)

    # --- 2. 渲染战斗主界面 ---
    with tab_battle:
        # HUD 区
        c_time, c_boss, c_player = st.columns([1, 2, 2])

        with c_time:
            st.metric("⏱️", f"{state.time}s")

        with c_boss:
            intent = mechanics.get_boss_intent(state.time + 1)
            st.write(f"🔴 **BOSS** | ⚠️ **{intent}**")
            boss_pct = max(0.0, min(1.0, state.boss_hp / 200))
            st.progress(boss_pct, f"{state.boss_hp}")

        with c_player:
            st.write(f"🟢 **Player**")
            hp_pct = max(0.0, min(1.0, state.player_hp / state.player_max_hp))
            st.progress(hp_pct, f"{state.player_hp}")

        # Buff
        if state.active_buffs:
            # 信号系统更新：使用 get_remaining 计算剩余时间
            buff_texts = [f"`{b.name}({b.get_remaining(state.time)}s)`" for b in state.active_buffs]
            st.markdown(" ".join(buff_texts))
        else:
            ui_system_msg("No Active Buffs", "concept")

        st.divider()

        if not state.is_game_over:
            # Action Buttons
            act_col1, act_col2 = st.columns([2, 1], gap="small")
            with act_col1:
                # 生成动态按钮文本
                pocket_desc = " ".join([t.tag.name for t in pocket_tags]) if pocket_tags else "空"
                btn_label = f"🥡 战术口袋\n({pocket_desc})"

                if st.button(btn_label, type="primary", use_container_width=True):
                    history.append(state.clone())
                    st.session_state.battle_state = mechanics.next_turn(state,
                                                                        pocket_food=(pocket_tags, pocket_duration))
                    st.rerun()

            with act_col2:
                if st.button("⏩ 空过\n(Wait)", use_container_width=True):
                    history.append(state.clone())
                    st.session_state.battle_state = mechanics.next_turn(state, pocket_food=None)
                    st.rerun()

            # 配置提示
            if not pocket_tags:
                ui_system_msg("👉 口袋空空如也。去 **[🎒 战术口袋]** 标签页配置你的下一餐！", "info")

            st.markdown("---")

            # C. 辅助操作
            sub_c1, sub_c2 = st.columns(2)
            with sub_c1:
                if st.button("⏪ 撤回 (Undo)", use_container_width=True):
                    if history:
                        st.session_state.battle_state = history.pop()
                        st.rerun()
            with sub_c2:
                if st.button("🔄 重置 (Reset)", use_container_width=True):
                    st.session_state.battle_state = BattleState()
                    st.session_state.history = []
                    st.rerun()

        else:
            # 战斗结束，检查胜负
            if state.player_hp <= 0:
                ui_system_msg("💀 胜负已分：你倒下了...", "error")
                if st.button("重新挑战", type="primary", use_container_width=True):
                    st.session_state.battle_state = BattleState()
                    st.session_state.history = []
                    st.rerun()
            elif state.boss_hp <= 0:
                # TODO: Mechanics里还没判定 Boss 死亡，临时在这用 HP<=0 判断
                # 如果有 on_battle_finish 回调，应该在这里触发
                # 这里我们直接调用 GameFlow
                ui_system_msg("🎉 胜利！", "success")
                st.balloons()
                if st.button("前往营地", type="primary", use_container_width=True):
                    GameFlow.battle_victory_to_camp()

    # --- 3. 日志区 (全局) ---
    with st.expander("📜 战斗日志 (Logs)", expanded=False):
        for msg in reversed(state.logs):
            st.text(msg)