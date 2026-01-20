from dataclasses import dataclass, field
from typing import Callable, List, Optional
from core.rules.context import RuleContext

# 类型别名
ConditionFunc = Callable[[RuleContext], bool]
ActionFunc = Callable[[RuleContext], None]

@dataclass
class Rule:
    """
    单个规则定义
    """
    id: str
    name: str
    condition: ConditionFunc
    action: ActionFunc
    priority: int = 100  # 越小越高优先级
    description: str = ""

@dataclass
class RuleEngine:
    """
    规则引擎核心
    负责注册规则并在给定上下文中执行它们
    """
    rules: List[Rule] = field(default_factory=list)

    def register(self, rule: Rule):
        """Register a new rule"""
        self.rules.append(rule)
        # 按优先级排序 (priority 越小越靠前)
        self.rules.sort(key=lambda r: r.priority)

    def evaluate(self, context: RuleContext):
        """
        在给定 Context 下评估所有规则
        """
        for rule in self.rules:
            try:
                if rule.condition(context):
                    # rule.action might produce logs or side effects in context
                    rule.action(context)
            except Exception as e:
                # 容错：防止单个规则崩溃导致游戏挂起
                context.log(f"ERROR: Rule '{rule.name}' failed: {str(e)}")

    def clear(self):
        """Clear all rules"""
        self.rules.clear()


# --- Composable Action Helpers ---

def Sequence(actions: List[ActionFunc]) -> ActionFunc:
    """
    组合多个 Action，按顺序执行
    Usage: action=Sequence([action1, action2])
    """
    def _composed_action(ctx: RuleContext):
        for action in actions:
            action(ctx)
    return _composed_action

def ConditionalAction(condition: ConditionFunc, true_action: ActionFunc, false_action: ActionFunc = None) -> ActionFunc:
    """
    Action 内部的条件分支
    """
    def _conditional_action(ctx: RuleContext):
        if condition(ctx):
            true_action(ctx)
        elif false_action:
            false_action(ctx)
    return _conditional_action