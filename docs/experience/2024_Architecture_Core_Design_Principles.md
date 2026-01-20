# 核心战斗逻辑设计原则与经验 (Core Combat Architecture Principles)

- **日期**: 2024-05-20 (提取自原 Core 技术文档)
- **领域**: Game Design, Architecture, Signal Processing
- **关键字**: `Cooking as Combat`, `Pot Mechanism`, `Signal Architecture`, `Tag System`

---

## 1. 核心设计哲学 (Core Philosophy)

### 1.1 "烹饪即战斗" (Cooking as Combat)
我们在设计初期面临的核心问题是：**如何让卡牌战斗体现出“烹饪”的特色，而非仅仅是换皮的“攻击/防御”？**

-   **Failed Idea**: 简单的名词替换（例如把“火球术”改名叫“炒菜”）。这无法带来机制上的新鲜感。
-   **Solution**: **机制隐喻映射**。
    *   **食材 (Ingredients) = 弹药 (Ammo)**: 它们是效果的载体（主语）。
    *   **技法 (Tech/Process) = 枪膛/加工 (Process)**: 它们是对效果的修饰（动词）。
    *   **体验目标**: 玩家不应感到自己是在“扔出”一张牌，而是在**组装**一道菜。

### 1.2 "蓄力->释放"模型 (The Pot Buffer)
为了模拟烹饪过程（准备食材 -> 下锅加工 -> 长期熬煮 -> 出锅），我们引入了 **锅 (The Pot)** 作为战斗的核心缓冲区。

-   **机制**:
    -   **Tech Cards** (技法) 不直接造成伤害，而是向 Pot 中添加 `Modifiers`。
    -   **Ingredient Cards** (食材) 只有在打出时，才会通过 Pot 中的 Modifiers 进行计算，最终结算效果。
-   **Why it works**: 
    -   创造了“Combo”的期待感。玩家必须先铺垫（切、炒、煮），最后打出关键食材（肉）才能获得巨大收益。
    -   这解决了传统卡牌游戏（如 Slay the Spire）中单卡即时反馈导致的“缺乏过程感”问题。

---

## 2. 信号处理架构 (Signal Processing Architecture)

### 2.1 为什么放弃静态属性？
传统 RPG 使用静态数值（HP = 100, Atk = 10）。但在本游戏中，所有的效果都是**随时间变化的 (Time-Variant)**。
-   *毒药* 是随时间衰减的。
-   *再生* 是持续一段时间的矩形波。
-   *爆发* 是延迟触发的脉冲。

### 2.2 信号系统 ($f(t)$)
我们将战斗属性建模为**信号 (Signals)**。
-   **公式**: $Attribute(t) = \sum Effects(t)$
-   **实现**: 使用 `Signal` 类来组合不同的波形（Step, Decay, Pulse, Rect）。
-   **优势**: 
    -   极大的扩展性。不仅能处理简单的“+5 攻击”，还能轻松实现“每回合增加 10% 攻击，持续 3 回合后归零”这种复杂逻辑。
    -   统一了 Buff/Debuff 的处理逻辑，它们本质上只是不同的波形叠加。

---

## 3. 标签与修饰符系统 (Tag & Modifier System)

### 3.1 隐性标签 (Hidden Tags)
**经验**: 初期的设计中，所有食材特性都是显性的。这导致强力食材（如带有“即死”效果的食材）必须设计得非常昂贵，或者带有巨大的负面效果。

**改进**: 引入 **Hidden Tags**。
-   **机制**: 某些 Tag 默认是锁定的（失效的）。
-   **Key**: 只有配合特定的 **Tech Modifiers**（如 [慢炖]），才能激活这些 Tag。
-   **收益**: 增加了策略深度。玩家需要在“安全的平庸菜式”和“高风险高回报的特定烹尸组合”之间做选择。

### 3.2 修饰符即算子 (Modifiers as Operators)
修饰符不应局限于数值乘数（x2 Damage）。
-   **Filter (过滤器)**: 移除负面 Tag (如 [爆炒] 去除腥味/毒性)。
-   **Activator (激活器)**: 激活隐性 Tag。
-   **Mutation (变异)**: 改变费用规则或其他元规则。

---

## 4. 总结

在此架构下，战斗系统的扩展不再依赖于硬编码特定卡牌，而是：
1.  定义新的 **Signal Shape** (数学模型)。
2.  定义新的 **Tag Logic** (语义模型)。
3.  组合出无数种 **Card**。

这保证了核心逻辑的纯粹性 (`src/core` 不依赖任何 UI)，使得自动化测试和平衡性调整成为可能。
