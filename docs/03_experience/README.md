# Developer Experience & Guidelines

这里沉淀了我们在开发《锅不能停》过程中积累的宝贵经验、踩过的坑以及技术决策的最佳实践。

## 目录索引 (Index)

为了方便 AI 检索和人类阅读，我们将经验按**领域**进行了严格分类：

### 1. 架构与规范 (Architecture & Code Standards)
*   **[2023 UI Refactoring Guide](./2023_UI_Refactoring_Guide.md)**
    *   **核心内容**: `View Model` 模式、视图与交互分离、代码重构原则 (DRY, Broken Window)、组件命名规范。
    *   **适用场景**: 编写新的 UI 组件、重构旧代码、设计代码结构。

### 2. 渲染技术 (Rendering Implementation)
*   **[2023 Streamlit HTML Rendering Guide](./2023_Streamlit_HTML_Rendering_Guide.md)**
    *   **核心内容**: Streamlit Markdown 缩进陷阱、HTML 清理工具函数 (`clean_html`)、CSS 作用域管理。
    *   **适用场景**: 解决 UI 渲染异常、编写复杂的 HTML/CSS。

### 3. 设计与流程 (Design & Workflow)
*   **[2023 UI Redesign Workflow](./2023_UI_Redesign_Workflow.md)**
    *   **核心内容**: 设计思维 (Critical Thinking)、认知负荷控制、需求文档规范、沟通精确性。
    *   **适用场景**: 启动新功能开发、进行 UI/UX 设计讨论。

## Technical Architecture (Links)
*   **[Core Logic](./02_technology/core/README.md)**
*   **[User Interface](./02_technology/ui/README.md)**
*   **[Content Scripting](./02_technology/content/README.md)**