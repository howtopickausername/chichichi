# ... existing code ...
from dataclasses import dataclass, field
from typing import Set, Dict, Any, List, Optional

@dataclass
class RuleContext:
    """
    规则执行上下文 (Context Container)
    包含当前环境的所有状态：时间、Tags、数值属性、生效的 Payloads
    """
    time: int = 0
    tags: Set[str] = field(default_factory=set)
    data: Dict[str, Any] = field(default_factory=dict)
    payloads: List[Any] = field(default_factory=list)
    logs: List[str] = field(default_factory=list)

    # --- Fluent API Helper Methods ---

    def has(self, tag: str) -> bool:
        """Check if a tag exists in the context"""
        return tag in self.tags

    def add_tag(self, tag: str):
        """Add a tag dynamically"""
        self.tags.add(tag)
        # log is optional, kept simple for now

    def remove_tag(self, tag: str):
        """Remove a tag"""
        if tag in self.tags:
            self.tags.remove(tag)

    def get(self, key: str, default: Any = 0) -> Any:
        """Get a numerical or object value from data"""
        return self.data.get(key, default)

    def set(self, key: str, value: Any):
        """Set a value in data"""
        self.data[key] = value

    def modify(self, key: str, delta: int):
        """Modify a numerical value (assuming int)"""
        if key not in self.data:
            self.data[key] = 0
        self.data[key] += delta

    def add_payload(self, payload: Any):
        """Inject a payload (side effect)"""
        self.payloads.append(payload)

    def log(self, message: str):
        """Record a log message"""
        self.logs.append(message)
