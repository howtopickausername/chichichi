from typing import Protocol
import copy
import streamlit as st

from core.gamedata import (
    get_rock_mouse, 
    get_moldy_ration, 
    get_tech_chop, 
    get_tech_stir_fry,
    get_starter_deck
)
from core.mechanics import BattleState, start_battle
from core.cards import TechModifier

from ui.components.common import ui_narrative, ui_dialogue, ui_system_msg
from ui.components.inventory import render_ingredient_card
from ui.components.card_ui import render_card
from ui.pages.battle import render_battle


class IntroScriptContext(Protocol):
    """序章/新手引导的脚本上下文"""

    @property
    def step(self) -> int:
        ...

    def go_next(self):
        """进入下一步骤"""
        ...

    def finish(self):
        """结束序章"""
        ...

    def reset(self):
        """重置序章"""
        ...


def script_intro_main(ctx: IntroScriptContext):
    step = ctx.step

    # 0. 序幕
    if step == 0:
        st.title("序幕：大沉默之后")
        st.markdown("---")
        ui_narrative("“大沉默”降临后的第 1095 天。<br>还是只有我一个人。")
        ui_narrative("（呼啸的干冷风声，偶尔夹杂着几声痛苦的咳嗽。）")

        if st.button("...", key="step0_btn"):
            ctx.go_next()

    # 1. 唤醒
    elif step == 1:
        st.progress(0.1, "生命值: 濒死")
        ui_narrative("你躺在一片灰白色的废墟中，视野模糊。背后的背包传来金属碰撞的闷响。")

        ui_dialogue("“喂。别睡。睡了就真凉了，我可不想被人当成遗物再挖出来一次。”", speaker="老黑")

        if st.button("撑起身体", key="step1_btn"):
            ctx.go_next()

    # 2. 拾取物品
    elif step == 2:
        ui_narrative(
            "你费力地撑起身体，一口<b>黑漆漆、满身伤痕的深底锅</b>从背包旁滑了出来。它的锅盖有点松，说话时正噼里啪啦地乱响。")

        c1, c2 = st.columns([1.2, 1])
        with c1:
            ui_dialogue(
                "“抬头，看见前面那玩意儿了吗？对，那块‘石头’。<br>那是只耗子。虽然硬得能砸核桃，但相信我……<br><b>那是肉。</b>”",
                speaker="老黑")
            # 按钮放左边
        with c2:
            st.caption("👀 视野中出现了可获取的物品")
            # 使用 Card UI 展示
            render_card(None, get_rock_mouse(), -1, "intro_pickup")
            
            if st.button("🖐️ 拾取 【石化岩鼠】", type="primary", key="step2_btn"):
                ctx.go_next()

    # 3. 机制教学 Step 1 (技法教学)
    elif step == 3:
        ui_narrative("那口黑锅猛地震了一下，显现出了一张发光的卡片。")
        
        ui_dialogue(
            "“太硬了。这东西生吃会崩掉你仅剩的三颗门牙。”<br>"
            "“用<b>技法</b>。你的这口锅，不仅仅是用来煮东西的，它是你的武器。”<br>"
            "“现在，试试把这张<b>【精切】</b>扔进锅里。”",
            speaker="老黑"
        )
        
        st.markdown("---")
        st.subheader("👨‍� 教学：技法 (Tech)")
        ui_system_msg("💡 **概念**: 技法卡 (Tech) 不会直接造成伤害，而是会 **修饰 (Modify)** 下一张打出的食材。", "concept")
        
        # 1. 初始化 Mock State
        if "tutorial_tech_state" not in st.session_state:
            s = BattleState()
            s.hand = [get_tech_chop()] # 只发一张精切
            s.energy = 3
            st.session_state.tutorial_tech_state = s
            
        state = st.session_state.tutorial_tech_state
        
        # 2. 渲染手牌区 (简化版)
        st.caption("🖐️ 你的手牌")
        if state.hand:
            render_card(state, state.hand[0], 0, "tut_tech")
        else:
            st.info("手牌已打出")

        # 3. 渲染锅 (简单展示)
        st.caption("🥘 锅的状态")
        if state.pot_modifiers:
            mod = state.pot_modifiers[0]
            st.success(f"🔥 **{mod.name}** 已生效！\n\n(下一张食材伤害 x{mod.damage_multiplier})")
            
            if st.button("下一步: 放入食材", type="primary"):
                del st.session_state.tutorial_tech_state #清理
                ctx.go_next()
        else:
            st.warning("锅是空的。")


    # 4. 机制教学 Step 2 (食材 Combo)
    elif step == 4:
        ui_dialogue(
            "“很好。现在锅里已经充满了锐利的刀意。”<br>"
            "“把那只硬邦邦的耗子扔进去。看着它被切成完美的薄片。”",
            speaker="老黑"
        )
        
        st.markdown("---")
        st.subheader("🥩 教学：食材烹饪 (Cooking)")
        ui_system_msg(
            "💡 **概念**: 食材卡 (Ingredient) 是伤害和效果的载体。打出食材时，它会吸收锅里所有的 Modifier，产生最终效果。",
            "concept")
            
        # 1. 初始化 Mock State
        if "tutorial_combo_state" not in st.session_state:
            s = BattleState()
            # 预设环境：锅里已经有精切
            tech_card = get_tech_chop()
            s.pot_modifiers.append(tech_card.modifier)
            
            # 手牌：石化岩鼠
            s.hand = [get_rock_mouse()]
            s.energy = 2
            st.session_state.tutorial_combo_state = s
            
        state = st.session_state.tutorial_combo_state
        
        # 2. 展示区域
        c1, c2 = st.columns(2)
        with c1:
            st.caption("🥘 锅内环境 (Modifier)")
            for mod in state.pot_modifiers:
                st.success(f"**{mod.name}**\n\n伤害 x{mod.damage_multiplier}")
                
        with c2:
            st.caption("🖐️ 你的手牌")
            if state.hand:
                render_card(state, state.hand[0], 0, "tut_ing")
            else:
                st.info("食材已入锅！")
                
        # 3. 结果反馈 (Logs from state)
        if state.logs:
             with st.expander("📜 战斗记录", expanded=True):
                for log in state.logs:
                    st.text(log)
                    
        # 4. 判定
        if not state.hand and not state.pot_modifiers:
            # 成功打出食材，且消耗了 modifier
            ui_system_msg("✅ 完美！石化岩鼠被切成了生鱼片般的薄片，石化外壳完全不构成阻碍！", "success")
            st.metric("💥 最终伤害", "15", delta="+5 (精切加成)")
            
            if st.button("🔥 开始实战", type="primary", key="step4_finish"):
                del st.session_state.tutorial_combo_state
                ctx.go_next()


    # 5. 实战演练 (Full Battle Demo)
    elif step == 5:
        ui_dialogue("“注意！有东西靠近了！是只**【巨型相位蜘蛛】**！”<br>“别慌，用你刚才学到的。洗牌，抽牌，做菜！”",
                    speaker="老黑")

        # 1. 初始化实战
        if "intro_battle_state" not in st.session_state:
            # 创建一个特殊的教学用 Deck
            deck = []
            deck.extend([get_rock_mouse() for _ in range(2)])
            deck.append(get_moldy_ration())
            deck.append(get_tech_chop())
            deck.append(get_tech_stir_fry())
            
            s = start_battle(deck)
            # 削弱 Boss 血量以便教学
            s.boss_hp = 30
            s.boss_max_hp = 30
            
            st.session_state.intro_battle_state = s
            # HACK: 是为了 render_battle 能读取
            st.session_state.battle_state = s

        # 2. 渲染通用战斗界面
        render_battle()
        
        state = st.session_state.battle_state
        
        # 3. 胜利判定
        if state.is_game_over and state.is_win:
            if st.button("胜利！继续..."):
                del st.session_state.intro_battle_state # 清理
                ctx.go_next()
        elif state.is_game_over and not state.is_win:
             if st.button("重试"):
                 del st.session_state.intro_battle_state
                 st.rerun()

    # 6. 结算
    elif step == 6:
        st.balloons()
        ui_system_msg("✅ 恭喜！你已经掌握了生存的基本技巧。", "success")
        
        ui_dialogue(
            "“看来你还没生锈。这只是开始，这片荒原上能吃的东西还多着呢。”",
            speaker="老黑")

        if st.button("进入营地", type="primary", key="step_finish"):
            ctx.finish()

    else:
        # 兜底
        ui_system_msg("教程流程已更新，正在重置进度...", "warning")
        ctx.reset()