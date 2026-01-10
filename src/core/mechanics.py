import copy
from dataclasses import dataclass, field
from typing import List

from core.gamedata import Ingredient, IngredientTag


# --- 1. 烹饪逻辑 (Process) ---

def process_ingredient(ingredient: Ingredient, knife: str, cook: str):
    """
    根据刀工和烹饪法，处理食材中的 Tag 列表。
    返回: (List[IngredientTag], int_duration)
    """
    processed_tags = []
    
    # 1. 确定持续时间 (刀工 - Time Domain)
    # 粗切 (Chunk) = 持久 (20s)
    # 细切 (Mince) = 爆发 (3s)
    # 使用 keywords 而不是全匹配，从 text_resource 推断
    from core.text_resource import KNIFE_ROUGH_CHOP, COOK_STIR_FRY, COOK_STEW, COOK_SALAD
    
    # 只要包含"粗切"二字即可 (兼容 KNIFE_ROUGH_CHOP = "粗切（持久）")
    duration = 20 if "粗切" in knife else 3

    # 辅助函数：决定是否保留 Tag
    def keep_tag(t: IngredientTag) -> bool:
        # 烹饪法过滤
        # 使用模糊匹配与 text_resource 保持一致
        if "爆炒" in cook: 
            # 规则：只保留正面显性。移除负面 或 隐性。
            if t.is_hidden: return False
            if t.tag.polarity < 0: return False
            return True
            
        elif "慢炖" in cook:
            # 规则：全部激活
            return True
            
        elif "凉拌" in cook:
            # 规则：只保留显性
            if t.is_hidden: return False
            return True
            
        return True # 默认

    # 遍历Tags进行处理
    for t in ingredient.tags:
        new_tag = copy.deepcopy(t)
        
        # 1. 烹饪法筛选
        if not keep_tag(new_tag):
            continue
            
        # 2. 状态变更
        new_tag.is_active = True
        
        # 3. 刀工(时域)已在 duration 体现，此处仅处理 Tag 列表
        
        processed_tags.append(new_tag)
        
    return processed_tags, duration


# --- 2. 战斗状态机 (State) ---

@dataclass
class Buff:
    name: str
    duration: int
    tag_data: object # 关联的Tag数据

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

def eat_food(state: BattleState, tags: List[IngredientTag], duration: int, source_name: str):
    """吃下食物的通用逻辑"""
    if not tags:
        state.log(f"😶 {source_name} 居然是空的！")
        return

    state.log(f"😋 摄入 [{source_name}]")
    for itag in tags:
        # 创建 Buff
        buff = Buff(name=itag.tag.name, duration=duration, tag_data=itag.tag)
        state.active_buffs.append(buff)
        state.log(f"  -> 获得: {itag.tag.name} ({duration}s)")


def next_turn(state: BattleState, pocket_food: tuple = None):
    """
    推演下一秒的战斗状态。
    pocket_food: (tags, duration) 元组，如果本回合吃了战术口袋
    """
    state.time += 1
    
    # --- 新增逻辑: 第1回合自动吃餐盒 ---
    if state.time == 1 and state.pending_lunch:
        tags, duration = state.pending_lunch
        if tags:
             eat_food(state, tags, duration, "随身餐盒 (自动)")
        state.pending_lunch = None # 吃完清空

    # --- A. 玩家操作结算 (吃战术口袋) ---
    if pocket_food:
        tags, duration = pocket_food
        eat_food(state, tags, duration, "战术口袋")

    # --- B. Buff 结算 ---
    # 计算当前属性总和
    current_defense = 0.0
    current_attack = 10 # 玩家基础攻击力
    current_dot = 0
    
    active_buffs_next = []
    current_names = []
    
    for buff in state.active_buffs:
        t = buff.tag_data
        current_names.append(t.name)
        
        # 1. 防御修正 (取最大值)
        if t.defense_mod > current_defense:
            current_defense = t.defense_mod
        
        # 2. 攻击修正 (累加)
        current_attack += t.attack_mod

        # 3. DOT 伤害 (正数扣血，负数回血)
        current_dot += t.dot_damage
        
        # 维护 Buff 时间
        buff.duration -= 1
        if buff.duration > 0:
            active_buffs_next.append(buff)
        else:
            state.log(f"效果结束: {buff.name}")
            
    state.active_buffs = active_buffs_next
    
    # 结算 DOT
    if current_dot != 0:
        if current_dot > 0:
            dmg = current_dot
            state.player_hp -= dmg
            state.log(f"受到持续伤害(毒/血): -{dmg}")
        else:
            heal = abs(current_dot)
            state.player_hp = min(state.player_max_hp, state.player_hp + heal)
            state.log(f"生命恢复: +{heal}")

    # --- C. 双方交战 (互殴) ---
    
    # 1. 玩家攻击 BOSS
    if current_attack > 0:
        state.boss_hp -= current_attack
        state.log(f"⚔️ 玩家攻击 -> BOSS: -{current_attack} (剩余HP: {state.boss_hp})")

    # --- D. Boss AI ---
    # 脚本：每 10 秒尝试核爆
    cycle_time = state.time % BOSS_CYCLE
    
    if cycle_time == BOSS_PHASE_CHARGE:
        state.boss_status = "⚠️蓄力(核爆)"
        state.log("BOSS 开始蓄力！屏幕泛红！")
    elif cycle_time == BOSS_PHASE_ATTACK:
        # 核爆结算 (大招)
        raw_damage = 99
        actual_damage = int(raw_damage * (1.0 - current_defense))
        
        state.log(f"☄️ 核爆落下！基础伤害 {raw_damage}")
        if current_defense > 0:
             state.log(f"  -> 减伤生效: -{int(current_defense*100)}%")
        
        state.player_hp -= actual_damage
        state.log(f"  -> 玩家受到伤害: {actual_damage}")
        state.boss_status = "攻击后摇"

    elif cycle_time == BOSS_PHASE_ATTACK + 1:
        state.boss_status = "发呆"
    else:
        # 非蓄力期间，BOSS 进行普攻
        if not (BOSS_PHASE_CHARGE <= cycle_time <= BOSS_PHASE_ATTACK):
             state.boss_status = "攻击"
             raw_damage = 5 # BOSS 基础平A
             
             # 普攻也会被防御减免
             actual_damage = int(raw_damage * (1.0 - current_defense))
             state.player_hp -= actual_damage
             state.log(f"👊 普攻 -> 玩家: -{actual_damage}")

    # 死亡判定
    if state.player_hp <= 0:
        state.player_hp = 0
        state.is_game_over = True
        state.log("💀 玩家倒下了...")

    return state