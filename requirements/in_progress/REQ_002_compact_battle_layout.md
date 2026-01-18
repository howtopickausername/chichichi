# REQ-002: 紧凑化战斗布局 (Compact Battle Layout)

**Context**: 视线在顶部的 Boss 状态和底部的把手牌之间频繁大幅度跳动，导致眼部疲劳。

- **状态**: 🟢 进行中 (In Progress)
- **优先级**: P0 (High)
- **父需求**: [Battle UI Optimization](./202405_battle_ui_optimization.md)

---

## 需求详情 (Details)

### 1. 压缩中间区域 (Compress Core Area)
- **描述**: "The Pot" (锅) 区域目前占据了大量垂直空间且仅展示文本。
- **行动**: 将锅的区域高度压缩 50% 以上，文本信息改为图标或紧凑的 Log 形式。

### 2. 拉近视觉距离 (Visual Proximity) - Sticky Header
- **方案**: 采用 **Sticky Header (悬浮顶栏)**。
- **描述**: 利用 CSS `position: sticky/fixed` 将 Boss 的关键信息（意图 icon、HP、Block）固定在屏幕/容器顶部。
- **目标**: 确保即便页面滚动或锅区域较高时，关键战斗数据也始终处于视线边缘，消除视线大幅跳跃。

### 3. 侧边栏管理 (Sidebar Management)
- **描述**: Sidebar 喧宾夺主。
- **行动**: 在生产环境/游戏模式下，强制收起 Streamlit 的 Sidebar。提供顶部的 "Settings/Pause" 按钮用于呼出必要菜单。

---

## 技术实现提示 (Technical Notes)
- **CSS**: 需注意 CSS `z-index` 管理，确保 Header 不会被其他元素遮挡。
- **Rendering**: 使用 `clean_html` 处理 HTML 字符串，避免缩进陷阱。