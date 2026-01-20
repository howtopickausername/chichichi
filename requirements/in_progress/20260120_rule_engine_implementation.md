# REQ-20250120-1: 极简 Tag 规则引擎实现

- **状态**: 🟡 进行中
- **优先级**: P0
- **日期**: 2026-01-20

---

## 1. 为什么要做 (Product Context)

### 1.1 问题现状
目前游戏中的“食材(Ingredient)”与“技法(Tech)”之间的交互逻辑（如：爆炒 + 腥味 = 移除腥味并生成香气）依然依赖硬编码的方式散落在 `mechanics.py` 或各种辅助函数中。
随着游戏内容的扩展（食材 Tags 种类 N x 技法 Tags 种类 M），交互逻辑的复杂度将呈 $N \times M$ 指数级增长，导致：
1.  **维护困难**：新增一个技法可能需要修改多处代码。
2.  **逻辑不透明**：很难直观地看到系统中目前存在哪些“化学反应”。
3.  **扩展性差**：策划想要新增“物理法则”（如：所有的肉类都按品质加攻）需要程序介入开发。

### 1.2 业务价值
1.  **解耦内容与逻辑**：将“什么 Tag 产生什么反应”从核心代码中剥离，形成独立的规则库。
2.  **内容生产效率**：支持“公式化扩展”（Formulaic Expansion），只需定义基本规则，新物品自动继承应有属性（如定义了 Carb 规则，所有碳水物品自动产费）。
3.  **可测试性**：规则逻辑可以独立于游戏主循环进行单元测试。

### 1.3 用户故事
> 作为策划，我希望定义一条“所有带【发酵】标签的食材，随着时间推移酸度增加”的规则，而不需要去修改核心战斗代码。

---

## 2. 验收标准 (Acceptance Criteria)

- [ ] **核心引擎就绪**：实现一个极简的规则引擎 `RuleEngine`，支持规则注册和执行。
- [ ] **上下文支持**：定义 `CookingContext`，能够承载当前的 Tags 集合、基础数值以及产出的 Signals。
- [ ] **规则定义能力**：支持以声明式的方式定义规则（Condition -> Action），并支持优先级（Priority）。
- [ ] **多阶段处理**：验证引擎能够处理 Tag 变异（Phase 1）和数值计算（Phase 2）两个阶段。
- [ ] **替换现有逻辑**：将至少一个现有的硬编码逻辑（如基础伤害计算）迁移到规则引擎中运行。

---

## 3. 架构设计指导 (Architecture Design Guide) by Architect

### 3.1 核心理念：Embedded DSL
不要引入庞大的第三方规则引擎（如 Drools）。我们利用 Python 原生的动态特性（Lambda, Decorators, Dataclasses）构建一个**嵌入式 DSL**。这既保留了 Python 的调试能力，又获得了规则引擎的清晰度。

### 3.2 模块划分
建议在 `src/core/` 下新建 `rules/` 模块：
- `src/core/rules/engine.py`: 引擎核心逻辑。
- `src/core/rules/context.py`: 数据载体定义。
- `src/core/rules/library.py`: 具体游戏规则的存放地（未来可拆分为多个文件）。

### 3.3 关键类设计示意

#### context.py
```python
@dataclass
class CookingContext:
    """
    上下文：承载规则执行所需的所有数据
    """
    tags: Set[str]                  # 当前锅里的标签（动态变化的）
    base_stats: Dict[str, float]    # 基础数值（只读）
    output_signals: List[dict]      # 产出的结果（只写）
    
    # 辅助方法：让规则写起来像自然语言
    def has(self, *tags) -> bool: ...
    def remove_tag(self, tag: str): ...
    def add_tag(self, tag: str): ...
```

#### engine.py
```python
@dataclass
class Rule:
    id: str
    priority: int  # 越高越早执行
    condition: Callable[[CookingContext], bool]
    action: Callable[[CookingContext], None]

class RuleEngine:
    def evaluate(self, context: CookingContext):
        # 简单线性执行，按优先级排序
        # Phase 1: Tag Mutation (Priority > 50)
        # Phase 2: Calculation (Priority <= 50)
        pass
```

### 3.4 最佳实践
1.  **Signal 兼容性**：规则引擎 **不替代** 现有的 `Signal` 系统。规则引擎的输出是 `Signal` 对象列表，这些对象随后被注入到时间轴中执行。
2.  **无状态性**：`Rule` 对象本身应该是无状态的单例，所有状态都在 `CookingContext` 中流转。
3.  **直觉优先**：在 `library.py` 中编写规则时，尽量使用辅助函数（如 `Has()`, `Effect()`），使得代码阅读起来像文档。
