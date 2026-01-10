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
                  2px 2px 4px rgba(0,0,0,0.8);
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
        .item-box { display: inline-block; padding: 4px 8px; margin-right: 8px; margin-bottom: 8px; border-radius: 4px; font-size: 0.9rem; }
        
        /* 针对不同稀有度/类型的颜色定义，并且要覆盖全局的白色文字强制规则 */
        section[data-testid="stMain"] .item-green { 
            background-color: #d1e7dd; 
            color: #0f5132 !important; 
            border: 1px solid #badbcc; 
            text-shadow: none !important;
        }
        section[data-testid="stMain"] .item-blue { 
            background-color: #cff4fc; 
            color: #055160 !important; 
            border: 1px solid #b6effb; 
            text-shadow: none !important;
        }
    """

    # 合并 CSS
    full_css = f"<style>{bg_css}\n{base_css}\n{custom_components_css}</style>"
    
    st.markdown(full_css, unsafe_allow_html=True)
