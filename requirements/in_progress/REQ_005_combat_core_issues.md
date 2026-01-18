# REQ-005: 核心战斗系统架构整改 (索引)

**Context**: 架构审查发现核心战斗系统存在多处"设计已完成但实现未落地"的情况，影响核心玩法体验。

- **状态**: 🟡 进行中 (In Progress)
- **优先级**: P0 (Critical)
- **创建日期**: 2026-01-XX

---

## 子需求索引

| 编号 | 需求 | 优先级 | 状态 | 文档 |
|------|------|--------|------|------|
| 5.1 | Buff 系统结算 | P0 | ⚪ 待处理 | [REQ_005_1_buff_system.md](./REQ_005_1_buff_system.md) |
| 5.2 | 投喂机制 | P0 | ⚪ 待处理 | [REQ_005_2_feed_mechanism.md](./REQ_005_2_feed_mechanism.md) |
| 5.3 | Boss AI 抽象 | P1 | ⚪ 待处理 | [REQ_005_3_boss_ai.md](./REQ_005_3_boss_ai.md) |
| 5.4 | HP 处理一致性 | P1 | ⚪ 待处理 | [REQ_005_4_hp_consistency.md](./REQ_005_4_hp_consistency.md) |
| 5.5 | 技法附加效果 | P2 | ⚪ 待处理 | [REQ_005_5_modifier_payloads.md](./REQ_005_5_modifier_payloads.md) |
| 5.6 | 卡牌效果扩展性 | P2 | ⚪ 待处理 | [REQ_005_6_effect_system.md](./REQ_005_6_effect_system.md) |

**图例**: ⚪待处理 | 🟡进行中 | ✅已完成 | ❌已取消

---

## 背景

本项目的战斗系统设计参考了《杀戮尖塔》，核心理念是"烹饪即战斗"。设计文档已经定义了完整的机制（信号系统、Buff/Debuff、投喂等），但代码实现存在缺口，导致：

1. **核心循环不完整** - 中毒/回血等状态效果从未生效
2. **承诺功能缺失** - 设计文档中的投喂机制未实现
3. **扩展性受限** - Boss AI 硬编码，无法快速添加新敌人

## 相关文档

- [战斗系统设计](../../docs/01_gamedesign/02_gameplay/system_combat.md)
- [信号架构设计](../../docs/01_gamedesign/02_gameplay/combat_signal_architecture.md)
- [核心逻辑文档](../../docs/02_technology/core/README.md)