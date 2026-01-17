import copy
from dataclasses import dataclass, field
from typing import List, Optional

from core.gamedata import Ingredient, IngredientTag, KnifeTech, CookTech
from core.signals import Signal


@dataclass
class CookingLog:
    """烹饪过程日志"""
    source_tag: Optional[IngredientTag] # 原Tag (None表示新增)
    result_tag: Optional[IngredientTag] # 结果Tag (None表示被移除)
    action: str  # "removed" | "kept" | "added" | "transformed"
    reason: str  # "过滤: 不符合显性" 等


# --- 1. 烹饪逻辑 (Process) ---

def process_ingredient(ingredient: Ingredient, knife_tech: KnifeTech, cook_tech: CookTech):
    """
    根据刀工和烹饪法，处理食材中的 Tag 列表。
    :param knife_tech: 刀工技术对象 (struct)
    :param cook_tech: 烹饪技术对象 (struct)
    :return: (List[IngredientTag], int_duration, List[CookingLog])
    """
    processed_tags = []
    logs: List[CookingLog] = []
    
    # 2. 获取属性 (Properties)
    duration = knife_tech.duration

    # 3. 辅助函数：根据策略过滤 Tag
    def check_tag_survival(t: IngredientTag) -> tuple[bool, str]:
        """检查 Tag 是否保留，返回 (是否保留, 原因)"""
        mode = cook_tech.strategy
        
        if mode == "PURE":
            # 爆炒：只保留正面显性。移除负面 或 隐性。
            if t.is_hidden: 
                return False, "隐性特性被过滤"
            if t.tag.polarity < 0: 
                return False, "高温烧毁了负面杂质"
            return True, "保留精华"
            
        elif mode == "ALL":
            # 慢炖：全部激活
            return True, "完整释放"
            
        elif mode == "VISIBLE":
            # 凉拌：只保留显性
            if t.is_hidden: 
                return False, "未激活隐性特性"
            return True, "保留"
            
        return True, "默认保留" 

    # 4. 遍历并处理
    for t in ingredient.tags:
        # 深拷贝以隔离
        current_tag = copy.deepcopy(t)
        
        # A. 过滤阶段 (CookTech Effect)
        is_kept, reason = check_tag_survival(current_tag)
        
        if not is_kept:
            logs.append(CookingLog(
                source_tag=t,
                result_tag=None,
                action="removed",
                reason=reason
            ))
            continue
            
        # B. 转化/修改阶段 (目前仅简单激活)
        # 真正复杂的逻辑可能在这里发生，比如 刀工把 Tag A 变成了 Tag B
        # 目前逻辑比较简单：
        
        actions = []
        if current_tag.is_hidden:
            current_tag.is_active = True
            # 如果是慢炖，隐性被激活
            if cook_tech.strategy == "ALL":
                actions.append("被慢炖激活")
                logs.append(CookingLog(
                    source_tag=t,
                    result_tag=current_tag,
                    action="transformed", # 从隐性不可用到可用
                    reason="长时间烹饪激活了潜能"
                ))
            else:
                 # 虽然逻辑上 active=True 但可能并未被认为是 transform，
                 # 暂时视作 kept
                 logs.append(CookingLog(
                    source_tag=t,
                    result_tag=current_tag,
                    action="kept",
                    reason="保留"
                ))
        else:
             logs.append(CookingLog(
                source_tag=t,
                result_tag=current_tag,
                action="kept",
                reason="保留"
            ))

        processed_tags.append(current_tag)
        
    # TODO: 未来可以在这里添加 "Added" 逻辑，例如刀工增加新的 Tag
        
    return processed_tags, duration, logs


# --- 2. 战斗状态机 (State) ---

