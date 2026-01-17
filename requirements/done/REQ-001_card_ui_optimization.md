# REQ-001: 手牌界面视觉与交互优化

**状态**: 🚧 进行中 (In Progress)
**优先级**: P0 (High)
**负责人**: Product Manager (AI)
**最后更新**: 2023-10-27

---

## 1. 需求背景 (Context)
当前战斗界面的手牌（Card UI）存在信息层级混乱、关键数值不突出、冗余信息占用空间等问题。需要根据“认知负荷最小化”原则进行重构，使玩家能更快抓住核心策略信息。

参考原则：`Docs/03_experience/2023_UI_Redesign_Workflow.md`

## 2. 变更详情 (Specifications)

### 2.1 布局层级重构 (Layout Restructuring)
*   **旧布局**: `Header -> Flavor Text -> Tags/Stats -> Footer(Type)`
*   **新布局**: `Header -> Stats(Prominent) -> Tags -> Flavor Text(Bottom)`
*   **目的**: 遵循 "Function over Form" 原则，将游戏性数据（Stats）置于视线高优区，将装饰性文本（Flavor）沉底。

### 2.2 顶部栏整合 (Header Consolidation)
*   **🔴 移除**: 底部的独立类别栏（Footer），释放约 24px 垂直空间。
*   **🟢 新增**: 将卡牌类别（技法/食材/行动）合并至顶部 Header。
    *   **方案**: 在卡牌名称右侧或作为 Header 的背景色语义暗示。
    *   **颜色规范**: 保持现有逻辑（Ingredients: `#3a5a40`, Tech: `#991b1b`, Action: `#1e3a8a`）。

### 2.3 数值可视化增强 (Stats Visibility)
*   **🔴 问题**: 现在的攻击/防御数值字号过小 (`0.95em`)，在深色背景下辨识度低。
*   **🟢 改进**:
    *   **字号**: 提升至 `1.2em` 或更大。
    *   **样式**: 增加半透明深色底板 (`rgba(0,0,0,0.4)`) 以增加对比度。
    *   **强调**: 确保 ⚔️(Damage) 和 🛡️(Block) 图标与数字同样清晰。

### 2.4 描述文本降级 (Flavor Text Demotion)
*   **🟢 改进**:
    *   位置移至卡牌最底部。
    *   颜色改为更暗的灰色 (`#888` 或 `rgba(255,255,255,0.5)`)。
    *   使用斜体 (`font-style: italic`) 明确其装饰属性。

---

## 3. 验收标准 (Acceptance Criteria)
1.  [ ] **UI**: 卡牌底部无额外 Footer，高度利用率提升。
2.  [ ] **UI**: 伤害/护甲数值一眼可见，显著大于描述文本。
3.  [ ] **UI**: 剧情描述位于底部且不抢占视觉焦点。
4.  [ ] **Code**: 代码结构清晰，样式尽量通过内联样式或 `styles.py` 统一管理（当前暂用内联）。

## 4. 执行进度 (Progress Tracking)

| 任务模块 | 细分项 | 状态 | 备注 |
| :--- | :--- | :--- | :--- |
| **Header** | 移除 Footer HTML 生成逻辑 | ✅ 已完成 | `card_ui.py` |
| **Header** | 将 Type 文本移入 Header | ✅ 已完成 | 增加副标题样式处理 |
| **Body** | 调整 Stats 字体大小与背景 | ✅ 已完成 | `font-size: 1.2em` + `bg: rgba(0,0,0,0.3)` |
| **Body** | 重排 HTML 结构 (Stats上移) | ✅ 已完成 | 调整了HTML拼接顺序 |
| **Body** | 样式化 Flavor Text | ✅ 已完成 | 变灰、变斜、沉底 |

---

> **PM 备注**: 请开发人员在修改 `src/ui/components/card_ui.py` 时严格参考上述 Spec。