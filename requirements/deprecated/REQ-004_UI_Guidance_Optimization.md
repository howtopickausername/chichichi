# REQ-004: UI与信息展示优化 (UI Optimization)

- **状态**: ⚪ 待处理
- **优先级**: P1
- **父需求**: [REQ-000](./REQ-000_Gameplay_Overhaul_Master.md)

---

## 为什么要做

### 问题现状
玩家在游戏中看到卡牌时，可能无法通过图标直观区分“蛋白质”和“油脂”。当前的 Tooltip 信息可能不足以解释“Carb 回费”等隐性逻辑。

### 业务影响
增加学习成本，导致玩家错过 Combo 机会。

---

## 验收标准

- [ ] **可视化 Tag**:
    - [ ] 为 TAG_PROTEIN, TAG_FAT, TAG_CARB, TAG_FIBER 设计或分配 distinct 的图标/颜色（如 红/黄/白/绿）。
- [ ] **Tooltip 更新**:
    - [ ] 鼠标悬停在卡牌上时，清晰显示其包含的 Tag 及其具体作用（例如："油脂: 提供 5点 基础护盾"）。
- [ ] **关键字高亮**:
    - [ ] 卡牌描述中的“肉”、“油”、“碳水”等关键词应有高亮显示。

## 影响范围
- `src/ui/components/`: 卡牌渲染组件
- `src/core/text_resource.py`: 文本资源