@dataclass
class Buff:
    name: str
    tag_data: object # 关联的Tag数据
    
    # [Signal System] 绝对时间轴支持
    start_time: int   # Buff 生效的绝对时刻
    duration: int     # 总持续时间
    
    @property
    def end_time(self):
        return self.start_time + self.duration
    
    def get_remaining(self, current_time: int) -> int:
        return max(0, self.end_time - current_time)

    # 为了兼容旧 UI 代码 (battle.py 可能会读取 b.duration 显示剩余时间)
    # 我们暂时不修改 duration 字段的含义(仍为总时长)，但 UI 可能需要更新以显示剩余时间
    # 这里不做额外 hack，依靠 UI 读取 duration 属性。
    
    # --- 信号生成器 ---
    
    def get_defense_signal(self) -> Signal:
        """生成防御信号分量"""
        val = self.tag_data.defense_mod
        if val <= 0: return Signal.zero()
        # 矩形波：在 [start, end) 区间内生效
        return Signal.rect(self.start_time, self.duration, val, f"{self.name}(Def)")

    def get_attack_signal(self) -> Signal:
        """生成攻击信号分量"""
        val = self.tag_data.attack_mod
        if val == 0: return Signal.zero()
        return Signal.rect(self.start_time, self.duration, val, f"{self.name}(Atk)")
        
    def get_dot_signal(self) -> Signal:
        """生成 DoT 信号分量 (正数=扣血, 负数=回血)"""
        val = self.tag_data.dot_damage
        if val == 0: return Signal.zero()
        return Signal.rect(self.start_time, self.duration, val, f"{self.name}(DoT)")

@dataclass
class BattleState:
    time: int = 0
    player_hp: int = 100
    player_max_hp: int = 100
    boss_hp: int = 200
    boss_status: str = "发呆" # 发呆, 蓄力, 攻击
    boss_charge_timer: int = 0
    
    active_buffs: List[Buff] = field(default_factory=list)
    logs: List[str] = field(default_factory=list)
    
    # 新增字段：待食用的餐盒 (tags, duration)
    pending_lunch: tuple = None
    
    is_game_over: bool = False
    
    def log(self, msg):
        self.logs.append(f"[{self.time}s] {msg}")

    def clone(self):
        """创建当前状态的深拷贝，用于存档"""
        return copy.deepcopy(self)

# --- Boss AI 配置 ---
BOSS_CYCLE = 20
BOSS_PHASE_CHARGE = 5
BOSS_PHASE_ATTACK = 8

def get_boss_intent(t: int) -> str:
    """获取指定时间点的 BOSS 意图"""
    cycle_t = t % BOSS_CYCLE
    if cycle_t == BOSS_PHASE_CHARGE:
        return "⚠️蓄力"
    elif cycle_t == BOSS_PHASE_CHARGE + 1 or cycle_t == BOSS_PHASE_CHARGE + 2:
        return "⚠️.."
    elif cycle_t == BOSS_PHASE_ATTACK:
        return "💥核爆"
    else:
        return "💤"

# --- 3. 战斗逻辑 (Logic) ---

def _eat_food(state: BattleState, tags: List[IngredientTag], duration: int, source_name: str, current_time: int):
    """
    [Internal] 吃下食物的处理逻辑
    包含：产生日志、实例化 Buff 并标记绝对时间
    """
    if not tags:
        state.log(f"😶 {source_name} 居然是空的！")
        return

    state.log(f"😋 摄入 [{source_name}]")
    for itag in tags:
        # Timestamping: 立即锁定 Buff 的绝对生命周期
        buff = Buff(
            name=itag.tag.name, 
            tag_data=itag.tag,
            start_time=current_time,
            duration=duration
        )
        state.active_buffs.append(buff)
        state.log(f"  -> 获得: {itag.tag.name} ({duration}s)")


