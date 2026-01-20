# REQ-004: 卡牌交互优化 (Card Interaction)

**Context**: 交互分离（看牌、点按钮），操作繁琐，且按钮抢占视觉重点。

- **状态**: ⚪ 待处理 (Pending)
- **优先级**: P1 (Medium)
- **父需求**: [Battle UI Optimization](./202405_battle_ui_optimization.md)

---

## 需求详情 (Details)

### 1. 整体点击 (Clickable Card)
- **描述**: 废除卡牌下方独立的巨大 "出牌" 按钮。
- **行动**: 将整个卡牌区域做成可点击，或在卡牌内部集成紧凑的 Action Button。

### 2. 排版优化
- **描述**: 卡牌信息可读性差。
- **行动**: 
    - 增大卡牌描述文字字号。
    - 统一中英文术语格式。

---

## 技术实现提示 (Technical Notes)
- **Interaction Wrapper**: 遵循 `2023_UI_Refactoring_Guide.md`，使用 Wrapper 函数处理点击事件。
- **Ghost Button**: 可以使用不可见的 Ghost Button 覆盖在卡牌区域上方来实现“全卡点击”。