import streamlit as st

from core.enums import GamePage
from core.mechanics import BattleState
from ui.components import hud
from ui.config import UI_ASSETS
from ui.pages import intro, camp, battle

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
    url = UI_ASSETS["backgrounds"].get(asset_key)
    if not url:
        return

    st.markdown(
        f"""
        <style>
        .stApp {{
            background-image: url("{url}");
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
        }}

        /* === 锅不能停 UI 设计约定：白色系文本 + 黑色描边 === */
        /* 为了不影响侧边栏 (Sidebar)，我们限定 scope 为 section[data-testid="stMain"] */

        /* 1. 强制主窗口文本为白色 */
        section[data-testid="stMain"] p, 
        section[data-testid="stMain"] label, 
        section[data-testid="stMain"] div[data-testid="stMarkdownContainer"] p, 
        section[data-testid="stMain"] .stMarkdown {{
            color: #F0F0F0 !important; /* 标准白：正文 */
        }}
        
        section[data-testid="stMain"] h1, 
        section[data-testid="stMain"] h2, 
        section[data-testid="stMain"] h3, 
        section[data-testid="stMain"] h4, 
        section[data-testid="stMain"] h5, 
        section[data-testid="stMain"] h6 {{
            color: #FFFFFF !important; /* 高亮白：标题 */
        }}
        
        section[data-testid="stMain"] .stCaption, 
        section[data-testid="stMain"] .stCaption p {{
            color: #E0E0E0 !important; /* 次要白：说明文字 */
        }}

        /* 2. 统一黑色描边 (只针对主窗口) */
        section[data-testid="stMain"] h1, 
        section[data-testid="stMain"] h2, 
        section[data-testid="stMain"] h3, 
        section[data-testid="stMain"] h4, 
        section[data-testid="stMain"] h5, 
        section[data-testid="stMain"] h6, 
        section[data-testid="stMain"] p, 
        section[data-testid="stMain"] label, 
        section[data-testid="stMain"] div[data-testid="stMarkdownContainer"] {{
             text-shadow: 
                 -1px -1px 0 #000,  
                  1px -1px 0 #000,
                 -1px  1px 0 #000,
                  1px  1px 0 #000,
                  2px 2px 4px rgba(0,0,0,0.8);
        }}

        /* 3. 特殊组件豁免 (恢复深色文字 + 去除描边) */
        
        /* A. Streamlit 原生 Alert (.stAlert, 包括 st.success, st.info 等) */
        section[data-testid="stMain"] .stAlert p, 
        section[data-testid="stMain"] .stAlert div[data-testid="stMarkdownContainer"] p,
        section[data-testid="stMain"] .stAlert div[data-testid="stMarkdownContainer"] {{
            color: #31333F !important; /* 恢复为深灰 */
            text-shadow: none !important;
        }}

        /* B. 自定义 Item Box (intro.py 中的获得物品提示) */
        /* 分别针对 item-green 和 item-blue 恢复原本设计的深色 */
        section[data-testid="stMain"] .item-green {{
            color: #0f5132 !important; /* 深绿 */
            text-shadow: none !important;
        }}
        section[data-testid="stMain"] .item-blue {{
            color: #055160 !important; /* 深蓝 */
            text-shadow: none !important;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )


# 4. 渲染函数
def render_start():
    set_background("start_screen")
    st.title("🍲 锅不能停：灰烬食典")
    st.caption("在万物静止的灰烬中，重燃生命的灶火。")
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
            st.warning("开发者菜单")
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
        st.error(f"Unknown Page State: {st.session_state.page}")
        if st.button("Reset System"):
            st.session_state.page = GamePage.START
            st.rerun()


if __name__ == "__main__":
    main()