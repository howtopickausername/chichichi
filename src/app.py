import streamlit as st

from core.enums import GamePage
from core.mechanics import BattleState
from ui.components import hud
from ui.components.common import ui_system_msg, ui_scroll_hint
from ui.pages import intro, camp, battle, test_inventory  # 导入新页面
from ui.styles import load_global_styles

# 0. 基础配置
st.set_page_config(
    page_title="ChiChiChi Rebuild", 
    layout="wide",
    initial_sidebar_state="collapsed"  # Force sidebar to collapse by default
)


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

    if 'should_show_scroll_hint' not in st.session_state:
        st.session_state.should_show_scroll_hint = False


init_session()


# 3. 辅助函数
def switch_page(new_page: GamePage):
    st.session_state.page = new_page
    st.session_state.should_show_scroll_hint = True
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

    from core.flow import GameFlow
    if st.button("🔥 开火烧锅", type="primary"):
        GameFlow.start_new_game()


def render_intro():
    set_background("intro_bg")

    # 现在直接使用 GameFlow
    from core.flow import GameFlow
    intro.render_intro(on_finish_callback=GameFlow.finish_intro)


def render_camp():
    set_background("camp_main")
    # 绑定出发回调
    from core.flow import GameFlow
    st.session_state.switch_page_callback = GameFlow.camp_to_exploration
    camp.render_camp()


def render_plotly_hud_test():
    # 统一加入样式环境 (无背景图，但加载全局样式)
    set_background(None)

    with st.sidebar:
        if st.button("⬅️ Back"):
            switch_page(GamePage.START)
    st.title("📊 Plotly 实现HUD 实验性功能 (开发中)")
    hud.render()


def render_test_inventory():
    """渲染食材测试页面的统一包装器"""
    # 统一加入样式环境 (这里可以复用 camp_main 背景，或者留空)
    set_background("camp_main")  # 使用营地背景，更有沉浸感

    with st.sidebar:
        if st.button("⬅️ Back"):
            switch_page(GamePage.START)

    test_inventory.render_test_page()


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
            if st.button("📊 Plotly 测试"):
                switch_page(GamePage.PLOTLY_HUD_TEST)
            if st.button("🧪 Inventory 测试"):  # 新增按钮
                switch_page(GamePage.TEST_INVENTORY)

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
    elif st.session_state.page == GamePage.TEST_INVENTORY:  # 使用新的包装函数
        render_test_inventory()
    else:
        ui_system_msg(f"Unknown Page State: {st.session_state.page}", "error")
        if st.button("Reset System"):
            st.session_state.page = GamePage.START
            st.rerun()

    # 全局：切换页面后的滚动提示
    if st.session_state.get('should_show_scroll_hint', False):
        ui_scroll_hint()
        st.session_state.should_show_scroll_hint = False


if __name__ == "__main__":
    main()