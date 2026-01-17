import re

import streamlit as st
import streamlit.components.v1 as components


def clean_html(html: str) -> str:
    """
    清理多行字符串中的换行和多余空格，防止 Markdown 将其解析为代码块。
    """
    return re.sub(r'\s+', ' ', html).strip()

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

def ui_obtain_msg(text: str, msg_type: str = "green"):
    """
    渲染获得物品/奖励的通知
    :param text: 显示文本 (如 "获得：【石化岩鼠】")
    :param msg_type: 颜色类型 ("green" or "blue")
    """
    st.markdown(f"<div class='obtain-msg obtain-{msg_type}'>{text}</div>", unsafe_allow_html=True)

def ui_system_msg(text: str, msg_type: str = "info"):
    """
    渲染系统提示消息 (替代 st.info/st.warning 等)
    :param text: 消息内容
    :param msg_type: 类型 "info", "success", "warning", "error", "concept"
    """
    st.markdown(f"<div class='system-msg msg-{msg_type}'>{text}</div>", unsafe_allow_html=True)


def ui_scroll_hint():
    """
    渲染智能滚动提示 (全容器扫描版)。
    原理：遍历所有 div，寻找是否存在 scrollTop > 100 的滚动容器。
    如果没有任何容器发生滚动，则认为用户在顶部。
    """
    
    js_code = """
    <script>
    (function() {
        setTimeout(function() {
            try {
                var parentWin = window.parent;
                var doc = parentWin.document;
                
                // 1. 扫描所有可能滚动的元素
                // 我们寻找 scrollTop > 50 的元素
                var allDivs = doc.querySelectorAll('div, section, main');
                var isScrolled = false;
                
                for (var i = 0; i < allDivs.length; i++) {
                    var el = allDivs[i];
                    if (el.scrollTop > 50) {
                        console.log("Scroll Hint: Found scrolled container:", el, "scrollTop =", el.scrollTop);
                        isScrolled = true;
                        break; // 只要找到一个滚了的，就认为不在顶部
                    }
                }
                
                // 还要检查 window 自身
                if (!isScrolled && (parentWin.scrollY > 50 || doc.documentElement.scrollTop > 50 || doc.body.scrollTop > 50)) {
                    console.log("Scroll Hint: Window itself is scrolled.");
                    isScrolled = true;
                }

                if (!isScrolled) {
                     console.log("Scroll hint skipped: No scrolled container found (User is at top).");
                     return;
                }

                // 检查是否已经存在提示条
                if (doc.getElementById('js-scroll-hint-bar')) {
                    return;
                }
                
                // 创建提示条元素
                var hintDiv = doc.createElement('div');
                hintDiv.id = 'js-scroll-hint-bar';
                hintDiv.innerHTML = `
                    <span>✨</span>
                    <span>新剧情已更新，请向上滚动</span>
                    <span>⬆️</span>
                `;
                
                // 设置样式
                hintDiv.style.cssText = `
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
                    pointer-events: none;
                    display: flex;
                    align-items: center;
                    gap: 8px;
                    opacity: 0;
                    transition: opacity 0.5s, transform 0.5s;
                `;
                
                doc.body.appendChild(hintDiv);
                
                // 进场动画
                requestAnimationFrame(() => {
                    hintDiv.style.opacity = '1';
                    hintDiv.style.transform = 'translate(-50%, 0)';
                });
                
                // 自动消失 (4秒后)
                setTimeout(() => {
                    if (hintDiv) {
                        hintDiv.style.opacity = '0';
                        hintDiv.style.transform = 'translate(-50%, -20px)';
                        setTimeout(() => hintDiv.remove(), 500);
                    }
                }, 4000);
                
            } catch(e) {
                console.error("Failed to inject scroll hint:", e);
            }
        }, 500); 
    })();
    </script>
    """
    
    components.html(js_code, height=0)