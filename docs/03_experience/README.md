# Developer Experience & Guidelines

这里沉淀了我们在开发《锅不能停》过程 WN积积累的宝贵经验、踩过的坑以及技术决策的最佳实践。

## 目录索引 (Index)

为了方便 AI 检索和人类阅读，我们将经验按**领域**进行了严格分类：

### 1. 架构与规范 (Architecture & Code Standards)
*   **[2024 Architecture Core Design Principles](./2024_Architecture_Core_Design_Principles.md)** 🆕
    *   **核心内容**: "烹饪即战斗"设计哲学、Pot 缓冲机制、信号处理 ($f(t)$) 架构、Tag 与 Modifier 系统设计。
    *   **适用场景**: 理解核心游戏逻辑、设计新战斗机制、扩展 Tag 系统。
    *   **关键词**: `Core Logic`, `Signal`, `Pot`, `Mechanics`

*   **[2024 UI Architecture Pattern](./2024_UI_Architecture_Pattern.md)** 🆕
    *   **核心内容**: 为什么选择 Streamlit、即时模式 (Immediate Mode) UI 模式、逻辑/视图分离原则。
    *   **适用场景**: UI 架构选型、理解渲染循环、前端重构。
    *   **关键词**: `UI Architecture`, `Immediate Mode`, `Pure Function`

*   **[2024 Content Scripting Protocol](./2024_Content_Scripting_Protocol.md)** 🆕
    *   **核心内容**: 内容脚本沙盒化原则、Context Protocol、场景扩展模式。
    *   **适用场景**: 编写剧情脚本、开发 Mod 系统、扩展游戏内容。
    *   **关键词**: `Scripting`, `Modding`, `Narrative`

*   **[2024 Architecture Review Guide](./2024_Architecture_Review_Guide.md)** 🆕
    *   **核心内容**: 架构审查方法论、"设计-实现"差距识别、空函数/未使用字段检测、问题分类与输出规范。
    *   **适用场景**: 进行代码审查、发现隐藏的技术债、验证设计文档落地情况。
    *   **关键词**: `Architecture`, `Code Review`, `审查`, `设计文档`, `Dead Code`

*   **[2023 UI Refactoring Guide](./2023_UI_Refactoring_Guide.md)**
    *   **核心内容**: `View Model` 模式、视图与交互分离、代码重构原则 (DRY, Broken Window)、组件命名规范。
    *   **适用场景**: 编写新的 UI 组件、重构旧代码、设计代码结构。

### 2. 渲染技术 (Rendering Implementation)
*   **[2024 Streamlit Fixed Header Guide](./2024_Streamlit_Fixed_Header_Guide.md)** 🆕
    *   **核心内容**: Streamlit 中 sticky 不生效的原因、使用 Fixed + Spacer 的替代方案、CSS 样板代码、Z-index 管理。
    *   **适用场景**: 开发需要吸顶/常驻顶部的 UI 组件 (如 Boss 状态栏、导航栏)。
    *   **关键词**: `Streamlit`, `CSS`, `Layout`, `Fixed Header`, `Sticky`

*   **[2024 Streamlit Compact Mobile UI Guide](./2024_Streamlit_Compact_Mobile_UI_Guide.md)** 🆕
    *   **核心内容**: 紧凑型双行 Fixed Header 实现经验、"背景即进度条"的 CSS 技巧、移动端高度控制与避坑。
    *   **适用场景**: 开发移动端优先布局、高密度信息展示、多实体战斗 UI。
    *   **关键词**: `Mobile UI`, `Compact Design`, `CSS Gradient`, `Fixed Header`

*   **[2023 Streamlit HTML Rendering Guide](./2023_Streamlit_HTML_Rendering_Guide.md)**
    *   **核心内容**: Streamlit Markdown 缩进陷阱、HTML 清理工具函数 (`clean_html`)、CSS 作用域管理。
    *   **适用场景**: 解决 UI 渲染异常、编写复杂的 HTML/CSS。

### 3. 设计与流程 (Design & Workflow)
*   **[2024 Intuition-Based System Design Guide](./2024_Intuition_Based_System_Design.md)** 🆕
    *   **核心内容**: 如何利用直觉构建系统、避免反直觉设计、利用现实法则（如营养学）进行游戏化映射。
    *   **适用场景**: 系统设计初期、设计卡牌/物品体系、解决"规则难以记忆"的问题。
    *   **关键词**: `Intuition`, `System Design`, `First Principles`, `直觉`

*   **[2024 Requirements Writing Guide](./2024_Requirements_Writing_Guide.md)** 🆕
    *   **核心内容**: 需求文档职责边界 (Why vs How)、文档拆分原则、标准化结构模板、检查清单。
    *   **适用场景**: 编写需求文档、进行产品规划、避免需求与实现混淆。
    *   **关键词**: `Requirements`, `Documentation`, `Why`, `How`, `需求文档`, `产品经理`

*   **[2023 UI Redesign Workflow](./2023_UI_Redesign_Workflow.md)**
    *   **核心内容**: 设计思维 (Critical Thinking)、认知负荷控制、需求文档规范、沟通精确性。
    *   **适用场景**: 启动新功能开发、进行 UI/UX 设计讨论。

## 历史归档
原 `02_technology` 下的技术文档已全部提取并重构为上述经验文档（2024-05-20）。