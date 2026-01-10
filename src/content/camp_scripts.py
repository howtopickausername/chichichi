from typing import Protocol

import streamlit as st

from ui.components.common import ui_narrative, ui_dialogue


class CampScriptContext(Protocol):
    """
    剧情脚本上下文接口。
    脚本编写者可以使用这些方法来控制流程，而无需直接操作 session_state。
    """
    @property
    def step(self) -> int:
        """当前的剧情步数"""
        ...

    def go_next(self):
        """进入下一步剧情"""
        ...
        
    def finish(self):
        """结束当前剧情事件"""
        ...

def script_first_arrival(ctx: CampScriptContext):
    st.header("🏕️ 抵达营地")
    
    step = ctx.step
    
    if step == 0:
        ui_narrative("你拖着疲惫的身体，终于在沼泽边缘找到了一处相对干燥的高地。")
        ui_narrative("老黑（那口锅）自觉地从背包里滚了出来，架在一堆枯木上。")
        
        ui_dialogue("“呼……这一路颠得我都快吐了。不过这地方不错，火生得很旺。”", speaker="老黑")
        
        # 脚本可以直接调用 st.button，但回调逻辑委托给 ctx
        if st.button("坐下休息"):
            ctx.go_next()
            
    elif step == 1:
        ui_dialogue(
            "“听着，接下来的路只会更难走。我们需要利用这里的安宁，把搜集到的食材通过<b>[烹饪]</b>变成力量。”<br>"
            "“打开你的背包，让我看看你都捡了什么垃圾。”",
            speaker="老黑"
        )
        
        if st.button("打开背包", type="primary"):
            ctx.finish()

# 剧情注册表
CAMP_SCRIPTS = {
    "first_arrival": script_first_arrival
}
