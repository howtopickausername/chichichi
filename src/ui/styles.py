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
            background-color: rgba(0, 0, 0, 0.6); /* 改为深色半透明背景，凸现白字 */
            border-radius: 0 4px 4px 0;
            line-height: 1.5; 
        }

        /* 物品框 (Item Box) */
        /* 改为深色半透明风格，提升质感 */
        .obtain-msg { 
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
        
        section[data-testid="stMain"] .obtain-green { 
            background-color: rgba(25, 135, 84, 0.35); /*稍微加深一点背景不透明度 */
            color: #75b798 !important; 
            border: 1px solid #198754; 
        }
        section[data-testid="stMain"] .obtain-blue { 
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

        /* === 6. 食材/物品卡片 (Inventory) === */
        
        .ing-card {
            background-color: rgba(30, 30, 35, 0.95); /* 更深的底色，面板感更强 */
            border: 1px solid rgba(255, 255, 255, 0.2);
            border-radius: 8px;
            padding: 16px;
            margin-bottom: 16px;
            box-shadow: 0 4px 10px rgba(0,0,0,0.3);
            /* 确保内部 HTML 不会被 markdown 样式干扰 */
            font-family: 'Source Sans Pro', sans-serif;
        }
        
        /* 头部样式调整 */
        .ing-header {
            display: flex;
            align-items: flex-start; /* 对齐顶部 */
            gap: 16px;
            margin-bottom: 12px;
            border-bottom: 1px solid rgba(255,255,255,0.15);
            padding-bottom: 12px;
        }
        
        .ing-emoji {
            font-size: 2.8rem;
            line-height: 1.1;
            background: rgba(255,255,255,0.05);
            padding: 8px;
            border-radius: 8px;
            border: 1px solid rgba(255,255,255,0.1);
        }
        
        .ing-name {
            font-size: 1.3rem;
            font-weight: 700;
            color: #ffffff !important;
            margin: 0 0 4px 0;
            line-height: 1.2;
        }
        
        .ing-desc {
            font-size: 0.95rem;
            color: #bbbbbb !important;
            line-height: 1.4;
            font-style: normal;
        }

        /* Tag 区域 */
        .tag-section {
            margin-top: 4px;
        }
        
        .tag-group-label {
            display: block;
            font-size: 0.75rem;
            color: #888;
            margin: 8px 0 4px 0;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        
        /* Tag 长条样式 (新设计) */
        .tag-row {
            display: flex;
            flex-direction: column; /* 垂直堆叠 */
            gap: 6px;
        }

        .game-tag-long {
            display: flex;
            align-items: center;
            padding: 6px 12px;
            border-radius: 6px;
            font-size: 0.9rem;
            border: 1px solid transparent;
            background-color: rgba(0,0,0,0.3);
            width: 100%; /* 占满宽度 */
        }
        
        /* Tag 图标和名字 */
        .tag-meta {
            font-weight: bold;
            display: flex;
            align-items: center;
            gap: 6px;
            margin-right: 12px;
            min-width: 80px; /* 对齐用 */
            color: #fff !important;
        }
        
        /* Tag 描述 */
        .tag-desc-text {
            color: #ddd !important;
            font-size: 0.9rem;
            flex: 1; /* 撑满剩余空间 */
        }

        /* 正面 Tag 变种 */
        .tag-pos {
            background-color: rgba(20, 40, 25, 0.4);
            border-color: rgba(40, 167, 69, 0.3);
        }
        .tag-pos .tag-meta { color: #75b798 !important; }
        
        /* 负面 Tag 变种 */
        .tag-neg {
            background-color: rgba(40, 20, 20, 0.4);
            border-color: rgba(220, 53, 69, 0.3);
        }
        .tag-neg .tag-meta { color: #f87171 !important; }
        
        /* === 隐性/未激活 Tag 变种 (新增) === */
        /* 让一切变灰，表示未生效 */
        .tag-hidden {
            background-color: rgba(255, 255, 255, 0.02); /* 极淡的背景 */
            border-color: rgba(255, 255, 255, 0.1);
            border-style: dashed; /* 虚线边框，增强“待激活”的心理暗示 */
        }
        
        /* 强制覆盖内部所有元素的颜色 */
        .tag-hidden .tag-meta { 
            color: #777777 !important; /* 图标和标题变深灰 */
        }
        
        .tag-hidden .tag-desc-text { 
            color: #666666 !important; /* 描述文字变更暗的灰 */
        }
        
        /* 强制覆盖数值染色 (把原本的红/绿也变灰) */
        .tag-hidden .val-pos, 
        .tag-hidden .val-neg { 
            color: #777777 !important; 
            font-weight: normal !important; /* 潜在属性不需要强调数值 */
        }
        
        /* 数值染色 (沿用) */
        .val-pos { color: #4ade80; font-weight: bold; }
        .val-neg { color: #f87171; font-weight: bold; }
        
        /* === 7. 战斗界面 (Battle UI) === */
        
        /* Sticky Header -> Fixed Header */
        /* 由于 Streamlit 的 DOM 结构限制，Sticky 往往因为父容器高度不够而失效。
           改为 Fixed 布局以保证始终吸顶。 */
        .battle-header-fixed {
            position: fixed;
            top: 3.5rem; /* 大致位于 Streamlit Toolbar 下方 */
            left: 0;
            right: 0;
            z-index: 1000;
            background: rgba(10, 10, 12, 0.95);
            backdrop-filter: blur(4px); /* 磨砂玻璃效果 */
            box-shadow: 0 4px 12px rgba(0,0,0,0.5);
            border-bottom: 1px solid #333;
            
            /* 内部布局 */
            display: flex;
            justify-content: center;
            padding: 0; /* Remove padding to fit rows perfectly */
        }
        
        .battle-header-inner {
             width: 100%;
             max-width: 1200px;
             /* flex column allows stacking rows */
             display: flex;
             flex-direction: column;
             margin: 0 auto;
        }

        .battle-row {
            height: 40px; /* Rigid constraint: 36-42px */
            display: flex;
            align-items: center;
            justify-content: space-between;
            padding: 0 16px;
            color: #fff;
            text-shadow: 1px 1px 2px #000;
            position: relative;
            overflow: hidden; /* Ensure background bar doesn't overflow */
        }

        .battle-row-boss {
            border-bottom: 1px solid rgba(0,0,0,0.3);
        }
        
        .row-left, .row-right {
            display: flex;
            align-items: center;
            gap: 10px;
            z-index: 2; /* Above background */
        }
        
        .row-center {
            position: absolute;
            left: 50%;
            top: 50%;
            transform: translate(-50%, -50%);
            white-space: nowrap;
            z-index: 2;
            font-size: 0.9rem;
            font-weight: bold;
            opacity: 0.9;
            text-shadow: 0 0 4px #000;
        }

        /* 占位符: 2 rows * 40px = 80px + margin? */
        .battle-header-spacer {
            height: 100px; /* Leave some breathing room */
            width: 100%;
            pointer-events: none;
        }
        
        /* Compact Pot Display */
        .pot-compact-container {
            display: flex;
            align-items: center;
            gap: 12px;
            overflow-x: auto;
            padding: 8px 0;
            scrollbar-width: thin;
        }
        
        .pot-item-compact {
            display: flex;
            flex-direction: column;
            align-items: center;
            background: rgba(0,0,0,0.5);
            border: 1px solid rgba(255,255,255,0.2);
            border-radius: 6px;
            padding: 4px 8px;
            min-width: 80px;
        }
        
        .pot-icon {
            font-size: 1.5rem;
        }
        
        .pot-text {
            font-size: 0.8rem;
            color: #ddd;
        }
    """

    # 合并 CSS
    full_css = f"<style>{bg_css}\n{base_css}\n{custom_components_css}</style>"

    st.markdown(full_css, unsafe_allow_html=True)