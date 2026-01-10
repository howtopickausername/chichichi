import streamlit as st
from enums import CampState

def init_camp_state():
    if 'camp_state' not in st.session_state:
        st.session_state.camp_state = CampState.ENTER

def switch_camp_state(new_state: CampState):
    st.session_state.camp_state = new_state
    st.rerun()

# --- Sub-Page Renderers ---

def render_enter_camp():
    st.header("🏕️ 灰烬营地")
    st.info("炉火还在燃烧，在这里稍微休息一下吧。")
    # 背景可以在 app.py 中统一设置，这里只负责内容
    
    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button("🎒 查看背包 / 准备烹饪", use_container_width=True):
             switch_camp_state(CampState.BACKPACK)
    with col2:
         if st.button("💤 小憩 (直接去整备)", use_container_width=True):
             switch_camp_state(CampState.DINING)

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
        if st.button("⬅️ 再坐会儿"):
            switch_camp_state(CampState.ENTER)
            
    with col_go:
        if st.button("⚔️ 出发战斗", type="primary", use_container_width=True):
             if 'switch_page_callback' in st.session_state:
                 st.session_state.switch_page_callback()

# --- Main Camp Renderer ---

def render_camp():
    init_camp_state()
    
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