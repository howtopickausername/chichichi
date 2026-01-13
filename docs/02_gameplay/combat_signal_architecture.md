---
title: 战斗系统架构设计：信号系统
date: 2026-01-XX
status: Draft
---

# 战斗系统架构设计：信号系统 (Signal System Architecture)

本文档描述了《锅不能停》战斗系统的核心架构重构方案。我们将引入**信号处理 (Signal Processing)** 与**控制论 (Cybernetics)** 的概念，将传统的流水账式战斗逻辑转变为基于 **信号(Signal)** 与 **算子(Operator)** 的响应式系统。

## 1. 核心理念

我们将战斗中的数值属性分为两类信号，以此解耦“持续性状态”与“瞬时性交互”。

### A. 状态信号 (State Signals) - The Continuous $f(t)$
*   **定义**: 描述实体或环境在任何时刻都具有的、连续变化的属性。
*   **本质**: **存量 (Stock)**。它们是历史的积分或当前环境的叠加。
*   **特征**: 在任意时间 $t$ 都有定义 $Value = S(t)$。
*   **示例**:
    *   **防御力信号 $Defense(t)$**: 当前时刻的伤害减免系数。由装备、Buff、Tag共同决定。
    *   **攻击力信号 $Attack(t)$**: 当前时刻的攻击强度。
    *   **环境信号 $Environment(t)$**: 如温度、光照等周期性或持续性变化。

### B. 事件信号 (Event Signals) - The Impulse $\delta(t)$
*   **定义**: 描述在特定时间点发生的、离散的动作或事件。
*   **本质**: **流量 (Flow)**。它们是改变系统的动力。
*   **特征**: 仅在特定时间点 $t$ 存在，表现为脉冲。
*   **示例**:
    *   **伤害脉冲 $Damage(t)$**: Boss的一次攻击。
    *   **治疗脉冲 $Heal(t)$**: 吃下食物瞬间的回血。
    *   **动作指令 $Action(t)$**: 玩家使用了“战术口袋”。

---

## 2. 技术选型：轻量级自定义信号 (Lightweight Custom Signals)

为了适应 Streamlit 框架的特殊性，我们**不使用** RxPY 等通用响应式库，而是采用**完全自定义的轻量级实现**。

### 决策依据
1.  **序列化陷阱 (The Serialization Trap)**:
    *   Streamlit 依赖 `pickle` 对 `st.session_state` 进行序列化以保持会话。
    *   RxPY 的 `Observable` 对象包含复杂的闭包、锁和内部状态，极难序列化，会导致无法存档或撤回。
2.  **离散步进机制**:
    *   游戏推进是基于“回合/秒”的离散步进，而非实时异步流。
    *   简单的函数求值 $f(t)$ 比复杂的观察者模式 (Observer Pattern) 更直观且易于调试。

### 核心类设计 (Python 伪代码)

```python
class Signal:
    """
    基础信号类，封装一个随时间变化的函数 f(t)。
    """
    def __init__(self, func: Callable[[int], float]):
        self.func = func

    def at(self, t: int) -> float:
        """获取 t 时刻的信号值"""
        return self.func(t)

    # --- 算子重载 (Operators) ---
    
    def __add__(self, other):
        """叠加算子: 信号A + 信号B"""
        # 用于计算总攻击力、总DoT等
        return Signal(lambda t: self.at(t) + other.at(t))

    def __mul__(self, other):
        """调制算子: 信号A * 信号B (或常数)"""
        # 用于计算 基础伤害 * 防御系数
        return Signal(lambda t: self.at(t) * other.at(t))
```

---

## 3. 信号处理管线 (The Processing Pipeline)

战斗逻辑 (`next_turn`) 将被重构为标准的信号处理流程：

### Step 1: 信号聚合 (Signal Aggregation)
遍历当前所有活跃的 Buff 和 Tag，构建出本回合的**全局状态信号**。
*   $$Defense_{Global}(t) = \sum Buff_i.Defense(t)$$
*   $$DoT_{Global}(t) = \sum Buff_i.DoT(t)$$

