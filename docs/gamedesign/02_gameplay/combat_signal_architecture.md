---
title: 战斗系统架构设计：信号系统
date: 2026-01-XX
status: Approved
---

# 战斗系统架构设计：信号系统 (Signal System Architecture)

本文档描述了《锅不能停》战斗系统的数值核心方案。虽然我们转向了**回合制卡牌**，但底层数值计算依然沿用**信号处理 (Signal Processing)** 架构，以确保复杂的 Buff 叠加（如：中毒+虚弱+伤害翻倍）能精确、无歧义地结算。

## 1. 核心理念

我们将战斗中的数值属性分为两类信号。

### A. 状态信号 (State Signals) - The Continuous $f(t)$
*   **定义**: 跨越多个回合存在的属性。
*   **自变量**: $t$ 代表 **Turn Index (回合数)**。
*   **示例**:
    *   **Buffs**: 中毒 ($Poison(t)$)、力量 ($Strength(t)$)。
    *   **Modifiers (锅环境)**: 本回合内有效的修饰器，实际上是一个 $Duration=1$ 的短效信号。

### B. 事件信号 (Event Signals) - The Impulse
*   **定义**: 打出卡牌或敌人攻击瞬间产生的数值脉冲。
*   **示例**:
    *   **Card Play**: 打出一张 [生蛇肉] 产生 $Damage_{Base} = 10$。
    *   **Enemy Attack**: Boss 进行一次攻击。

---

## 2. 信号处理管线 (The Processing Pipeline)

在回合制中，打出一张卡牌的流程如下：

### Step 1: 信号聚合 (Signal Aggregation)
收集当前所有活跃的 Buff 和 Pot Modifiers。
*   $$Global_{Mod} = \sum ActiveBuffs + \sum PotModifiers$$

### Step 2: 脉冲输入 (Base Value)
从卡牌本身获取基础数值。
*   $$Base = Card.damage$$

### Step 3: 调制与过滤 (Modulation)
将基础数值通过信号滤网。这是核心策略所在——技法牌改变了滤网的形状。
*   **Final Value** = $$Base \times (1 + Strength) \times (Multiplier_{Pot})$$
*   *例子*: [爆炒] 技法在 Pot 中放置了一个 $\times 2.0$ 的乘法器。

### Step 4: 积分与结算 (Integration)
应用最终结果。
*   扣血 / 加盾 / 施加新的 Buff。

---

## 3. 技术实现原则 (Technical Rules)

### A. 绝对回合轴 (Absolute Turn Axis)
所有 Buff 的生命周期在创建时就确定了绝对回合范围。
*   **例如**: 第 3 回合施加一个“持续 2 回合”的毒。
*   **记录**: `start_turn=3, duration=2` (即在 $t=3, 4$ 有效)。
*   **优势**: 即使增加了“时间跳跃”或“时光倒流”机制，逻辑依然稳健。

### B. 依赖层级 (Layering)
禁止同帧死循环。
1.  **Read**: 读取当前 Turn 的 Buff 状态。
2.  **Calc**: 计算伤害。
3.  **Write**: 写入 HP 变化或新 Buff。
*禁止在 Calc 阶段直接修改 Read 源。*