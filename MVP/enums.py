from enum import Enum

class GamePage(Enum):
    START = "START"
    INTRO = "INTRO"
    CAMP = "CAMP"
    BATTLE = "BATTLE"
    PLOTLY_HUD_TEST = "PLOTLY_TEST"

class CampState(Enum):
    ENTER = "ENTER"          # 进入营地，展示背景和提示
    BACKPACK = "BACKPACK"    # 背包界面，查看食材
    COOKING = "COOKING"      # 烹饪界面，选择食材和方式
    COOKING_RESULT = "RESULT" # 烹饪结算，展示结果
    DINING = "DINING"        # 进食与整备，查看属性，准备出发