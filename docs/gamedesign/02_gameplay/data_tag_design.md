---
title: Tag与技能数据结构设计
date: 2026-01-XX
status: Draft
---

# Tag与技能数据结构设计 (Tag Data Design)

## 1. 背景与现状
目前的信号系统支持丰富的时间算子（衰减、延迟、脉冲），但数据层 (`gamedata.py`) 的 `IngredientTag` 仍然是简单的数值定义。

```python
# 现状 (Legacy)
class IngredientTag:
    defense_mod: float = 0.0 # 只能表达 "一直增加 10 防御" (Rect)
    attack_mod: float = 0.0
```

这导致信号系统的能力被闲置，目前所有 Buff 无论特性如何，底层都只能生成单调的矩形波 `Signal.rect`。为了实现“麻辣（渐弱）”、“回甘（延迟）”等机制，我们需要升级数据定义。

## 2. 设计目标
我们需要一种**声明式 (Declarative)** 的数据结构，能够描述：
*   **形态 (Shape)**: 是持续生效？瞬间生效？还是指数衰减？
*   **时机 (Timing)**: 立即？延迟？周期性？
*   **参数 (Params)**: 衰减率、周期频率等。

## 3. 核心数据结构重构方案

### A. 引入 `EffectPayload`
不再直接存储 `float`，而是存储一个配置对象（或字典）。

```python
from dataclasses import dataclass

@dataclass
class EffectPayload:
    value: float            # 基础数值 (强度)
    shape: str = "RECT"     # 波形类型: RECT, PULSE, DECAY
    
    # 时序参数
    duration: int = 0       # 持续时间 (0 = 瞬时/单次 for Pulse)
    delay: int = 0          # 延迟生效秒数 (Offset)
    
    # 形态参数
    decay_rate: float = 1.0 # 衰减率 (For DECAY, 0 < r < 1)
```

### B. Tag 定义示例

#### 1. "麻辣" (Spicy) - 衰减攻击 Buff
*概念*: 吃下去第一口最辣，后面慢慢没味。
*映射*:
```python
EffectPayload(
    value=15.0,         # 初始攻击力 +15
    shape="DECAY",
    duration=5,         # 持续 5 秒
    decay_rate=0.7      # 每秒衰减 30%
)
# 生成 Signal: Signal.decay(start, 15, 0.7).rect(duration=5)
```

#### 2. "回甘" (Sweet Aftertaste) - 延迟回血
*概念*: 吃下去没反应，第 3 秒后突然回复 20 血。
*映射*:
```python
EffectPayload(
    value=-20.0,        # 负数代表回血 (DoT逻辑)
    shape="PULSE",
    delay=3             # 延迟 3 秒
)
# 生成 Signal: Signal.pulse(at=start).delay(3)
```

#### 3. "铁壳" (Iron Shell) - 短暂无敌
*概念*: 1秒内防御 100%。
*映射*:
```python
EffectPayload(
    value=1.0,          # 100% 防御
    shape="RECT",
    duration=1
)
```

## 4. 与 Mechanics 的对接 (Factory Pattern)

`Buff` 类将充当**信号工厂**。原有的 `get_defense_signal` 方法将根据 Payload 动态构建信号链。

```python
# 伪代码：未来的 Buff.get_signal 实现
def get_signal(self, payload: EffectPayload) -> Signal:
    t0 = self.start_time
    
    # 1. 基础波形生成
    if payload.shape == "RECT":
        # 矩形：[0, d)
        base = Signal.rect(t0, payload.duration, payload.value)
    elif payload.shape == "PULSE":
        # 脉冲：at t0
        base = Signal.pulse(t0, payload.value)
    elif payload.shape == "DECAY":
        # 衰减：from t0
        base = Signal.decay(t0, payload.value, payload.decay_rate)
        
    # 2. 应用修饰符 (Modifiers)
    
    # 延迟 (Delay)
    if payload.delay > 0:
        base = base.delay(payload.delay)
    
    # 截断 (Duration for non-rect)
    # 如果是 Decay，通常需要配合 Rect 截断防止无限拖尾
    if payload.shape == "DECAY" and payload.duration > 0:
        mask = Signal.rect(t0 + payload.delay, payload.duration, 1.0)
        base = base * mask

    return base
```

## 5. 实施路线图

1.  **Phase 1: 数据类定义**
    *   在 `gamedata.py` 中定义 `EffectPayload`。
    *   重构 `IngredientTag`，将 flat fields (`defense_mod`) 替换为 `defense: EffectPayload`。
2.  **Phase 2: 适配器模式**
    *   修改 `gamedata.py` 中的现有数据，暂时用 Helper 函数保持向后兼容（例如 `def simple_rect(val)`）。
3.  **Phase 3: 逻辑升级**
    *   升级 `mechanics.py` 中的 `Buff` 类，实现上述工厂逻辑。