def next_turn(state: BattleState, pocket_food: tuple = None):
    """
    推演下一秒的战斗状态 (Signal Architecture)
    Pipeline: Input -> Aggregation -> Resolution -> Integration
    """
    # 0. 推进时间 (Time travels forward)
    state.time += 1
    t = state.time
    
    # --- Step 0: 事件输入 (Input / Impulse) ---
    
    # 0.1 自动午餐 (Delayed Action triggered at t=1)
    if state.time == 1 and state.pending_lunch:
        tags, duration = state.pending_lunch
        if tags:
             _eat_food(state, tags, duration, "随身餐盒 (自动)", t)
        state.pending_lunch = None

    # 0.2 玩家战术口袋 (Player Action Impulse)
    if pocket_food:
        tags, duration = pocket_food
        _eat_food(state, tags, duration, "战术口袋", t)

    # --- Step 1: 信号聚合 (Aggregation) ---
    # 计算 Layer 1 & 2 信号值 (Defense, Attack, DoT)
    
    # 1.1 维护 Buff 列表 (清理已完全过期的)
    # 虽然 Signal 算子支持过期求值，但清理列表可优化性能和 UI 显示
    state.active_buffs = [b for b in state.active_buffs if t < b.end_time]
    
    # 1.2 构建全局信号 (Signal Composition)
    # 基础属性
    sig_defense = Signal.constant(0.0, "BaseDef")
    sig_attack = Signal.constant(10.0, "BaseAtk")
    sig_dot = Signal.zero()
    
    # 遍历 Buffs 叠加信号
    # Defense, Attack, DoT 全部采用 SUM 逻辑
    for buff in state.active_buffs:
        sig_defense = sig_defense + buff.get_defense_signal()
        sig_attack = sig_attack + buff.get_attack_signal()
        sig_dot = sig_dot + buff.get_dot_signal()
    
    # 1.3 采样 (Evaluation at t)
    # 获取这一秒的瞬时状态值
    val_defense = sig_defense.at(t)
    val_attack = sig_attack.at(t)
    val_dot = sig_dot.at(t)
    
    # --- Step 2: 结算 (Resolution) ---
    # 计算 Impulse 对 State 的影响
    
    # 2.1 Boss AI Impulse
    boss_cycle = t % BOSS_CYCLE
    damage_impulse = 0
    boss_log_prefix = ""

    if boss_cycle == BOSS_PHASE_ATTACK:
        damage_impulse = 99
        state.boss_status = "攻击后摇"
        boss_log_prefix = f"☄️ 核爆落下！基础伤害 {damage_impulse}"
    elif BOSS_PHASE_CHARGE <= boss_cycle < BOSS_PHASE_ATTACK:
        state.boss_status = "⚠️蓄力(核爆)"
        state.log("BOSS 开始蓄力！屏幕泛红！")
    elif boss_cycle == BOSS_PHASE_ATTACK + 1:
        state.boss_status = "发呆"
    else:
        # 普攻
        if not (BOSS_PHASE_CHARGE <= boss_cycle <= BOSS_PHASE_ATTACK):
             state.boss_status = "攻击"
             damage_impulse = 5
             boss_log_prefix = f"👊 普攻 -> 玩家"

    # 2.2 伤害调制 (Modulation)
    # FinalDamage = Impulse * (1 - DefenseSignal)
    final_damage = 0
    if damage_impulse > 0:
        # New Formula: Defense Factor = Def / (100 + Def)
        safe_defense = max(0.0, val_defense)
        defense_factor = safe_defense / (100.0 + safe_defense)
        
        final_damage = int(damage_impulse * (1.0 - defense_factor))
        
        # 详细日志
        log_msg = f"{boss_log_prefix}"
        if defense_factor > 0.01:
            log_msg += f" (Def:{int(safe_defense)} -> 减伤 {int(defense_factor*100)}%)"
            # TODO: 如果需要，可以调用 sig_defense.explain(t) 打印防御来源
        log_msg += f" -> -{final_damage} HP"
        state.log(log_msg)

    # 2.3 玩家攻击 Impulse
    if val_attack > 0:
        actual_atk = int(val_attack)
        state.boss_hp -= actual_atk
        state.log(f"⚔️ 玩家攻击 -> BOSS: -{actual_atk} (剩余HP: {state.boss_hp})")


    # --- Step 3: 积分与更新 (Integration) ---
    # Update Stocks (HP)
    
    # 3.1 应用伤害
    state.player_hp -= final_damage
    
    # 3.2 应用 DoT (Net Flow)
    if val_dot != 0:
        flow = int(val_dot)
        if flow > 0:
            state.player_hp -= flow
            state.log(f"受到持续伤害: -{flow}")
        else:
            heal = abs(flow)
            state.player_hp = min(state.player_max_hp, state.player_hp + heal)
            state.log(f"生命恢复: +{heal}")

    # 3.3 死亡判定
    if state.player_hp <= 0:
        state.player_hp = 0
        state.is_game_over = True
        state.log("💀 玩家倒下了...")

    return state