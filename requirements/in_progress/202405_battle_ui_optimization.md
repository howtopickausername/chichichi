## 1. 需求背景 (Context)

本文件作为 **Battle UI Optimization** 的总控索引。详细需求已拆分为以下子文档：

- **状态**: 🟢 进行中 (In Progress)
- **优先级**: P0 (High)

---

## 2. 需求索引 (Requirements Index)

### P0 - 核心优化
*   [REQ-001: 动态数值反馈 (Dynamic Value Feedback)](./REQ_001_dynamic_value_feedback.md)
*   [REQ-002: 紧凑化战斗布局 (Compact Battle Layout)](./REQ_002_compact_battle_layout.md)

### P1 - 体验优化
*   [REQ-003: 锅的可视化 (The Pot Visualization)](./REQ_003_pot_visualization.md)
*   [REQ-004: 卡牌交互优化 (Card Interaction)](./REQ_004_card_interaction.md)

---

## 3. 技术规范 (Global Technical Notes)

- **UI/Logic 分离**: 遵循 `docs/README.md`，所有数值模拟必须在 `src/core/` 中实现。
- **HTML/CSS 渲染**: 遵循 `docs/03_experience/2023_Streamlit_HTML_Rendering_Guide.md`，使用 `clean_html`。
- **View Model**: 遵循 `docs/03_experience/2023_UI_Refactoring_Guide.md`，使用 View Model 模式。