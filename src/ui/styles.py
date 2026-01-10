import streamlit as st

from ui.config import UI_ASSETS


def load_global_styles(bg_key: str = None):
    """
    加载全局 CSS 样式
    :param bg_key: 背景图片 Key (对应 ui.config.UI_ASSETS["backgrounds"])
    """
    
    # 获取背景图 URL
    bg_url = ""
    if bg_key:
        bg_url = UI_ASSETS["backgrounds"].get(bg_key, "")

    bg_css = ""
    if bg_url:
        bg_css = f"""
        .stApp {{
            background-image: url("{bg_url}");
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
        }}
        """

    base_css = """
        /* === 锅不能停 UI 设计约定：白色系文本 + 黑色描边 === */
        /* 为了不影响侧边栏 (Sidebar)，我们限定 scope 为 section[data-testid="stMain"] */

        /* 1. 强制主窗口文本为白色 */
        section[data-testid="stMain"] p, 
        section[data-testid="stMain"] label, 
        section[data-testid="stMain"] div[data-testid="stMarkdownContainer"] p, 
        section[data-testid="stMain"] .stMarkdown {
            color: #F0F0F0 !important; /* 标准白：正文 */
        }
        
        section[data-testid="stMain"] h1, 
        section[data-testid="stMain"] h2, 
        section[data-testid="stMain"] h3, 
        section[data-testid="stMain"] h4, 
        section[data-testid="stMain"] h5, 
        section[data-testid="stMain"] h6 {
            color: #FFFFFF !important; /* 高亮白：标题 */
        }
        
        section[data-testid="stMain"] .stCaption, 
        section[data-testid="stMain"] .stCaption p {
            color: #E0E0E0 !important; /* 次要白：说明文字 */
        }

        /* 2. 统一黑色描边 (只针对主窗口) */
        section[data-testid="stMain"] h1, 
        section[data-testid="stMain"] h2, 
        section[data-testid="stMain"] h3, 
        section[data-testid="stMain"] h4, 
        section[data-testid="stMain"] h5, 
        section[data-testid="stMain"] h6, 
        section[data-testid="stMain"] p, 
        section[data-testid="stMain"] label, 
        section[data-testid="stMain"] div[data-testid="stMarkdownContainer"] {
             text-shadow: 
                 -1px -1px 0 #000,  
                  1px -1px 0 #000,
                 -1px  1px 0 #000,
                  1px  1px 0 #000,
                  1px 1px 2px rgba(0,0,0,0.8);
        }

        /* 3. 特殊组件豁免 (恢复深色文字 + 去除描边) */
        
        /* A. Streamlit 原生 Alert (.stAlert, 包括 st.success, st.info 等) */
        section[data-testid="stMain"] .stAlert p, 
        section[data-testid="stMain"] .stAlert div[data-testid="stMarkdownContainer"] p,
        section[data-testid="stMain"] .stAlert div[data-testid="stMarkdownContainer"] {
            color: #31333F !important; /* 恢复为深灰 */
            text-shadow: none !important;
        }

        /* 尝试压缩 Streamlit 原生组件间距 */
        div[data-testid="stVerticalBlock"] > div {
            margin-bottom: 0.5rem;
        }
        .stAlert { padding-top: 0.5rem !important; padding-bottom: 0.5rem !important; }
    """

    custom_components_css = """
        /* === 自定义组件样式 === */
        
        /* 旁白 (Narrative) */
        .narrative { 
            color: #aaaaaa !important; /* 覆盖全局白 */
            font-style: italic; 
            margin-bottom: 10px; 
            font-size: 0.95rem; 
            line-height: 1.4; 
            text-shadow: 1px 1px 2px #000 !important; /* 旁白描边轻一点 */
        }
        
        /* 说话人 (Speaker) */
        .speaker { 
            font-weight: bold; 
            color: #ffbc42 !important; 
            margin-top: 8px; 
            margin-bottom: 4px; 
            font-size: 1rem; 
            text-shadow: 2px 2px 0 #000 !important;
        }
        
        /* 对话框 (Dialogue) */
        .dialogue { 
            font-size: 1.05rem; 
            margin-bottom: 15px; 
            padding: 8px 12px; 
            border-left: 3px solid #ffbc42; 
            background-color: rgba(0, 0, 0, 0.6); /* 改为深色半透明背景，衬托白字 */
            border-radius: 0 4px 4px 0;
            line-height: 1.5; 
        }

        /* 物品框 (Item Box) */
        /* 改为深色半透明风格，提升质感 */
        .item-box { 
            display: inline-block; 
            padding: 6px 12px; 
            margin-right: 10px; 
            margin-bottom: 10px; 
            border-radius: 4px; 
            font-size: 0.95rem; 
            font-weight: 500;
            /* 统一添加黑色描边，确保在复杂背景下清晰可见 */
            text-shadow: 
                -1px -1px 0 #000,  
                 1px -1px 0 #000,
                -1px  1px 0 #000,
                 1px  1px 0 #000 !important;
        }
        
        section[data-testid="stMain"] .item-green { 
            background-color: rgba(25, 135, 84, 0.35); /*稍微加深一点背景不透明度 */
            color: #75b798 !important; 
            border: 1px solid #198754; 
        }
        section[data-testid="stMain"] .item-blue { 
            background-color: rgba(13, 202, 240, 0.35); 
            color: #6edff6 !important; 
            border: 1px solid #0dcaf0; 
        }

        /* === 新增：系统提示消息 (替代 st.info/st.success 等) === */
        /* 采用与 dialogue 类似的半透明黑底风格，但左边框颜色区分 */
        .system-msg {
            margin-bottom: 15px;
            padding: 10px 12px;
            border-radius: 0 4px 4px 0;
            border-left: 4px solid; 
            font-size: 1rem;
            line-height: 1.5;
            /* 统一添加黑色描边，确保在复杂背景下清晰可见 */
            text-shadow: 
                -1px -1px 0 #000,  
                 1px -1px 0 #000,
                -1px  1px 0 #000,
                 1px  1px 0 #000 !important;
        }
        
        /* 稍微加深所有背景的不透明度 0.x -> +0.1，配合描边效果更好 */
        
        /* 1. 信息/发现 (Info) - 青色系 */
        .msg-info { 
            background-color: rgba(0, 0, 0, 0.7); 
            border-left-color: #17a2b8;
            color: #e0f7fa !important;
        } 
        
        /* 2. 成功 (Success) - 绿色系 */
        .msg-success { 
            background-color: rgba(25, 135, 84, 0.4); 
            border-left-color: #28a745; 
            color: #d1e7dd !important; 
        } 

        /* 3. 警告/状态 (Warning) - 黄色系 */
        .msg-warning { 
            background-color: rgba(255, 193, 7, 0.3); 
            border-left-color: #ffc107; 
            color: #fff3cd !important; 
        } 

        /* 4. 错误/危险 (Error) - 红色系 */
        .msg-error { 
            background-color: rgba(220, 53, 69, 0.4); 
            border-left-color: #dc3545; 
            color: #f8d7da !important; 
        }

        /* 5. 概念/说明 (Concept) - 灰色/紫色系 */
        .msg-concept { 
            background-color: rgba(108, 117, 125, 0.4); 
            border-left-color: #a0a0a0; 
            color: #e2e3e5 !important;
            font-size: 0.9rem; /* 概念说明字体稍小 */
            font-style: italic;
        }
    """

    # 合并 CSS
    full_css = f"<style>{bg_css}\n{base_css}\n{custom_components_css}</style>"
    
    st.markdown(full_css, unsafe_allow_html=True)