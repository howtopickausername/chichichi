from typing import Callable, Union, List, Optional
from dataclasses import dataclass

# 信号值的类型定义
SignalValue = float
TimeFunc = Callable[[int], SignalValue]

@dataclass
class SignalTrace:
    value: float
    name: str
    children: List['SignalTrace']

    def __str__(self, level=0):
        indent = "  " * level
        res = f"{indent}- {self.name}: {self.value:.2f}\n"
        for child in self.children:
            res += child.__str__(level + 1)
        return res

class Signal:
    """
    轻量级信号类 (Lightweight Signal Wrapper)
    本质上是一个随时间变化的函数 f(t)。
    """
    def __init__(self, func: TimeFunc, name: str = "anon", parents: List['Signal'] = None):
        self.func = func
        self.name = name
        self.parents = parents or []

    def at(self, t: int) -> float:
        """获取 t 时刻的信号值"""
        return self.func(t)

    def explain(self, t: int) -> SignalTrace:
        """
        解释 t 时刻信号值的构成
        返回一个递归的 Trace 对象
        """
        val = self.at(t)
        # 如果没有父节点，说明是叶子节点（源信号）
        # 如果有父节点，说明是合成信号，递归解释
        children_traces = [p.explain(t) for p in self.parents]
        
        # 优化：过滤掉值为 0 的分支（可选，为了日志清爽）
        # children_traces = [c for c in children_traces if abs(c.value) > 0.001]
        
        return SignalTrace(value=val, name=self.name, children=children_traces)

    # --- 算子重载 (Operators) ---

    def __add__(self, other: Union['Signal', float, int]) -> 'Signal':
        """叠加算子 (+): 信号A + 信号B"""
        if isinstance(other, (int, float)):
             # 常数转为 Signal 以保持统一 Trace
             other_sig = Signal.constant(other, f"{other}")
             return Signal(
                 lambda t: self.at(t) + other, 
                 f"Sum",
                 parents=[self, other_sig]
             )
        
        return Signal(
            lambda t: self.at(t) + other.at(t), 
            f"Sum",
            parents=[self, other]
        )

    def __radd__(self, other):
        return self.__add__(other)

    def __sub__(self, other: Union['Signal', float, int]) -> 'Signal':
        """减法算子 (-)"""
        if isinstance(other, (int, float)):
             other_sig = Signal.constant(other, f"{other}")
             return Signal(
                 lambda t: self.at(t) - other, 
                 f"Sub", 
                 parents=[self, other_sig]
             )
        return Signal(
            lambda t: self.at(t) - other.at(t), 
            f"Sub", 
            parents=[self, other]
        )
    
    def __rsub__(self, other):
        if isinstance(other, (int, float)):
            other_sig = Signal.constant(other, f"{other}")
            return Signal(
                lambda t: other - self.at(t), 
                f"Sub", 
                parents=[other_sig, self]
            )
        return NotImplemented

    def __mul__(self, other: Union['Signal', float, int]) -> 'Signal':
        """调制算子 (*)"""
        if isinstance(other, (int, float)):
             other_sig = Signal.constant(other, f"{other}")
             return Signal(
                 lambda t: self.at(t) * other, 
                 f"Modulate", 
                 parents=[self, other_sig]
             )
        return Signal(
            lambda t: self.at(t) * other.at(t), 
            f"Modulate", 
            parents=[self, other]
        )

    def __rmul__(self, other):
        return self.__mul__(other)
    
    # --- 常用工厂方法 ---
    
    @staticmethod
    def zero() -> 'Signal':
        return Signal(lambda t: 0.0, "Zero")

    @staticmethod
    def constant(value: float, name:str=None) -> 'Signal':
        return Signal(lambda t: value, name if name else f"Const({value})")
    
    @staticmethod
    def pulse(at_time: int, value: float, name="pulse") -> 'Signal':
        return Signal(lambda t: value if t == at_time else 0.0, name)

    @staticmethod
    def rect(start: int, duration: int, value: float, name="rect") -> 'Signal':
        end_time = start + duration
        return Signal(lambda t: value if start <= t < end_time else 0.0, name)

    @staticmethod
    def step(start: int, value: float, name="step") -> 'Signal':
        """
        阶跃信号 (Step Function):
        f(t) = value if t >= start else 0.0
        用于构建存量 (Stock) 属性，如 HP、积累的毒素层数。
        """
        return Signal(lambda t: value if t >= start else 0.0, name)
        
    @staticmethod
    def decay(start: int, initial_value: float, decay_rate: float, threshold: float = 0.1, name="decay") -> 'Signal':
        """
        创建一个指数衰减信号
        :param decay_rate: 衰减率 (0 < r < 1)，例如 0.8 表示每秒剩 80%
        :param threshold: 截断阈值，低于此绝对值时归零
        """
        def _func(t: int) -> float:
            if t < start: return 0.0
            # v = v0 * r^dt
            val = initial_value * (decay_rate ** (t - start))
            if abs(val) < threshold: return 0.0
            return val

        return Signal(_func, name)

    # --- 高级变换算子 (Transformations) ---

    def delay(self, offset: int) -> 'Signal':
        """
        延迟算子: 将信号向右平移 offset 秒
        f_new(t) = f_old(t - offset)
        """
        return Signal(
            lambda t: self.at(t - offset), 
            f"Delay({self.name}, {offset})",
            parents=[self]
        )

    def gt(self, threshold: float) -> 'Signal':
        """
        大于门控 (Greater Than Gate):
        f(t) = 1.0 if self.at(t) > threshold else 0.0
        常用于与其他信号相乘来实现条件触发
        """
        # 为了 Trace 好看，把 threshold 也当作一个常数信号
        th_sig = Signal.constant(threshold)
        return Signal(
            lambda t: 1.0 if self.at(t) > threshold else 0.0,
            f"({self.name} > {threshold})",
            parents=[self, th_sig]
        )

    def lt(self, threshold: float) -> 'Signal':
        """小于门控 (Less Than Gate)"""
        th_sig = Signal.constant(threshold)
        return Signal(
            lambda t: 1.0 if self.at(t) < threshold else 0.0,
            f"({self.name} < {threshold})",
            parents=[self, th_sig]
        )