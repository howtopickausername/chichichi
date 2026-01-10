import streamlit as st
import time
from enums import GamePage
import intro_scene
import battle_page
# --- IMPORT GAME MODULES ---
import mechanics
import gamedata
from mechanics import BattleState
import hud_plotly

# 0. 基础配置
st.set_page_config(page_title="ChiChiChi Rebuild", layout="wide")

# 1. 安全初始化
def init_session():
    if 'page' not in st.session_state:
        st.session_state.page = GamePage.START
    
    # 纠正旧状态
    if not isinstance(st.session_state.page, GamePage):
        try:
             name = st.session_state.page.name if hasattr(st.session_state.page, 'name') else str(st.session_state.page)
             st.session_state.page = GamePage[name]
        except:
             st.session_state.page = GamePage.START

    # 战斗相关状态
    if 'battle_state' not in st.session_state:
        st.session_state.battle_state = BattleState()
        
    if 'history' not in st.session_state:
        st.session_state.history = []

init_session()

# 3. 辅助函数
def switch_page(new_page: GamePage):
    st.session_state.page = new_page
    st.rerun()

# 4. 渲染函数
def render_start():
    st.title("🍲 锅不能停：灰烬食典")
    st.caption("在万物静止的灰烬中，重燃生命的灶火。")
    st.markdown("---")
    if st.button("🔥 开火烧锅", type="primary"):
        st.session_state.battle_state = BattleState() # 重置战斗数据
        st.session_state.history = []
        st.session_state.intro_step = 0
        switch_page(GamePage.INTRO)

def render_intro():
    intro_scene.render_intro(on_finish_callback=lambda: switch_page(GamePage.BATTLE))

def render_plotly_hud_test():
    with st.sidebar:
        if st.button("⬅️ Back"):
            switch_page(GamePage.START)
    st.title("📊 Plotly 实现HUD 实验性功能 (开发中)")
    hud_plotly.render()

# 5. 主分发器
def main():
    # --- DevTools ---
    with st.sidebar:
        if st.checkbox("DevMode", value=True):
            st.warning("开发者菜单")
            if st.button("🚀 Jump to Battle"):
                st.session_state.intro_step = 0 # reset intro
                st.session_state.battle_state = BattleState()
                switch_page(GamePage.BATTLE)
            if st.button("Plotly 测试"):
                switch_page(GamePage.PLOTLY_HUD_TEST)

    # Router
    if st.session_state.page == GamePage.START:
        render_start()
    elif st.session_state.page == GamePage.INTRO:
        render_intro()
    elif st.session_state.page == GamePage.BATTLE:
        battle_page.render_battle()
    elif st.session_state.page == GamePage.PLOTLY_HUD_TEST:
        render_plotly_hud_test()
    else:
        st.error(f"Unknown Page State: {st.session_state.page}")
        if st.button("Reset System"):
            st.session_state.page = GamePage.START
            st.rerun()

if __name__ == "__main__":
    main()