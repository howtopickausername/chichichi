import streamlit as st
import time
# 我们需要引用 gamedata 来获取食材信息，但尽量不引用 mechanics 避免复杂
import gamedata 

def render_intro(on_finish_callback):
    """
    渲染序章剧情
    :param on_finish_callback: 当序章结束时调用的回调函数 (通常是切换到战斗页)
    """
    
    # 状态初始化
    if 'intro_step' not in st.session_state:
        st.session_state.intro_step = 0

    step = st.session_state.intro_step
    
    # 辅助函数：下一步
    def go_next():
        st.session_state.intro_step += 1
        st.rerun()

    # --- 样式定义 ---
    st.markdown("""
        <style>
        .narrative { color: #aaaaaa; font-style: italic; margin-bottom: 10px; font-size: 0.95rem; line-height: 1.4; }
        .speaker { font-weight: bold; color: #ffbc42; margin-top: 8px; margin-bottom: 4px; font-size: 1rem; }
        .dialogue { font-size: 1.05rem; margin-bottom: 15px; padding: 8px 12px; border-left: 3px solid #ffbc42; background-color: rgba(255, 188, 66, 0.1); line-height: 1.5; }
        .action-btn { margin-top: 15px; }
        .item-box { display: inline-block; padding: 4px 8px; margin-right: 8px; margin-bottom: 8px; border-radius: 4px; font-size: 0.9rem; }
        .item-green { background-color: #d1e7dd; color: #0f5132; border: 1px solid #badbcc; }
        .item-blue { background-color: #cff4fc; color: #055160; border: 1px solid #b6effb; }
        
        /* 尝试压缩 Streamlit 原生组件间距 */
        div[data-testid="stVerticalBlock"] > div {
            margin-bottom: 0.5rem;
        }
        .stAlert { padding-top: 0.5rem !important; padding-bottom: 0.5rem !important; }
        </style>
    """, unsafe_allow_html=True)
    
    # --- 流程控制 ---

    # 0. 序幕
    if step == 0:
        st.title("序幕：大沉默之后")
        st.markdown("---")
        st.markdown("<div class='narrative'>“大沉默”降临后的第 1095 天。<br>还是只有我一个人。</div>", unsafe_allow_html=True)
        st.markdown("<div class='narrative'>（呼啸的干冷风声，偶尔夹杂着几声痛苦的咳嗽。）</div>", unsafe_allow_html=True)
        
        if st.button("...", key="step0_btn"):
            go_next()

    # 1. 唤醒
    elif step == 1:
        st.progress(0.1, "生命值: 濒死")
        st.markdown("<div class='narrative'>你趴在一片灰白色的废墟中，视野模糊。背后的背包传来金属碰撞的闷响。</div>", unsafe_allow_html=True)
        
        st.markdown("<div class='speaker'>老黑</div>", unsafe_allow_html=True)
        st.markdown("<div class='dialogue'>“喂。别睡。睡了就真凉了，我可不想被人当成遗物再挖出来一次。”</div>", unsafe_allow_html=True)
        
        if st.button("撑起身体", key="step1_btn"):
            go_next()

    elif step == 2:
        st.markdown("<div class='narrative'>你费力地撑起身体，一口<b>黑漆漆、满身伤痕的深底锅</b>从背包旁滑了出来。它的锅盖有点松，说话时正噼里啪啦地乱响。</div>", unsafe_allow_html=True)
        
        st.markdown("<div class='speaker'>老黑</div>", unsafe_allow_html=True)
        st.markdown("<div class='dialogue'>“抬头，看见前面那玩意儿了吗？对，那块‘石头’。<br>那是只耗子。虽然硬得能砸核桃，但相信我……<br><b>那是肉。</b>”</div>", unsafe_allow_html=True)
        
        st.info("👀 发现物品：【石化岩鼠】")
        
        if st.button("🖐️ 拾取 【石化岩鼠】", type="primary", key="step2_btn"):
            go_next()

    # 2. 第一次互动：入锅 -> 改为机制教学 Step 1 (饭盒)
    elif step == 3:
        # 使用自定义紧凑样式替代 st.success/st.info
        st.markdown("""
        <div class='item-box item-green'>获得：【石化岩鼠】</div>
        <div class='item-box item-blue'>获得：【发霉的干粮】</div>
        """, unsafe_allow_html=True)
        
        st.markdown("<div class='narrative'>那口黑锅猛地震了一下，锅盖‘匡当’作响，似乎对你的迟钝很不满。</div>", unsafe_allow_html=True)

        st.markdown("<div class='speaker'>老黑</div>", unsafe_allow_html=True)
        st.markdown("""
        <div class='dialogue'>
            “行了，别在那发呆。听好，在这个鬼地方活着只有两个规矩。”<br>
            “第一，<b>哪怕是垃圾，也别浪费。</b>”<br>
            “把你口袋里那块发霉的口粮拿出来。虽然它很难吃，但能让你多活几分钟。”
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        st.subheader("🎒 饭盒")
        st.caption("💡 **概念**: 饭盒里的食物会在 **每回合开始** 自动食用。适合放置增加防御、持续回血的「基底」食物。")
        
        col1, col2 = st.columns([1, 2])
        with col1:
            st.selectbox("饭盒食材", ["发霉的干粮"], disabled=True)
            st.warning("⚠️ 状态: [腐败]")
        with col2:
            st.markdown("👈 **老黑的建议**")
            st.write("“对于这种垃圾，用**粗切**把它撕碎，然后**慢炖**把烂肉煮化。”")
            
            # 锁定显示的工艺选项
            st.radio("刀工", ["粗切（持久）", "细切（爆发）"], index=0, disabled=True, horizontal=True, key="intro_s3_knife")
            st.radio("烹饪", ["爆炒（纯净）", "慢炖（潜力）"], index=0, disabled=True, horizontal=True, key="intro_s3_cook")
            
            st.write("“别搞什么花样，我们只需要它提供热量（生命值回复）。”")
        
        if st.button("🔽 将干粮塞入 [饭盒]", key="step3_btn"):
            go_next()

    # 3. 机制教学 Step 2 (口袋)
    elif step == 4:
        st.markdown("<div class='speaker'>老黑</div>", unsafe_allow_html=True)
        st.markdown("""
        <div class='dialogue'>
            “很好。那个铁盒子会负责吊着你的命。”<br>
            “但现在，看着你手里那只耗子。那才是<b>主菜</b>。”<br>
            “你要面对的大家伙就要来了，靠那点口粮可不够。你需要<b>爆发力</b>。”
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---")
        st.subheader("⚡ 战术口袋")
        st.info("💡 **概念**: 战术口袋是你的 **主动技能槽**。你需要手动点击 [战术口袋] 才能生效。适合放置解毒、爆发输出或瞬间抬血的「功能性」食物。")

        # 模拟配置区
        c1, c2 = st.columns(2)
        with c1:
             st.selectbox("口袋食材", ["石化岩鼠"], disabled=True)
             st.error("⚠️ 状态: [石化] [剧毒]")
        
        with c2:
             st.markdown("**请配置你的这一餐：**")
             
             # 交互式教学：只有选对了才能继续
             knife = st.radio("刀工", ["粗切（持久）", "细切（爆发）"], index=0, help="面对坚硬的石化外壳，细切能破坏其结构。")
             
             if knife == "细切（爆发）":
                 st.success("✅ 正确：细切可以粉碎石化外壳，并在短时间内释放所有能量。")
             else:
                 st.warning("❌ 思考：粗切保留了太多石头渣子，你需要短平快的爆发。")

             cook = st.radio("烹饪", ["爆炒（纯净）", "慢炖（潜力）", "凉拌（极致）"], index=1, help="高温可以去除毒性。")
             
             if cook == "爆炒（纯净）":
                 st.success("✅ 正确：高温爆炒能清除大部分负面特性 (如毒性)。")
             elif cook == "慢炖（潜力）":
                 st.warning("❌ 思考：火烧眉毛了！")
             else:
                 st.warning("❌ 思考：凉拌？你想被毒死吗？")

        if knife == "细切（爆发）" and cook == "爆炒（纯净）":
            if st.button("🔥 完美！", type="primary", key="step4_btn"):
                go_next()
        else:
            st.button("请选择正确的工艺...", disabled=True)

    # 4. 模拟实战 (原 step 5+6 合并)
    elif step == 5:
        st.subheader("⚔️ 实战演练")
        st.markdown("<div class='speaker'>老黑</div>", unsafe_allow_html=True)
        st.markdown("<div class='dialogue'>“来了！那是只<b>【巨型相位蜘蛛】</b>！<br>别慌，你现在手里拿着那份<b>爆炒鼠肉</b>，按我说的做！”</div>", unsafe_allow_html=True)
        
        # 模拟战斗 UI
        st.markdown("---")
        c_status, c_action = st.columns([1, 1])
        
        with c_status:
            st.progress(0.1, "生命值: 10/100（濒死）")
            st.write("🔴 敌人 攻击...")
        
        with c_action:
            st.markdown("**你的回合**")
            # 这里对应真实游戏中的 "战术口袋" 按钮
            if st.button("🥡 战术口袋（食用爆炒鼠肉）", type="primary", key="tutorial_eat"):
                go_next()
                
            st.button("⏩ 空过一回合（等死）", disabled=True)

    # 5. 结算与进食 (原 step 7)
    elif step == 6:
        st.balloons()
        st.success("✅ 操作成功！")
        st.markdown("""
        1.  **[细切]** 带来了瞬间爆发，而不是缓慢的回血。
        2.  **[爆炒]** 清除了 [石化] 和 [毒性]，将其转化为了纯粹的能量。
        """)
        st.progress(0.6, "生命值: 60/100（+50 恢复!）")
        
        st.markdown("<div class='speaker'>老黑</div>", unsafe_allow_html=True)
        st.markdown("<div class='dialogue'>“干得漂亮！这股劲儿够你撑一会了。<br>记住这个感觉：<b>观察食材 -> 选择工艺 -> 决定是放饭盒还是口袋。</b>”</div>", unsafe_allow_html=True)
        
        if st.button("明白了，进入实战", type="primary", key="step_finish"):
            on_finish_callback()

    # 其他旧代码的分支如果是 step 7,8,9 等，因为我们重构了流程，可以删除或保留作为 legacy
    # 为了防止 step 这里通过旧存档跳进来，加一个兜底
    else:
        # 重置逻辑
        st.warning("教程流程已更新，正在重置进度...")
        st.session_state.intro_step = 0
        st.rerun()

    # (原本的 step 0, 1, 2 保持不变，在上方代码块中保留)