# REQ-001: 动态数值反馈 (Dynamic Value Feedback)

**Context**: 玩家难以直观感知技法牌（Modifier）对食材牌（Ingredient）的具体影响，被迫进行脑内计算。导致心智负担重。

- **状态**: 🟢 进行中 (In Progress)
- **优先级**: P0 (High)
- **父需求**: [Battle UI Optimization](./202405_battle_ui_optimization.md)

---

## 需求详情 (Details)

### 1. Effective Value Display
- **描述**: 卡牌不仅显示 **基础数值 (Base Value)**，必须显示计算 Buff/Debuff 后的 **生效数值 (Effective Value)**。
- **逻辑对接**: 前端需要调用后端提供的 `preview_card_effect(card, context)` 接口（需在 `src/core` 实现或透出），获取模拟计算后的数值。

### 2. 可视化差异 (Visual Diff)
- **描述**: 直观展示数值变化方向。
- **规范**: 
    - 当 `Effective Value > Base Value` 时，数值应显示为 **绿色** 或附加 `▲` 符号。
    - 当 `Effective Value < Base Value` 时，数值应显示为 **红色** 或附加 `▼` 符号。
    - 示例: `10` -> `15 (+50%)`。

---

## 技术实现提示 (Technical Notes)
- **UI/Logic 分离**: 所有数值模拟必须在 `src/core/` 中实现，UI 层只负责渲染。
- **View Model**: 建议建立 `CardViewModel` 来处理“显示什么颜色数字”的逻辑。