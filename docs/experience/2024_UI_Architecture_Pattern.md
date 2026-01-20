# UI 架构决策与即时模式 (UI Architecture & Immediate Mode Pattern)

- **日期**: 2024-05-20 (提取自原 UI 技术文档)
- **领域**: UI Architecture, Streamlit, Frontend
- **关键字**: `Immediate Mode UI`, `State Management`, `Pure Functions`, `Streamlit`

---

## 1. 架构选型：为什么选择 Streamlit? (Why Streamlit?)

我们选择 Streamlit 而非 React/Vue 或 PyGame，是基于以下 **Trade-off (权衡)**：

-   **优势 (Pros)**:
    -   **极高的生产力**: 编写 UI 就像写 Python 脚本一样简单 (`st.write`). 
    -   **数据可视化能力**: 原生支持 Charts, Dataframes，非常适合重数值的 RPG/Roguelike 调试与展示。
    -   **Python 闭环**: 全栈 Python，无需用 JS 编写前端，减少了上下文切换和数据序列化开销。
-   **劣势 (Cons)**:
    -   **渲染机制**: 每次交互都会 **Rerun** 整个脚本。
    -   **状态丢失**: 容易在 Rerun 中丢失临时变量。

**决策**: 对于一个侧重于机制验证和数值深度的项目，Streamlit 的开发效率优势远大于其性能劣势。

---

## 2. 核心模式：即时模式 UI (Immediate Mode UI)

为了应对 Streamlit 的 "Rerun" 特性，我们必须采用 **即时模式 (Immediate Mode)** 的设计思想。

### 2.1 纯函数渲染 (Pure Function Rendering)
-   **原则**: 渲染函数不应持有任何内部状态。
-   **公式**: `UI = f(State)`
-   **实践**: `render_hand(state)` 函数仅仅是读取 `state` 并画出 UI。它不拥有 "checkbox_is_checked" 这种变量，这些变量必须存储在 `st.session_state` 或传入的 `state` 对象中。

### 2.2 渲染循环 (The Rendering Loop)
标准的 Streamlit 交互流如下：
1.  **Read State**: 从 `st.session_state` 读取数据。
2.  **Draw UI**: 根据数据绘制组件。
3.  **Capture Input**: 用户点击按钮。
4.  **Mutate State**: 调用 `core` 逻辑修改状态 (e.g. `state.hp -= 10`)。
5.  **Rerun**: `st.rerun()` 触发下一帧。

**陷阱**: 
-   不要在渲染函数内部修改状态（除非是在回调函数中）。
-   不要依赖 Python 的全局变量或模块级变量来存储 UI 状态，它们会在 Server 重启或 Session 间产生不可预料的共享。

---

## 3. 视觉与逻辑分离 (Logic/View Separation)

尽管都在 Python 中，但必须强制设立 **Logic/UI Barrier**。
-   **规则**: `src/core` (Logic) **严禁导入** `src/ui` (View)。
-   **原因**: 
    -   一旦 Logic 依赖 UI，就无法进行独立的单元测试。
    -   如果未来要把前端换成 Unity/Godot，解耦的 Logic 层可以直接复用。

### 3.1 本地化与常量
UI 层不应包含硬编码的字符串（如 "Attack Power"）。
-   **实践**: 所有 UI 文本应引用自 `src/core/text_resource.py`。
-   **收益**: 这种解耦使得文案调整和多语言支持变得非常容易，无需在复杂的 UI 布局代码中搜寻字符串。
