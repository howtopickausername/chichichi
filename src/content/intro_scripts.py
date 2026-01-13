from typing import Protocol

import streamlit as st

from core.gamedata import get_rock_mouse, get_moldy_ration
from ui.components.common import ui_narrative, ui_dialogue, ui_system_msg
from ui.components.inventory import render_ingredient_card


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
            render_ingredient_card(get_rock_mouse())
            if st.button("🖐️ 拾取 【石化岩鼠】", type="primary", key="step2_btn"):
                ctx.go_next()

    # 3. 机制教学 Step 1 (饭盒)
    elif step == 3:

        ui_narrative("那口黑锅猛地震了一下，锅盖‘匡当’之声，似乎对你的迟钝很不满。")

        ui_dialogue(
            "“行了，别在那发呆。听好，在这个鬼地方活着只有两个规矩。”<br>"
            "“第一，<b>哪怕是垃圾，也别浪费。</b>”<br>"
            "“把你口袋里那块发霉的口粮拿出来。虽然它很难吃，但能让你多活几分钟。”",
            speaker="老黑"
        )

        st.markdown("---")
        st.subheader("🎒 饭盒")
        ui_system_msg("💡 **概念**: 饭盒里的食物会在 **每回合开始** 自动食用。适合放置增加防御、持续回血的「基底」食物。",
                      "concept")

        c1, c2 = st.columns([1, 1])
        with c1:
            st.markdown("👈 **老黑的建议**")
            st.write("“对于这种垃圾，用**粗切**把它撕碎，然后**慢炖**把烂肉煮化。”")
            st.write("“别搞什么花样，我们只需要它提供热量（生命值回复）。”")
            st.caption("(请在右侧还原老黑的配置)")

            render_ingredient_card(get_moldy_ration())

        with c2:
            from ui.components.cooking import render_food_config

            # 教学中由于剧情需要，强制使用发霉口粮
            target_ingredient = get_moldy_ration()
            
            k, c, tags, duration, logs = render_food_config(
                target_ingredient, 
                key_prefix="intro_lunch",
                label="饭盒配置"
            )
            
            if k and c:
                from ui.components.cooking import render_cooking_result
                render_cooking_result(target_ingredient, k, c, tags, duration, logs)

        # 目标：发霉的干粮 -> 经过烹饪 -> 应该没有负面特性，且持续时间长

        # 判断：
        # 选择了：发霉的干粮
        # 包含"回血"Tag
        # 时长大于10秒
        is_regenerating = any(t.tag.name == "回血" or t.tag.name == "充饥" for t in tags)
        is_long_lasting = duration > 10

        if is_regenerating and is_long_lasting:
            ui_system_msg("✅ 完美！这坨糊糊虽然难看，但能让你活下去。", "success")
            if st.button("🔽 将口粮塞入 [饭盒]", key="step3_btn", type="primary"):
                ctx.go_next()
        else:
            ui_system_msg("❌ 老黑很不满：“你是听不懂人话吗？粗切！慢炖！我们要的是持续回血！”", "warning")
            st.button("配置未达标", disabled=True)


    # 4. 机制教学 Step 2 (口袋)
    elif step == 4:
        ui_dialogue(
            "“很好。那个铁盒子会负责上吊你的命。”<br>"
            "“但现在，看着你手里那只耗子。那才是<b>主菜</b>。”<br>"
            "“你要面对的大家伙就要来了，靠那点口粮可不够。你需要<b>迸发</b>。”",
            speaker="老黑"
        )

        st.markdown("---")
        st.subheader("⚡ 战术口袋")
        ui_system_msg(
            "💡 **概念**: 战术口袋是你的 **主动技能槽**。你需要手动点击 [战术口袋] 才能生效。适合放置解毒、爆发输出或瞬间抬血的「功能性」食物。",
            "concept")

        c1, c2 = st.columns([1, 1])
        with c1:
            st.markdown("**任务目标：**")
            st.write("1. 消除 [中毒] 和 [石化]")
            st.write("2. 获得 [强壮] 甚至更多增益")
            st.write("3. 迸发 (短时间生效)")

            # 再次展示关键食材，帮助玩家决策
            st.caption("关键食材：")
            render_ingredient_card(get_rock_mouse())

        with c2:
            from ui.components.cooking import render_food_config

            # 教学中强制使用石化岩鼠
            target_ingredient = get_rock_mouse()
            
            k, c, tags, duration, logs = render_food_config(
                target_ingredient,
                key_prefix="intro_pocket",
                label="口袋配置"
            )

            if k and c:
                from ui.components.cooking import render_cooking_result
                render_cooking_result(target_ingredient, k, c, tags, duration, logs)

        # 智能判断逻辑
        has_poison = any(t.tag.name == "中毒" for t in tags)
        has_petrify = any(t.tag.name == "石化" for t in tags)
        is_burst = duration <= 5

        if not tags:
            ui_system_msg("❌ 锅里是空的！", "error")
        elif has_poison:
            ui_system_msg("❌ 还有毒性！高温爆炒可以解毒。", "error")
        elif has_petrify:
            ui_system_msg("❌ 还有石化外壳！需要细切处理。", "error")
        elif not is_burst:
            ui_system_msg("❌ 太慢了！我们需要迸发 (细切)。", "warning")
        else:
            # 成功
            ui_system_msg("✅ 完美！这是一份没有任何副作用的纯净能量餐！", "success")
            if st.button("🔥 完美！", type="primary", key="step4_btn"):
                ctx.go_next()

        if not (not has_poison and not has_petrify and is_burst):
            st.button("请根据左侧目标调整工艺...", disabled=True)

    # 5. 模拟实战
    elif step == 5:
        st.subheader("⚔️ 实战演练")
        ui_dialogue("“来了！那是只<b>【巨型相位蜘蛛】</b>！<br>别慌，你现在手里拿着那份<b>爆炒鼠肉</b>，按我说的做！”",
                    speaker="老黑")

        # 模拟战斗 UI
        st.markdown("---")
        c_status, c_action = st.columns([1, 1])

        with c_status:
            st.progress(0.1, "生命值: 10/100（濒死）")
            st.write("🔴 敌人 攻击...")

        with c_action:
            st.markdown("**你的回合**")
            if st.button("🥡 战术口袋（食用香辣鼠肉）", type="primary", key="tutorial_eat"):
                ctx.go_next()

            st.button("⏩ 空过一回合（等死）", disabled=True)

    # 6. 结算与进食
    elif step == 6:
        st.balloons()
        ui_system_msg("✅ 操作成功！", "success")
        st.markdown("""
        1.  **[细切]** 带来了瞬间爆发，而不是缓慢的回血。
        2.  **[爆炒]** 清除了 [石化] 和 [毒性]，将其转化为了纯粹的能量。
        """)
        st.progress(0.6, "生命值: 60/100（+50 恢复!）")

        ui_dialogue(
            "“干得漂亮！这股劲儿够你撑一会了。<br>记住这个感觉：<b>观察食材 -> 选择工艺 -> 决定是放饭盒还是口袋。</b>”",
            speaker="老黑")

        if st.button("明白了，进入实战", type="primary", key="step_finish"):
            ctx.finish()

    else:
        # 兜底
        ui_system_msg("教程流程已更新，正在重置进度...", "warning")
        ctx.reset()
