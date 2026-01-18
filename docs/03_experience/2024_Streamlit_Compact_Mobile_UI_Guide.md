# Streamlit 紧凑型移动端 UI 与动态 CSS 实践指南

- **日期**: 2024-05-20
- **领域**: UI/UX, Streamlit, CSS, Mobile-First
- **关键字**: `Streamlit Custom Component`, `CSS Gradient`, `Fixed Header`, `Mobile UI`, `Compact Design`

---

## 1. 背景 (Context)

在开发 "REQ-006: 垂直堆叠式战斗顶栏" 时，我们面临的主要挑战是如何在 Streamlit 这种非原生移动端框架中，实现一个 **高度紧凑**、**信息密度大** 且 **视觉层级分明** 的战斗状态栏。

传统的 `st.progress` 或 `st.metric` 组件自带过多的 Margin/Padding，且无法自定义高度，这在寸土寸金的移动端屏幕上（尤其是需要同时显示 Boss 和 Player 状态时）是不可接受的。

## 2. 核心经验 (Key Learnings)

### ✅ 最佳实践 (What We Did Right)

#### 2.1 "背景即进度条" (Background as Progress Bar)
我们放弃了独立的进度条组件，而是利用 CSS `linear-gradient` 直接将血条整合进容器背景中。

-   **做法**:
    ```python
    # Calculate percentage
    pct = 50 
    # CSS Linear Gradient: The sharp transition creates a bar effect
    bg = f"linear-gradient(to right, {fill_color} {pct}%, {empty_color} {pct}%)"
    ```
-   **优势**:
    1.  **节省空间**: 节省了原本需要独立一行的进度条空间 (通常 ~20px)。
    2.  **视觉一体化**: 容器本身变成了一个巨大的信息指示器，用户扫视即可感知状态。
    3.  **性能**: 纯 CSS 实现，无额外 DOM 节点开销。

#### 2.2 垂直堆叠的 Fixed Header (Twin-Bar Fixed Layout)
对于复杂的状态头（如 多方对战），单行排列容易造成拥挤。我们采用了垂直堆叠的 Fixed 布局。

-   **CSS 结构**:
    ```css
    .battle-header-fixed {
        position: fixed;
        display: flex;
        flex-direction: column; /* 垂直堆叠 */
        /* ... */
    }
    .battle-row {
        height: 40px; /* 严格锁死高度 */
        display: flex; /* 行内 Flex 布局 */
    }
    ```
-   **Spacer 计算**: 
    必须精准计算 Spacer 的高度。`Spacer Height` = `Row Height` * `Row Count` + `Padding`. 
    在本项目中：`40px * 2 rows + 20px padding = 100px`.

#### 2.3 视觉覆写与 Z-Index 管理
为了保证文字在动态变化的背景（深红/深蓝）上始终清晰，我们应用了统一的 Text Shadow 策略，并确保 Header 的 `z-index` 足够高。

-   **Code**:
    ```css
    .battle-row {
        text-shadow: 1px 1px 2px #000; /* 增强对比度 */
        z-index: 1000; /* 确保浮于 Streamlit 内容之上 */
    }
    ```

### ⚠️ 避坑指南 (What To Avoid)

#### 3.1 避免使用 Streamlit 原生列布局 (`st.columns`) 做 Header
-   **错误尝试**: 试图在 Fixed 容器内使用 `st.columns`。
-   **后果**: Streamlit 的 Column 系统会注入大量的 Padding 和 Gap，且在移动端会自动坍缩成垂直排列，导致 Header 布局瞬间崩坏。
-   **修正**: 在 Fixed Header 内部，**必须** 使用纯 HTML/CSS (`display: flex`) 来控制布局。

#### 3.2 移动端顶部偏移量 (Top Offset)
-   **问题**: `top: 0` 会被 Streamlit 顶部的 Hamburger Menu 和 Deploy Button 遮挡。
-   **经验值**: 
    -   PC端: `top: 3.5rem` 通常是安全的。
    -   移动端: 如果 Streamlit 处于 Embedded 模式，可能需要根据具体 User Agent 调整。目前 `3.5rem` 是一个折中值。

#### 3.3 状态栏信息的过载
-   **设计原则**: 在 40px 高度内，不要试图放入超过 3 类信息 (Icon, HP, Key Stat)。
-   **取舍**: 我们移除了详细的数值描述（如 "Health: 100/100" -> "100/100"），靠图标传达含义。

## 3. 代码片段速查 (Snippets)

**生成百分比渐变背景 (Python helper)**:

```python
def get_gradient_bg(current, max_val, color_fill, color_empty):
    pct = max(0.0, min(1.0, current / max_val)) * 100
    return f"linear-gradient(to right, {color_fill} {pct}%, {color_empty} {pct}%)"
```

**CSS Flex Row 模板**:

```css
.row-container {
    display: flex;
    align-items: center;
    justify-content: space-between; /* 左右令贴边 */
    padding: 0 16px;
    height: 40px;
}
```