### Step 2: 脉冲输入 (Impulse Injection)
收集本回合发生的所有事件脉冲。
*   玩家动作 -> 生成 $$Heal_{Impulse}$$ 或 添加新的 Buff。
*   Boss AI -> 生成 $$Attack_{Impulse}$$ (如核爆 99 伤害)。

### Step 3: 调制与过滤 (Modulation & Filtering)
将输入脉冲通过状态信号的“滤网”。
*   **防御机制**: $$Damage_{Final} = Attack_{Impulse} \times (1 - Defense_{Global}.at(t))$$
*   **增伤机制**: $$Attack_{Final} = Player_{Base} \times Amplify_{Signal}.at(t)$$

### Step 4: 积分与状态更新 (Integration)
将处理后的流量应用到存量上。
*   $$HP_{Current} = HP_{Previous} - Damage_{Final} + Heal_{Final} - DoT_{Global}.at(t)$$

---

## 4. 未来扩展性 (Skill Design via Operators)

该架构允许我们通过组合算子设计复杂技能：

*   **延迟结算**: 创建一个带有时间偏移的信号 $$S(t) = S_{origin}(t - \Delta t)$$。
*   **条件触发**: 使用 $$Step$$ 函数或 $$Clip$$ 算子。
*   **环境共鸣**: 技能效果挂钩环境信号 $$Damage = Base + Environment.Temperature(t) \times 0.5$$。

---

## 5. 安全机制：防止信号循环 (Cycle Prevention)

“信号触发信号”（例如：受伤触发反击，反击又导致受伤）可能引发无限递归或死循环。本架构通过以下原则严格禁止同一时间步内的因果闭环。

### A. 依赖层级原则 (DAG Layering) - 禁止同帧循环
同一时间步内的计算必须遵循单向依赖，禁止反向访问或同层互锁。

| 层级 | 内容 | 说明 | 允许依赖 |
| :--- | :--- | :--- | :--- |
| **L1: 基础层 (Base)** | 基础属性, 时间 $t$ | 静态数据 | None |
| **L2: 状态层 (State)** | Buffs, 环境信号 | $f(t)$ 函数求值 | L1 |
| **L3: 结算层 (Resolution)** | 伤害计算, 最终修正 | 结合输入脉冲与状态 | L1, L2 |
| **L4: 写入层 (Write)** | 更新 HP, 移除 Buff | 修改数据库 | L3 (只读) |

**规则**: L3 层在计算最终伤害时，只能读取 L2 的状态，绝不能在此时修改 L2 的状态。

### B. 延迟反馈原则 (Delayed Feedback) - 强制下一帧
如果逻辑要求“输出影响输入”（反馈回路），必须强制引入**至少 1 Tick 的时间延迟**。

*   **错误 (死循环)**: `OnDamage()` -> 立即调用 `Attack()` -> 立即触发 `OnDamage()` ...
*   **正确 (异步)**: `OnDamage()` -> **Schedule Event for Next Tick ($t+1$)** -> 本回合结束。 -> 下一帧处理新事件。

**实施**:
任何由 Trigger 产生的新信号或状态变更，必须添加到 `pending_events` 或 `new_buffs` 列表，并在**下一帧 (Next Tick)** 或步骤的最后统一生效，绝不当场生效。

---

## 6. 时间模型：绝对时间轴 (Absolute Time Axis)

本系统采用**全局绝对时间** $t$ (tick/second) 作为所有信号的自变量。

### A. 写入时确定 (Timestamping at Write)
当产生一个持续性状态（如 Buff）时，必须立即根据当前时钟计算其在时间轴上的绝对区间。
*   **Player Action**: 发生在 $t_{now}$。
*   **Buff Creation**: 立即锁定生命周期 $Start = t_{now}$, $End = t_{now} + Duration$。
*   **Signal**: 生成的函数 $f(t)$ 是定义在 $[Start, End)$ 区间上的矩形波，而非依赖“剩余回合数”。

### B. 无状态求值 (Stateless Evaluation)
由于信号定义在绝对时间轴上，信号求值过程 $Value = Signal.at(t)$ 是**纯函数**。
*   不需要在每回合手动执行 `buff.remains -= 1`。
*   过期的 Buff 仅仅是在当前 $t$ 下返回 $0$ 的信号，不会引发逻辑错误。