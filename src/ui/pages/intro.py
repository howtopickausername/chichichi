import streamlit as st

from content.intro_scripts import script_intro_main


class StreamlitIntroContext:
    """Streamlit 环境下的 Intro 上下文"""
    def __init__(self, on_finish_callback):
        self._on_finish = on_finish_callback
        self._step = st.session_state.get('intro_step', 0)
        
    @property
    def step(self) -> int:
        return self._step
        
    def go_next(self):
        st.session_state.intro_step = self._step + 1
        # 触发底部的滚动提示
        st.session_state.should_show_scroll_hint = True
        st.rerun()
        
    def finish(self):
        self._on_finish()
        
    def reset(self):
        st.session_state.intro_step = 0
        st.rerun()

def render_intro(on_finish_callback):
    """
    渲染序章剧情
    :param on_finish_callback: 当序章结束时调用的回调函数 (通常是切换到战斗页)
    """
    
    # 状态初始化
    if 'intro_step' not in st.session_state:
        st.session_state.intro_step = 0

    # 实例化上下文并执行脚本
    ctx = StreamlitIntroContext(on_finish_callback)
    script_intro_main(ctx)