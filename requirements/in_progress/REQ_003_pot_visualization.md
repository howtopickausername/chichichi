# REQ-003: 锅的可视化 (The Pot Visualization)

**Context**: 核心机制缺乏表现力，文字描述像服务器日志，缺乏沉浸感。

- **状态**: ⚪ 待处理 (Pending)
- **优先级**: P1 (Medium)
- **父需求**: [Battle UI Optimization](./202405_battle_ui_optimization.md)

---

## 需求详情 (Details)

### 1. 图形化展示
- **描述**: 用视觉元素替代纯文本日志。
- **行动**: 
    - 使用 **Progress Bar** 展示锅的进度/热度。
    - 使用 **Icon 列表** 展示当前的 Active Modifiers (技法效果)。

---

## 技术实现提示 (Technical Notes)
- **CSS**: 注意 Streamlit 原生 Progress bar 的样式限制，必要时可使用 Custom HTML/CSS component。