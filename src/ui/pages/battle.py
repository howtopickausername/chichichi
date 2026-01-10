import streamlit as st

from core import gamedata, mechanics
from core.enums import GamePage
from core.mechanics import BattleState
from ui.components.common import ui_system_msg
from core.flow import GameFlow


# 辅助函数
def render_food_config(key_prefix, label, compact=False):
    """
    配置组件
    :param compact: 是否使用紧凑模式 (适合移动端主屏)
    """
    if not compact:
        st.subheader(label)
    else:
        st.markdown(f"**{label}**")
    
    # 1. 选择食材
    # 获取通过 key_prefix 区分的 key，以便保持状态
    k_ing = f"{key_prefix}_ing"
    ing_name = st.selectbox(f"食材", list(gamedata.ALL_INGREDIENTS.keys()), key=k_ing, label_visibility="collapsed" if compact else "visible")
    
    ingredient_func = gamedata.ALL_INGREDIENTS[ing_name]
    ingredient = ingredient_func()
    
    if not compact:
        ui_system_msg(f"_{ingredient.description}_", "concept")
        tags_preview = [f"{t.tag.icon} {t.tag.name}" for t in ingredient.tags if not t.is_hidden]
        if tags_preview:
            st.markdown(f"Tags: {', '.join(tags_preview)}")
        st.markdown("---")
    
    # 3. 选择工艺 (移动端使用 columns 紧凑排列)
    idx_knife = 1 if key_prefix == "lunch" else 0
    k_knife = f"{key_prefix}_knife"
    k_cook = f"{key_prefix}_cook"

    # 使用 gamedata 中的对象列表
    knife_tech = st.radio(
        f"刀工 ({key_prefix})", 
        gamedata.BATTLE_KNIFE_TECHS_LIST, 
        index=idx_knife, 
        key=k_knife,
        format_func=lambda t: t.name,
        horizontal=compact,
        label_visibility="collapsed" if compact else "visible"
    )
    
    cook_tech = st.radio(
        f"烹饪 ({key_prefix})", 
        gamedata.BATTLE_COOK_TECHS_LIST, 
        key=k_cook,
        format_func=lambda t: t.name,
        horizontal=compact,
        label_visibility="collapsed" if compact else "visible"
    )
    
    # 4. 预览计算
    # knife_tech 和 cook_tech 已经是对象了，直接传
    if knife_tech and cook_tech:
        final_tags, duration = mechanics.process_ingredient(ingredient, knife_tech, cook_tech)
    else:
        final_tags, duration = [], 0
    
    # 5. 展示结果
    if not compact:
        st.markdown("##### 🍱 效果预览")
        
    preview_strs = []
    if final_tags:
        for itag in final_tags:
            tag = itag.tag
            color = "green" if tag.polarity > 0 else "red"
            # 移动端简化显示
            preview_strs.append(f":{color}[{tag.icon}{tag.name}]")
        
        effect_str = " ".join(preview_strs) + f" ⏱️{duration}s"
        if compact:
            ui_system_msg(effect_str, "info")
        else:
            st.markdown(effect_str)
            for itag in final_tags: # 桌面端显示详细描述
                 ui_system_msg(f"{itag.tag.name}: {itag.tag.description}", "concept")
    else:
        if compact:
            ui_system_msg("⚠️ 无效果", "warning")
        else:
            ui_system_msg("无有效效果", "warning")
        
    return final_tags, duration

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
        lunch_tags, lunch_duration = render_food_config("lunch", "饭盒配置", compact=False)
        
        # 数据同步：如果是第0回合，强制更新 pending_lunch
        if state.time == 0:
            state.pending_lunch = (lunch_tags, lunch_duration)

    with tab_pocket:
        ui_system_msg("💡 战术口袋是你的 **主动手牌**。在战斗 Tab 点击 [战术口袋] 时生效。", "concept")
        pocket_tags, pocket_duration = render_food_config("pocket", "口袋配置", compact=False)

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
            buff_texts = [f"`{b.name}({b.duration}s)`" for b in state.active_buffs]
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
                    st.session_state.battle_state = mechanics.next_turn(state, pocket_food=(pocket_tags, pocket_duration))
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