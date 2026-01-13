# 🍲 锅不能停 (ChiChiChi Rebuild) - AI 代码生成指南

本文档用于指导 AI Assistant 在在此项目中生成代码、添加功能和修改逻辑。请严格遵循以下架构原则和开发规范。

## 1. 项目概览

本项目是一个基于 **Streamlit** 的文字冒险/Roguelike 游戏 MVP。
架构设计遵循 **逻辑与表现分离** 的原则，并借鉴了 **Polity** 的设计思想（状态驱动、剧本化流程）。

核心技术栈：
- **UI/Framework**: `Streamlit`
- **Logic/State**: `Python Dataclasses`, `st.session_state`
- **Flow Control**: Centralized `GameFlow` Director

---

## 2. 目录结构与职责 (Directory Structure)

AI 在生成代码时，必须将文件放置在正确的目录下：

*   **`src/content/` (内容层)**
    *   **职责**: 存放游戏剧本、对话文本、物品定义、事件脚本。
    *   **AI 行为**: 生成新的剧情或物品时，应优先修改此处。这里**不应包含 UI渲染代码**（如 `st.write`），而应通过 Context 协议抽象交互。
    *   *Example*: `intro_scripts.py`, `camp_scripts.py`

*   **`src/core/` (核心层)**
    *   **职责**: 存放纯 Python 逻辑、数据模型、状态机、枚举。
    *   **规则**: **严禁**在此目录下导入 `streamlit` (除 `flow.py` 外) 或编写 UI 代码。保持逻辑纯净，便于单元测试。
    *   *Example*: `mechanics.py` (战斗逻辑), `gamedata.py` (数据定义), `flow.py` (全局流程)

*   **`src/ui/` (表现层)**
    *   **职责**: 负责将 `core` 中的状态渲染为 Streamlit 组件。
    *   **`ui/pages/`**: 全屏页面逻辑 (e.g. `battle.py`, `camp.py`)。
    *   **`ui/components/`**: 可复用的 UI 组件 (e.g. `hud.py`, `cooking.py`)。
    *   *Example*: `render_battle()`, `render_ingredient_card()`

*   **`src/app.py` (入口)**
    *   **职责**: 应用程序入口，负责 Session 初始化、全局路由分发。
    *   **规则**: 保持精简，只做路由，不写具体逻辑。

---

## 3. 核心架构模式 (Architecture Patterns)

### 3.1 状态管理 (State Management)
- **全局状态**: 使用 `st.session_state` 存储跨页面状态（如 `page`, `battle_state`, `inventory`）。
- **初始化**: 所有状态初始化必须在 `app.py` 的 `init_session()` 中声明，防止 `KeyError`。
- **数据类**: 复杂状态对象（如战斗状态）应定义为 `@dataclass` (见 `core/mechanics.py`)，并提供操作方法（如 `next_turn()`）。

### 3.2 流程控制 (Flow Control)
- **GameFlow**: 所有的 **页面跳转** 和 **阶段切换** 必须通过 `core.flow.GameFlow` 类中的静态方法执行。
- **禁止**: 不要在 UI 按钮的回调中直接修改 `st.session_state.page`，应调用 `GameFlow.start_new_game()` 等语义化方法。

### 3.3 剧本系统 (Script System)
- **Context Protocol**: 剧情脚本（如序章）应作为函数编写，接收一个 `Context` 对象（协议）。
- **解耦**: 脚本负责逻辑判断（Step 1 -> Step 2），Context 负责实际的副作用（UI 更新、状态变更）。
- **示例**:
  ```python
  # content/some_script.py
  def script_main(ctx: ScriptContext):
      if ctx.step == 0:
          # 只描述内容，不直接调用 st.button
          ctx.show_dialogue("Hello")
          if ctx.wait_for_input():
              ctx.go_next()
  ```

---

## 4. 编码规范 (Coding Standards)

1.  **类型注解 (Type Hinting)**:
    *   所有函数参数和返回值必须包含类型注解。
    *   使用 `typing.List`, `typing.Optional`, `typing.Protocol` 等。

2.  **UI 组件化**:
    *   不要在 `pages` 文件中写大段的 HTML/CSS string。
    *   通用 UI 元素（如卡片、对话框）应封装在 `ui/components/` 中。
    *   使用 `ui/styles.py` 中定义的统一并在全局加载的 CSS 样式。

3.  **数据驱动**:
    *   避免在代码中硬编码数值（如攻击力 `5`）。应尽量提取到常量或 `gamedata` 配置中。

4.  **错误处理**:
    *   使用 `ui_system_msg(msg, "error")` 显示用户友好的错误信息，而不是直接抛出 Python 异常。

---

## 5. AI 生成任务Checklist

当你接到任务时，请按以下步骤思考：

1.  **明确变更类型**: 是修改 UI (去 `ui/`)，还是修改规则 (去 `core/`)，还是新增剧情 (去 `content/`)？
2.  **检查依赖**: 是否需要引入新的 Session State？如果是，记得在 `app.py` 初始化。
3.  **遵循现有模式**:
    - 如果是写 UI，参考 `ui/pages/intro.py`。
    - 如果是写逻辑，参考 `core/mechanics.py`。
    - 如果是写流程跳转，检查 `core/flow.py`。
4.  **自验证**: 生成的代码必须能直接运行，必要的 import 必须完整。

---

**End of Guidelines**
