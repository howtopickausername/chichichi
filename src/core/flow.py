import streamlit as st

from core.enums import GamePage
from core.mechanics import BattleState


# 模拟引用，避免循环依赖，实际运行时这些模块应该存在
# 如果未来逻辑复杂，可以考虑放在独立的服务层，但目前静态方法足够简单

class GameFlow:
    """
    全局游戏流程控制器 (Game Director)。
    定义了游戏从一个阶段跳转到另一个阶段的所有逻辑。
    "代码即剧本" - 阅读此类即可理解宏观流程。
    """

    @staticmethod
    def _switch_page(page: GamePage):
        """内部工具：执行页面跳转"""
        st.session_state.page = page
        st.rerun()

    # --- 阶段跳转 (Transitions) ---

    @staticmethod
    def start_new_game():
        """
        [Start] -> [Intro]
        逻辑: 玩家点击开始游戏，重置所有状态，进入序章。
        """
        # 1. 这里可以放置全局重置逻辑 (清空背包、重置属性等)
        if 'intro_step' in st.session_state:
            del st.session_state.intro_step
            
        # 2. 跳转
        GameFlow._switch_page(GamePage.INTRO)

    @staticmethod
    def finish_intro():
        """
        [Intro] -> [Battle]
        逻辑: 序章结束，直接遭遇第一场 Boss 战 (沼泽)。
        """
        # 1. 初始化战斗状态
        # 未来这里可以从 gamedata 读取特定的敌人配置
        st.session_state.battle_state = BattleState()
        
        # 2. 设置背景 (TODO)
        # st.session_state.bg = "swamp"
        
        # 3. 跳转
        GameFlow._switch_page(GamePage.BATTLE)

    @staticmethod
    def battle_victory_to_camp():
        """
        [Battle Victory] -> [Camp]
        逻辑: 战斗胜利，首次或常规返回营地。
        """
        # 暂时只处理教程战后的情况，未来可以加参数判断是哪场战斗
        
        # 触发"初次抵达"剧情
        st.session_state.camp_event_id = "first_arrival"
        
        # 也可以在这里结算掉落 (Loot)
        
        GameFlow._switch_page(GamePage.CAMP)

    @staticmethod
    def camp_to_exploration():
        """
        [Camp] -> [Battle/Exploration]
        逻辑: 玩家在营地整备完毕，出发去下一个区域。
        """
        # 暂时默认去沼泽战斗，未来这里应该是 MapSystem
        st.session_state.battle_state = BattleState()
        GameFlow._switch_page(GamePage.BATTLE)
