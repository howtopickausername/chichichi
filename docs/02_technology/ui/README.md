# UI 架构 (`src/ui`)

> **用户体验挑战**：“在即时世界中管理状态。”

此目录处理所有 **Streamlit** 交互和渲染。
**角色**：视图层 (MVC)。读取 `st.session_state`，调用 `core` 逻辑，更新 `st.session_state`。

---

## 1. 设计理念（“为什么”）

### 1.1 为什么选择 Streamlit？
我们选择 Streamlit 是因为它的 **生产力** 和 **数据可视化** 优势。
*   **优点**：编写 UI 就像编写脚本一样快 (`st.write`)。非常适合文本量大、规则经常变化的 Roguelike 机制。
*   **缺点**：每次点击都会重新运行*整个脚本*。这需要一个规范的状态管理架构。

### 1.2 “即时模式”模式
因为 Streamlit 在重新运行时会清除变量，所以 UI 必须是 **会话状态的纯粹反映**。
*   **无状态函数**：像 `render_hand()` 这样的渲染函数实际上应该是 `f(state) -> UI`。它不应持有内部变量。
*   **渲染循环**：`读取状态` -> `绘制 UI` -> `收集输入` -> `改变状态` -> `重新运行`。

---

## 2. 架构与模式（“如何做”）

### 2.1 页面模式 (`pages/`)
每个文件（例如 `battle.py`、`camp.py`）对应一个 `GamePage` 枚举状态。

### 2.2 组件 (`components/`)
可重用的 UI 块。

*   **HTML 清理 (`common.clean_html`)**: Streamlit 的 Markdown 解析器对多行字符串的缩进敏感（容易误判为代码块）。所有自定义 HTML 组件**必须**经过 `clean_html` 处理后再渲染，以保证在代码中可以保留清晰的缩进结构，同时输出压缩后的 HTML。
*   **卡片渲染管线 (`card_ui.py`)**: 
    *   **问题**: 我们有多种卡片类型 (`Ingredient`, `Tech`, `Action`)，它们的数据结构不同，但 UI 表现需要统一。
    *   **方案 (View Model)**: 引入 `CardView` 中间层。
        *   Pipeline: `Raw Data (Entity)` -> `Converter (_card_to_view)` -> `View Model (CardView)` -> `Renderer (HTML)`。
        *   这种分离确保了新的卡片类型只需适配 View Model 即可接入现有 UI，无需修改渲染核心代码。

### 2.3 HUD 与 视觉覆盖层 (`hud.py`)
为了在复杂的背景图上保证文字可读性，我们采用了 **"CSS Overlay"** 策略，而非 Plotly 图表。
*   **What**: 使用半透明的深色 HTML `div` 包裹关键数值（生命值、状态）。
*   **Why**: 原生 Streamlit 组件（如 `st.metric`）无法自定义背景色，容易融入背景。Plotly 虽然强大但加载慢且风格难以与 HTML 界面完全统一。

## 3. 样式 (`styles.py`)
集中式 CSS 注入。
*   在 `app.py` 启动时调用 `load_css()`。
*   使用标准的 Streamlit 类或注入的 HTML 类。

## 4. 状态安全
*   切勿在页面渲染函数内部初始化复杂状态（如 `BattleState`）。它必须在渲染之前存在（在 `app.py` 中初始化）。

## 5. 本地化与文本 (`Localization`)
*   **核心原则**: UI 仅负责展示。所有的界面文本常量（如 "HP", "Deck"）应从 `src/core/text_resource.py` 导入。
*   **好处**: 实现了 UI 代码与文案的解耦，方便统一修改术语或进行多语言扩展。