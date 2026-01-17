# Developer Experience & Guidelines

这里沉淀了我们在开发《锅不能停》过程中积累的宝贵经验、踩过的坑以及技术决策的最佳实践。

## 目录索引

## Technical Architecture (02_technology): $\leftarrow$ **START HERE for Code Structure**
    *   **[Core Logic](./02_technology/core/README.md)**: Battle Mechanics, Signals ($f(t)$).
    *   **[User Interface](./02_technology/ui/README.md)**: Streamlit Rendering, Pages.
    *   **[Content Scripting](./02_technology/content/README.md)**: Narrative Protocols.

## Experience & Best Practices

*   [2023 UI Refactoring Guide](2023_UI_Refactoring_Guide.md)
*   [2023 Streamlit HTML Rendering & DRY Guide](2023_Streamlit_HTML_Rendering_Guide.md)
    *   **关键词**: Streamlit, Markdown, HTML Rendering, DRY, Utilities
    *   **核心内容**: 
        1. 避免 Streamlit Markdown 渲染陷阱 (缩进解析为代码块)。
        2. 代码复用 (DRY): 集中化 HTML 清理函数。