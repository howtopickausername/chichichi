import streamlit as st

from core.enums import CampState
from ui.components.common import ui_narrative, ui_dialogue, ui_system_msg
from content.camp_scripts import CAMP_SCRIPTS


# --- Script/Dialogue Utils ---

class StreamlitCampContext:
    """Streamlit 环境下的剧情上下文实现"""
    def __init__(self):
        self._step = st.session_state.get('camp_script_step', 0)
        
    @property
    def step(self) -> int:
        return self._step
        
    def go_next(self):
        st.session_state.camp_script_step = self._step + 1
        st.rerun()
        
    def finish(self):
        st.session_state.camp_event_id = None
        st.session_state.camp_script_step = 0
        st.rerun()

def render_camp_script():
    """
    渲染营地剧情。
    根据 st.session_state.camp_event_id 去 content.camp_scripts 查找对应的脚本函数。
    """
    event_id = st.session_state.get('camp_event_id')
    if not event_id:
        return

    # 初始化 (保持防御性，避免 step 丢失)
    if 'camp_script_step' not in st.session_state:
        st.session_state.camp_script_step = 0
        
    script_func = CAMP_SCRIPTS.get(event_id)
    
    if script_func:
        # 实例化上下文并执行脚本
        ctx = StreamlitCampContext()
        script_func(ctx)
    else:
        # 未知剧情，重置并跳过
        st.warning(f"Unknown camp event: {event_id}")
        st.session_state.camp_event_id = None
        st.rerun()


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
    ui_system_msg("这里存放着你在旅途中收集的食材。", "concept")
    
    # Placeholder for Backpack UI
    ui_system_msg("TODO: 展示食材列表", "warning")
    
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
    # 引用 gamedata (目前 camp 逻辑简单，暂不使用对象，只使用 format_func 展示)
    # 实际上由于 mechanics 逻辑还未接入 camp, 这里只是做UI展示
    
    from core import gamedata
    
    with col1:
        st.markdown("#### 1. 选择处理 (刀工)")
        st.selectbox(
            "选择刀工", 
            gamedata.CAMP_KNIFE_TECHS_LIST, 
            key="cooking_cut",
            format_func=lambda t: t.name
        )
        
    with col2:
        st.markdown("#### 2. 选择烹饪方式")
        st.selectbox(
            "选择火候", 
            gamedata.CAMP_COOK_TECHS_LIST, 
            key="cooking_method",
            format_func=lambda t: t.name
        )
        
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
    ui_system_msg("获得料理：(TODO: 料理名称)", "success")
    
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
        ui_system_msg(f"Unknown Camp State: {state}", "error")
