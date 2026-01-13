# AI Coding Guidelines & Best Practices

本文档记录了《锅不能停》项目中的核心开发规范，特别是针对核心逻辑层的特殊架构要求。

## 1. 战斗逻辑：信号系统 (Signal System)

本项目采用了基于 **信号处理 (Signal Processing)** 的战斗架构。

### A. 核心思维
*   **$f(t)$ 而非 $Value$**: 任何战斗属性（攻击、防御、DoT）本质上都是随时间变化的函数。
*   **绝对时间轴 (Absolute Time)**: 游戏使用全局唯一的 `state.time` (ticks)。
    *   **禁止**在 State 中存储“剩余回合数”并手动递减。
    *   **必须**在对象创建时记录 `start_time` 和 `duration`。
    *   判断过期使用 `current_time >= start + duration`。

### B. 安全规则 (Safety)
*   **禁止同帧循环 (No Loops within Tick)**:
    *   计算流程必须单向：`Input -> Aggregation -> Resolution -> Integration`。
    *   严禁 Resolution 层（结算伤害）反过来修改 Aggregation 层（Buff状态）。
*   **延迟反馈 (Delayed Feedback)**:
    *   如果需要“受伤触发反击”，必须生成一个**下一回合 ($t+1$)** 执行的 Pending Event。

### C. 代码风格
*   核心逻辑 (`core/`) 严禁导入 `streamlit` 或 `ui/` 模块。
*   使用 `Signal` 类提供的算子 (`rect`, `decay`) 来描述 Buff 行为，而不是写死 `if/else`。

## 2. UI 开发
*   UI 层只负责渲染 `State` 快照。
*   显示 Buff 剩余时间时，使用 `buff.get_remaining(state.time)` 计算。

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