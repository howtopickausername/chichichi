# REQ-001: Tag 系统逻辑更新

- **状态**: 🟡 进行中
- **优先级**: P0
- **父需求**: [REQ-000](./REQ-000_Gameplay_Overhaul_Master.md)

---

## 为什么要做

### 问题现状
旧的 Tag 系统（如“石化”、“Simple Defense”）比较杂乱，缺乏体系。随着引入“营养学法则”，现有的 Tag 无法表达 Carb/Fat/Protein 等核心概念。

### 业务影响
底层数据结构不支持新玩法，导致新设计的卡牌无法正确生效或逻辑混乱。

---

## 验收标准

- [ ] **定义新基础 Tag**:
    - [ ] `TAG_PROTEIN`: 相关效果需包含 Heal (回血) 或 Damage (伤害) 加成。
    - [ ] `TAG_FAT`: 相关效果需包含 Block (护盾)。
    - [ ] `TAG_CARB`: 需标识为“能量/运转”相关（具体生效可依赖卡牌本身或技法）。
    - [ ] `TAG_FIBER`: 需标识为“净化/过牌”相关。
- [ ] **清理旧 Tag**:
    - [ ] 移除不再使用的测试用 Tag（如 `Simple Defense` 等），避免误用。
- [ ] **兼容性**:
    - [ ] 确保新 Tag 能够被现有的 Signal 系统正确解析 (Rect/Pulse)。

## 影响范围
- `src/core/gamedata.py`: Tag 定义
- `src/core/cards.py`: Tag 数据结构 (如果需要扩展字段)
