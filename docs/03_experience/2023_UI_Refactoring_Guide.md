## UI 架构与代码重构标准 (UI Architecture & Refactoring Standards)

**关键词**: `Architecture`, `View Model`, `Refactoring`, `Naming`, `Clean Code`

---

### 1. 架构模式 (Architecture Patterns)

#### 1.1 View Model 模式
**核心思想**: 解耦业务逻辑与视图渲染。
在 Streamlit 开发中，直接在渲染函数中处理复杂业务逻辑（如计算属性、状态判断）会导致代码难以维护。应采用 **View Model** 模式：

*   **Logic Layer (`_card_to_view`)**: 将复杂的业务对象（Business Object）转换为简单的视图对象（View Model）。处理所有 `if-else` 判断、数值计算和文本格式化。
*   **Data Layer (`CardView`)**: 纯数据类 (Dataclass)，仅包含 UI 渲染所需的属性（如 `header_color`, `icon_path`, `display_text`）。
*   **Render Layer (`get_card_html`)**: 傻瓜式渲染器。只负责将 View Model 的数据填入 HTML 模板，不包含任何业务逻辑。

**优势**:
*   **可测试性**: 逻辑转换层可以独立测试，无需启动 Streamlit。
*   **扩展性**: 修改 UI 布局不影响逻辑，修改业务规则不影响 HTML 结构。

#### 1.2 交互与视图分离 (Separation of View & Interaction)
即使在 Streamlit 这种脚本式框架中，也应严格分离“生成 HTML”和“处理交互”。

*   **View Generators (Pure Functions)**:
    *   输入: Data Object / View Model
    *   输出: HTML String
    *   职责: 关注 CSS 样式、DOM 结构、静态展示。
    *   示例: `get_ingredient_card_html(card_view)`
*   **Interaction Wrappers (Event Handlers)**:
    *   输入: App State, Data Object
    *   输出: None (Side Effects)
    *   职责: 关注 `st.button` 的 Key 生成、`disabled` 状态管理、回调函数绑定。
    *   示例: `render_card_interaction(state, card)`

```python
# ✅ 推荐结构示例
def render_card_interaction(state, card):
    # 1. Prepare Data
    view_model = _card_to_view(card)
    # 2. Generate View
    html = get_card_html(view_model)
    st.markdown(html, unsafe_allow_html=True)
    # 3. Handle Interaction
    if st.button("Select", key=f"btn_{card.id}"):
        handle_selection(state, card)
```

---

### 2. 代码健康原则 (Code Health Principles)

#### 2.1 破窗理论 (The Broken Window Theory)
*   **原则**: 废弃的代码必须立即删除，而不是注释掉或留着“以此备用”。
*   **实践**: 当 `cooking.py` 中的旧逻辑被 `IngredientCard` 取代后，必须物理删除旧文件。代码库中只应保留当前生效的逻辑。版本控制系统 (Git) 负责记忆过去，而不是你的代码库。

#### 2.2 DRY (Don't Repeat Yourself)
*   **原则**: 任何逻辑如果出现了两次，就应该警惕；出现了三次，必须重构。
*   **实践**: 字符串处理函数（如 `clean_html`）不应在多个模块中复制粘贴，而应下沉到 `src/ui/components/common.py` 等核心工具库中。

---

### 3. 命名规范 (Naming Conventions)

#### 3.1 基于“意图”而非“内容” (Intent-based Naming)
组件命名应描述其“用途”或“形态”，而不是它当前展示的“业务内容”。

*   **❌ Bad (Content-based)**:
    *   `ui_inventory_list`: 只有背包能用？商店能不能用？
    *   `ui_boss_hp_bar`: 只有 Boss 能用？精英怪能不能用？
    *   `ui_item_box`: 只能放物品？
*   **✅ Good (Intent-based)**:
    *   `ui_grid_layout`: 任何网格状列表。
    *   `ui_progress_bar`: 任何进度条。
    *   `ui_obtain_msg` / `ui_info_badge`: 通用的获得提示或信息徽章，既可以展示物品，也可以展示经验、成就。

通过抽象命名，可以促进组件在不同业务场景下的复用。