import streamlit as st

from core.enums import CampState


# --- Script/Dialogue Utils ---

def render_camp_script():
    """
    渲染营地剧情。
    根据 st.session_state.camp_event_id 决定播放哪段剧情。
    """
    event_id = st.session_state.get('camp_event_id')
    if not event_id:
        return

    # 初始化剧情步数
    if 'camp_script_step' not in st.session_state:
        st.session_state.camp_script_step = 0
        
    step = st.session_state.camp_script_step
    
    # 复用 Intro 的样式
    st.markdown("""
        <style>
        .narrative { color: #aaaaaa; font-style: italic; margin-bottom: 10px; font-size: 0.95rem; line-height: 1.4; }
        .speaker { font-weight: bold; color: #ffbc42; margin-top: 8px; margin-bottom: 4px; font-size: 1rem; }
        .dialogue { font-size: 1.05rem; margin-bottom: 15px; padding: 8px 12px; border-left: 3px solid #ffbc42; background-color: rgba(255, 188, 66, 0.1); line-height: 1.5; }
        </style>
    """, unsafe_allow_html=True)

    def finish_script():
        st.session_state.camp_event_id = None
        st.session_state.camp_script_step = 0
        st.rerun()

    def go_next():
        st.session_state.camp_script_step += 1
        st.rerun()

    # --- 剧情内容定义 ---
    
    if event_id == "first_arrival":
        st.header("🏕️ 抵达营地")
        
        if step == 0:
            st.markdown("<div class='narrative'>你拖着疲惫的身体，终于在沼泽边缘找到了一处相对干燥的高地。</div>", unsafe_allow_html=True)
            st.markdown("<div class='narrative'>老黑（那口锅）自觉地从背包里滚了出来，架在一堆枯木上。</div>", unsafe_allow_html=True)
            
            st.markdown("<div class='speaker'>老黑</div>", unsafe_allow_html=True)
            st.markdown("<div class='dialogue'>“呼……这一路颠得我都快吐了。不过这地方不错，火生得很旺。”</div>", unsafe_allow_html=True)
            
            if st.button("坐下休息"):
                go_next()
                
        elif step == 1:
            st.markdown("<div class='speaker'>老黑</div>", unsafe_allow_html=True)
            st.markdown("<div class='dialogue'>“听着，接下来的路只会更难走。我们需要利用这里的安宁，把搜集到的食材通过<b>[烹饪]</b>变成力量。”<br>“打开你的背包，让我看看你都捡了什么垃圾。”</div>", unsafe_allow_html=True)
            
            if st.button("打开背包", type="primary"):
                finish_script() # 剧情结束，进入正常营地界面
                
    else:
        # 未知剧情，直接跳过
        finish_script()


def init_camp_state():
    if 'camp_state' not in st.session_state:
        st.session_state.camp_state = CampState.ENTER

def switch_camp_state(new_state: CampState):
    st.session_state.camp_state = new_state
    st.rerun()

# --- Sub-Page Renderers ---

def render_enter_camp():
    st.header("🏕️ 灰烬营地")
    
    # 模拟剧情对话区域
    with st.chat_message("narrator", avatar="🔥"):
        st.write("炉火还在燃烧，在这里稍微休息一下吧。")
    
    # 这里可以扩展更多随机对话或剧情判断
    
    st.divider()

    if st.button("🎒 查看背包 / 准备烹饪", use_container_width=True, type="primary"):
         switch_camp_state(CampState.BACKPACK)

def render_backpack():
    st.subheader("🎒 背包")
    st.caption("这里存放着你在旅途中收集的食材。")
    
    # Placeholder for Backpack UI
    st.warning("TODO: 展示食材列表")
    
    col1, col2 = st.columns([1, 4])
    with col1:
        if st.button("⬅️ 返回", key="backpack_back"):
            switch_camp_state(CampState.ENTER)
    with col2:
        if st.button("🍳 去烹饪 ->", key="to_cooking", type="primary"):
            switch_camp_state(CampState.COOKING)

def render_cooking():
    st.subheader("🍳 烹饪")
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### 1. 选择处理 (刀工)")
        st.selectbox("选择刀工", ["切片", "剁碎", "去骨"], key="cooking_cut")
        
    with col2:
        st.markdown("#### 2. 选择烹饪方式")
        st.selectbox("选择火候", ["烤", "煮", "炸"], key="cooking_method")
        
    st.divider()
    
    col_back, col_cook = st.columns([1, 4])
    with col_back:
        if st.button("⬅️ 返回背包", key="cooking_back"):
            switch_camp_state(CampState.BACKPACK)
    with col_cook:
        if st.button("🔥 开始烹饪!", key="start_cooking", type="primary", use_container_width=True):
            switch_camp_state(CampState.COOKING_RESULT)

def render_cooking_result():
    st.subheader("✨ 烹饪完成!")
    st.success("获得料理：(TODO: 料理名称)")
    
    # 动画占位
    st.balloons()
    
    if st.button("🍽️ 享用并整备"):
        switch_camp_state(CampState.DINING)

def render_dining():
    st.subheader("🛡️ 整备与进食")
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### 状态确认")
        st.write("HP: 100/100")
        st.write("饱食度: 80/100")
        
    with col2:
        st.markdown("#### 如果你准备好了...")
        st.write("下一场战斗：沼泽地")
    
    st.divider()
    
    # 允许回退到初始状态再次烹饪? 或者只能出发? 
    # 设计文档没细说，暂时给个返回按钮
    col_back, col_go = st.columns([1, 3])
    
    with col_back:
        if st.button("⬅️ 再坐一会儿"):
            switch_camp_state(CampState.ENTER)
            
    with col_go:
        if st.button("⚔️ 出发战斗", type="primary", use_container_width=True):
             if 'switch_page_callback' in st.session_state:
                 st.session_state.switch_page_callback()

# --- Main Camp Renderer ---

def render_camp():
    init_camp_state()
    
    # 1. 优先检查是否有剧情事件
    if st.session_state.get('camp_event_id'):
        render_camp_script()
        return

    # 2. 正常营地逻辑
    state = st.session_state.camp_state
    
    if state == CampState.ENTER:
        render_enter_camp()
    elif state == CampState.BACKPACK:
        render_backpack()
    elif state == CampState.COOKING:
        render_cooking()
    elif state == CampState.COOKING_RESULT:
        render_cooking_result()
    elif state == CampState.DINING:
        render_dining()
    else:
        st.error(f"Unknown Camp State: {state}")