import streamlit as st

def ui_narrative(text: str):
    """渲染旁白/环境描述"""
    st.markdown(f"<div class='narrative'>{text}</div>", unsafe_allow_html=True)

def ui_speaker(name: str):
    """渲染说话人名字"""
    st.markdown(f"<div class='speaker'>{name}</div>", unsafe_allow_html=True)

def ui_dialogue(text: str, speaker: str = None):
    """
    渲染对话内容
    :param text: 对话内容
    :param speaker: (可选) 如果提供，会先渲染说话人名字
    """
    if speaker:
        ui_speaker(speaker)
    st.markdown(f"<div class='dialogue'>{text}</div>", unsafe_allow_html=True)

def ui_item_box(item_text: str, item_type: str = "green"):
    """
    渲染物品获得提示
    :param item_text: 显示文本 (如 "获得：【石化岩鼠】")
    :param item_type: 颜色类型 ("green" or "blue")
    """
    st.markdown(f"<div class='item-box item-{item_type}'>{item_text}</div>", unsafe_allow_html=True)

def ui_system_msg(text: str, msg_type: str = "info"):
    """
    渲染系统提示消息 (替代 st.info/st.warning 等)
    :param text: 消息内容
    :param msg_type: 类型 "info", "success", "warning", "error", "concept"
    """
    st.markdown(f"<div class='system-msg msg-{msg_type}'>{text}</div>", unsafe_allow_html=True)

def ui_scroll_hint():
    """
    渲染固定在底部的滚动提示 (3秒后自动淡出)
    """
    st.markdown("""
        <style>
            @keyframes fadeInOut {
                0% { opacity: 0; transform: translate(-50%, 20px); }
                10% { opacity: 1; transform: translate(-50%, 0); }
                80% { opacity: 1; transform: translate(-50%, 0); }
                100% { opacity: 0; transform: translate(-50%, -20px); }
            }
            .scroll-hint-bar {
                position: fixed;
                bottom: 30px;
                left: 50%;
                transform: translateX(-50%);
                background-color: rgba(255, 75, 75, 0.9);
                color: white;
                padding: 12px 24px;
                border-radius: 50px;
                box-shadow: 0 4px 15px rgba(0,0,0,0.2);
                z-index: 99999;
                font-weight: bold;
                font-size: 16px;
                pointer-events: none; /* 关键：允许鼠标点击穿透，不影响底部按钮 */
                animation: fadeInOut 4s ease-in-out forwards;
                display: flex;
                align-items: center;
                gap: 8px;
            }
        </style>
        <div class="scroll-hint-bar">
            <span>✨</span>
            <span>新剧情已更新，请向上滚动</span>
            <span>⬆️</span>
        </div>
    """, unsafe_allow_html=True)