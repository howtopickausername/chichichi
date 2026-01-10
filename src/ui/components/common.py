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