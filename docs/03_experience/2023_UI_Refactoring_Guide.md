## 最佳实践：UI 组件演进与重构经验

**关键词**: `UI Architecture`, `Refactoring`, `Streamlit`, `Component Design`, `Naming Convention`

---

### 1. 遇到的问题

在项目初期向中期过渡的阶段，我们在 UI 组件层遇到了典型的"成长痛"：

1.  **废弃代码残留 (`cooking.py`)**: 
    *   随着核心数据结构（`gamedata`）的升级，旧的展示逻辑被新的 `IngredientCard` 取代。
    *   但旧文件 `cooking.py` 未被及时清理，导致项目中存在两套数据映射逻辑（一套硬编码字典，一套动态对象属性），造成维护困扰。
2.  **职责耦合 (`card_ui.py`)**: 
    *   `render_card` 函数随着卡片类型增加（Ingredient, Tech, Action），内部充斥了大量 `if-else` 判断。
    *   同一个函数既负责**拼装复杂的 HTML 字符串**（View），又负责**处理 Streamlit 按钮事件与状态校验**（Interaction），导致代码难以阅读且难以拆分测试。
3.  **命名限制复用 (`ui_item_box`)**: 
    *   组件被命名为 `ui_item_box`（基于业务实体：物品），但在后续开发中，需要用它来展示“非物品”的奖励（如经验、BUFF）。
    *   过于具体的业务命名限制了开发者复用该组件的联想，导致可能会出现 `ui_skill_box`, `ui_xp_box` 等重复功能的组件。

---

### 2. 反模式 (What went wrong)

*   **❌ 保存“僵尸代码”以备后用**：不要保留已经被废弃的完整业务模块代码（如旧版 `cooking.py`）。版本控制系统（Git）已经保存了历史，代码库中应当只保留当前生效的代码。
*   **❌ 在主渲染循环中直接构建 HTML**：在 `render_` 函数中直接进行字符串拼接，导致逻辑层（判断是否可点击）与视图层（CSS样式、HTML Tag结构）混杂。
*   **❌ 基于“内容”而非“意图”命名**：将通用 UI 组件命名为 `ItemBox`（内容），而不是 `ObtainMessage` 或 `InfoBadge`（意图/形态）。

---

### 3. 正确做法 (Best Practices)

#### A. 及时清理废弃代码 (The Broken Window Theory)
*   **Action**: 当新的 `Tag` 系统和 `IngredientCard` 完善后，应当立即搜索并标记所有引用旧逻辑的代码。
*   **Rule**: 任何重构如果不包含“删除旧代码”这一步，都是未完成的。
*   **Result**: 移除了 `cooking.py`，消除了数据定义的二义性。

#### B. UI 组件的分层架构 (View vs Interaction)
即使在 Streamlit 这种脚本式框架中，也应分离视图与交互：
*   **View Generators**: 纯函数，输入 Data，输出 HTML String。
    *   例如: `get_ingredient_card_html(card)`, `get_tech_card_html(card)`
    *   职责：关注 CSS 样式、排版、图标渲染。
*   **Interaction Wrappers**: 过程函数，调用 View Generators，绑定 Streamlit 组件。
    *   例如: `render_card(state, card)`
    *   职责：关注 `st.button` 的 Key 生成、`disabled` 状态逻辑、点击后的回调触发。

```python
# ✅ 推荐结构
def get_tech_card_html(card): ... # Returns str
def render_card(state, card):
    html = get_tech_card_html(card)
    st.markdown(html, ...)
    if st.button(...): ...
```

#### C. 基于“意图”的通用组件命名
*   **Action**: 将 `ui_item_box` 重命名为 `ui_obtain_msg`。
*   **Naming Guide**:
    *   Feature-based (Bad): `ui_inventory_list`, `ui_boss_hp_bar` (除非它真的只能用于 Boss)
    *   Intent-based (Good): `ui_grid_list`, `ui_progress_bar`, `ui_status_badge`
*   **Result**: 现在该组件可以被清晰地用于“获得物品”、“获得经验”、“获得成就”等多种场景，减少了重复代码。

---

### 4. 总结
在快速迭代的原型开发（MVP）中，UI 代码最容易腐化。保持 **"结构分层"** 和 **"命名抽象"**，并 **"无情地删除废弃代码"**，是维持代码库健康的关键。
