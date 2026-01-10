import streamlit as st

from core.enums import GamePage
from core.mechanics import BattleState
from ui.components import hud
from ui.config import UI_ASSETS
from ui.styles import load_global_styles
from ui.pages import intro, camp, battle
from ui.components.common import ui_system_msg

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


def set_background(asset_key: str):
    """设置全屏背景图"""
    load_global_styles(asset_key)


# 4. 渲染函数
def render_start():
    set_background("start_screen")
    st.title("🍲 锅不能停：灰烬食典")
    ui_system_msg("在万物静止的灰烬中，重燃生命的灶火。", "concept")
    st.markdown("---")
    if st.button("🔥 开火烧锅", type="primary"):
        st.session_state.battle_state = BattleState()  # 重置战斗数据
        st.session_state.history = []
        st.session_state.intro_step = 0
        switch_page(GamePage.INTRO)


def render_intro():
    set_background("intro_bg")

    # Intro 结束后前往 CAMP
    def on_intro_finish():
        st.session_state.camp_event_id = "first_arrival"  # 设置初始营地剧情
        switch_page(GamePage.CAMP)

    intro.render_intro(on_finish_callback=on_intro_finish)


def render_camp():
    set_background("camp_main")
    # 定义回调：从营地出发去战斗
    st.session_state.switch_page_callback = lambda: switch_page(GamePage.BATTLE)
    camp.render_camp()


def render_plotly_hud_test():
    with st.sidebar:
        if st.button("⬅️ Back"):
            switch_page(GamePage.START)
    st.title("📊 Plotly 实现HUD 实验性功能 (开发中)")
    hud.render()


# 5. 主分发器
def main():
    # --- DevTools ---
    with st.sidebar:
        if st.checkbox("DevMode", value=True):
            ui_system_msg("开发者菜单", "warning")
            if st.button("🚀 Jump to Battle"):
                st.session_state.intro_step = 0  # reset intro
                st.session_state.battle_state = BattleState()
                switch_page(GamePage.BATTLE)
            if st.button("🏕️ Jump to Camp"):
                st.session_state.camp_event_id = "first_arrival"  # 开启剧情
                switch_page(GamePage.CAMP)
            if st.button("Plotly 测试"):
                switch_page(GamePage.PLOTLY_HUD_TEST)

    # Router
    if st.session_state.page == GamePage.START:
        render_start()
    elif st.session_state.page == GamePage.INTRO:
        render_intro()
    elif st.session_state.page == GamePage.CAMP:
        render_camp()
    elif st.session_state.page == GamePage.BATTLE:
        set_background("battle_swamp")
        battle.render_battle()
    elif st.session_state.page == GamePage.PLOTLY_HUD_TEST:
        render_plotly_hud_test()
    else:
        ui_system_msg(f"Unknown Page State: {st.session_state.page}", "error")
        if st.button("Reset System"):
            st.session_state.page = GamePage.START
            st.rerun()


if __name__ == "__main__":
    main()