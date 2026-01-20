# REQ-003: 技法卡逻辑适配 (Tech Card Adaptation)

- **状态**: ⚪ 待处理
- **优先级**: P1
- **父需求**: [REQ-000](./REQ-000_Gameplay_Overhaul_Master.md)

---

## 为什么要做

### 问题现状
新 Tag 体系建立后，旧的技法牌（如“爆炒”）可能无法正确识别目标（例如如何识别“油脂”并将其翻倍？）。需要更新技法卡的逻辑以识别 `TAG_FAT` 等新标签。

### 业务影响
如果技法卡不更新，新食材卡将无法产生核心玩法中的“涌现效应”（如 炼油+板油=超级盾），战斗乐趣减半。

---

## 验收标准

- [ ] **[炼油] (Render Fat)**:
    - [ ] 逻辑更新：识别目标卡是否包含 `TAG_FAT`。
    - [ ] 效果：若包含，则 Block 翻倍；且移除所有 Heal 效果（如有）。
- [ ] **[爆炒] (Stir Fry)**:
    - [ ] 逻辑更新：识别目标卡是否包含 `TAG_FIBER` (可选增强) 或通用负面 Tag。
    - [ ] 效果：净化负面 Tag。
- [ ] **[大火收汁] (Reduction)**:
    - [ ] 效果：针对 `Duration > 0` 的效果，缩短 Duration 并增加 Value。

## 影响范围
- `src/core/mechanics.py`: Modifier 结算逻辑
- `src/core/cards.py`: TechModifier 定义
