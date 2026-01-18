import copy
import random
from dataclasses import dataclass, field
from typing import List

from core.cards import Card, IngredientCard, TechCard, ActionCard, CardType, EffectPayload, EffectShape, EffectType, TechModifier, Tag
from core.signals import Signal


# --- 1. 状态定义 (State Definitions) ---

@dataclass
class ActiveBuff:
    """运行时 Buff 实例"""
    name: str  # 显示名称
    payload: EffectPayload

    start_turn: int  # 开始回合
    duration: int  # 持续回合数

    @property
    def end_turn(self):
        return self.start_turn + self.duration

    def get_signal(self, current_turn: int) -> Signal:
        """根据 Payload 构建 Signal"""
        p = self.payload
        val = p.value

        # 1. Shape 处理
        if p.shape == EffectShape.RECT:
            # 矩形持续
            return Signal.rect(self.start_turn, self.duration, val, self.name)
        elif p.shape == EffectShape.DECAY:
            # 衰减模型
            return Signal.decay(self.start_turn, val, p.decay_rate, threshold=0.1, name=self.name)
        elif p.shape == EffectShape.PULSE:
            # 脉冲模型 (通常 Buff 不会是 Pulse，除非是延迟生效的一次性效果)
            # Pulse 往往在 delay 后生效
            trigger_turn = self.start_turn + p.delay
            return Signal.pulse(trigger_turn, val, self.name)

        return Signal.zero()


@dataclass
class BattleState:
    """
    回合制战斗状态机 (全信号化 HP 版本)
    """
    turn: int = 1

    # --- 资源 ---
    # [Signal Refactor] HP 是一个信号树
    player_max_hp: int = 100
    _hp_signal: Signal = field(default_factory=lambda: Signal.constant(100, "MaxHP"))

    player_block: int = 0
    energy: int = 3
    max_energy: int = 3

    # --- 套牌 ---
    draw_pile: List[Card] = field(default_factory=list)
    hand: List[Card] = field(default_factory=list)
    discard_pile: List[Card] = field(default_factory=list)
    exhaust_pile: List[Card] = field(default_factory=list)

    # --- 烹饪锅 (Modifiers) ---
    pot_modifiers: List[TechModifier] = field(default_factory=list)

    # --- 持续状态 (Buffs) ---
    active_buffs: List[ActiveBuff] = field(default_factory=list)

    # --- Boss ---
    boss_hp: int = 200
    boss_max_hp: int = 200
    boss_intent: str = ""
    boss_next_damage: int = 0

    # --- 系统 ---
    logs: List[str] = field(default_factory=list)
    is_game_over: bool = False
    is_win: bool = False

    @property
    def player_hp(self) -> int:
        """获取当前回合的 HP 值"""
        # 采样信号
        val = self._hp_signal.at(self.turn)
        return int(val)

    def mod_hp(self, delta: int, source: str):
        """修改 HP (通过 Step 信号叠加)"""
        if delta == 0: return

        # Step: t >= current_turn -> value
        change_sig = Signal.step(self.turn, float(delta), f"HP_Change({source})")
        self._hp_signal = self._hp_signal + change_sig

    def log(self, msg):
        self.logs.append(f"[T{self.turn}] {msg}")

    def clone(self):
        return copy.deepcopy(self)


# --- 2. 核心逻辑 (Mechanics) ---

@dataclass
class EffectPreview:
    """食材卡效果预览模型"""
    final_damage: int
    final_block: int
    final_cost: int
    active_tags: List[Tag]
    suppressed_tags: List[Tag] = field(default_factory=list)  # 新增：被环境移除的 Tags
    # 可扩充：modifiers_applied 等


def preview_card_effect(state: BattleState, card: IngredientCard) -> EffectPreview:
    """
    预览食材卡在当前 Pot 环境下的最终效果
    """
    # 1. 计算消耗
    final_cost = get_card_final_cost(state, card)

    # 2. 筛选 Tags (Filter Logic)
    active_tags = []
    suppressed_tags = []
    
    remove_negative = any(m.remove_negative_tags for m in state.pot_modifiers)
    activate_hidden = any(m.activate_hidden_tags for m in state.pot_modifiers)

    for tag in card.tags:
        # 隐性Tag逻辑
        if tag.is_hidden and not activate_hidden:
            continue
        # 负面Tag移除逻辑
        if tag.is_negative and remove_negative:
            suppressed_tags.append(tag)
            continue
        
        active_tags.append(tag)

    # 3. 计算数值 (Multiplier Logic)
    damage_mult = 1.0
    block_mult = 1.0

    for mod in state.pot_modifiers:
        damage_mult *= mod.damage_multiplier
        block_mult *= mod.block_multiplier

    final_damage = int(card.base_damage * damage_mult)
    final_block = int(card.base_block * block_mult)

    return EffectPreview(
        final_damage=final_damage,
        final_block=final_block,
        final_cost=final_cost,
        active_tags=active_tags,
        suppressed_tags=suppressed_tags
    )


def start_battle(deck: List[Card]) -> BattleState:
    """初始化战斗"""
    state = BattleState()
    # [Signal] 初始化 HP
    state._hp_signal = Signal.constant(state.player_max_hp, "MaxHP")

    # 复制牌库
    state.draw_pile = copy.deepcopy(deck)
    random.shuffle(state.draw_pile)

    draw_cards(state, 5)
    update_boss_intent(state)
    return state


def start_turn(state: BattleState):
    """回合开始"""
    state.turn += 1
    state.energy = state.max_energy
    state.player_block = 0
    state.pot_modifiers.clear()

    resolve_dot(state)

    draw_cards(state, 5)
    update_boss_intent(state)
    state.log(f"--- 第 {state.turn} 回合开始 ---")


def draw_cards(state: BattleState, count: int):
    """抽牌逻辑"""
    for _ in range(count):
        if not state.draw_pile:
            if not state.discard_pile:
                break
            state.draw_pile = state.discard_pile
            state.discard_pile = []
            random.shuffle(state.draw_pile)
            state.log("🔄 洗牌！")

        card = state.draw_pile.pop()
        state.hand.append(card)


def get_card_final_cost(state: BattleState, card: Card) -> int:
    """计算卡牌实际消耗 (考虑 Pot 中的 Modifiers)"""
    cost = card.cost
    # 只有食材卡受锅内环境影响 (技法卡本身不受影响，除非有特殊遗物)
    if card.type == CardType.INGREDIENT:
        for mod in state.pot_modifiers:
            cost -= mod.cost_reduction
    return max(0, cost)


def play_card(state: BattleState, card_index: int):
    """玩家打出一张手牌"""
    if state.is_game_over: return

    if card_index < 0 or card_index >= len(state.hand): return
    card = state.hand[card_index]

    real_cost = get_card_final_cost(state, card)

    if state.energy < real_cost:
        state.log(f"⚠️ 能量不足！需要 {real_cost}，拥有 {state.energy}")
        return

    state.energy -= real_cost
    state.hand.pop(card_index)
    state.log(f"👉 打出 [{card.name}]")

    # 路由效果
    if card.type == CardType.TECH:
        _apply_tech(state, card)
    elif card.type == CardType.INGREDIENT:
        _cook_ingredient(state, card)
    elif card.type == CardType.ACTION:
        _execute_action(state, card)

    # 卡牌去向
    if card.is_exhaust:
        state.exhaust_pile.append(card)
        state.log(f"💨 [{card.name}] 消耗了")
    else:
        state.discard_pile.append(card)

    # 检查胜利
    if state.boss_hp <= 0:
        state.boss_hp = 0
        state.is_win = True
        state.is_game_over = True
        state.log("🎉 胜利！BOSS 被击败！")


def end_turn(state: BattleState):
    """回合结束"""
    state.log("--- 回合结束 ---")

    while state.hand:
        c = state.hand.pop()
        state.discard_pile.append(c)

    resolve_boss_action(state)

    # 检查死亡
    if state.player_hp <= 0:
        state.is_game_over = True
        state.log("💀 失败... 你成为了食材。")
        return

    start_turn(state)


# --- 3. 内部效果实现 ---

def _apply_tech(state: BattleState, card: TechCard):
    mod = card.modifier
    state.pot_modifiers.append(mod)
    state.log(f"🔥 锅内环境变更: {mod.name}")

    # 处理打出时的副作用 (如抽牌)
    if card.on_play_draw > 0:
        state.log(f"🃏 因技法效果抽 {card.on_play_draw} 张牌")
        draw_cards(state, card.on_play_draw)


def _cook_ingredient(state: BattleState, card: IngredientCard):
    """处理食材卡"""
    
    # 使用 preview 逻辑复用计算
    preview = preview_card_effect(state, card)
    
    active_tags = preview.active_tags
        
    # LOG Tag 生效情况
    # 注意：preview 里的 active_tags 已经过滤了 negative/hidden
    # 为了保持原本 Log 逻辑（提示“移除了负面效果”），我们可能需要重新检查一下被移除的 tag，但这不影响结果。
    # 为了简化，这里我们只 Log 最终生效的。
    # 如果想保留 "[爆炒] 移除了负面效果" 这种 Log，可以在 preview 中不包含 Log，而是在这里比较 card.tags 和 active_tags。
    
    # 补回 Log 逻辑 (Optional but good for UX)
    remove_negative = any(m.remove_negative_tags for m in state.pot_modifiers)
    if remove_negative:
        for tag in card.tags:
            if tag.is_negative:
                 state.log(f"✨ [爆炒] 移除了负面效果: {tag.name}")

    tag_names = [t.name for t in active_tags]
    if tag_names:
        state.log(f"🍲 食材生效特性: {', '.join(tag_names)}")

    # 2. 结算 Tag 效果 (Buffs -> Player)
    for tag in active_tags:
        for payload in tag.payloads:
            # 创建 ActiveBuff
            # 注意: 食材Tag目前默认作用于玩家自身 (Self-Applied)
            buff_name = f"{tag.name}"
            new_buff = ActiveBuff(
                name=buff_name,
                payload=payload,
                start_turn=state.turn,
                duration=payload.duration
            )
            state.active_buffs.append(new_buff)
            state.log(f"➕ 获得状态: {buff_name}")

    # 3. 结算基础数值 (Damage/Block)
    final_damage = preview.final_damage
    final_block = preview.final_block

    # 结算
    if final_damage > 0:
        state.boss_hp -= final_damage
        state.log(f"💥 造成 {final_damage} 点伤害!")

    if final_block > 0:
        state.player_block += final_block
        state.log(f"🛡️ 获得 {final_block} 点护甲")

    state.pot_modifiers.clear()


def _execute_action(state: BattleState, card: ActionCard):
    if card.draw_cards > 0:
        state.log(f"🃏 抽 {card.draw_cards} 张牌")
        draw_cards(state, card.draw_cards)

    if card.gain_energy > 0:
        state.energy += card.gain_energy
        state.log(f"⚡ 获得 {card.gain_energy} 能量")


# --- 4. 辅助与 Boss 逻辑 ---

def update_boss_intent(state: BattleState):
    cycle = state.turn % 3
    if cycle == 0:
        state.boss_intent = "蓄力"
        state.boss_next_damage = 0
    elif cycle == 1:
        state.boss_intent = "攻击"
        state.boss_next_damage = 15
    else:
        state.boss_intent = "重击"
        state.boss_next_damage = 25


def resolve_boss_action(state: BattleState):
    dmg = state.boss_next_damage
    if dmg > 0:
        blocked = min(state.player_block, dmg)
        real_dmg = dmg - blocked

        # [Signal] 应用伤害到信号树
        state.mod_hp(-real_dmg, "BOSS攻击")

        log = f"BOSS 造成 {dmg} 点伤害"
        if blocked > 0: log += f" (抵消 {blocked})"
        if real_dmg > 0: log += f" -> 受到 {real_dmg} 伤害"
        state.log(log)
    else:
        state.log("BOSS 正在调整姿态...")


def resolve_dot(state: BattleState):
    """
    结算持续性效果 (DoT/HoT)
    在每回合开始时调用，处理所有 active_buffs 的效果
    """
    if not state.active_buffs:
        return

    buffs_to_remove = []

    for buff in state.active_buffs:
        # 1. 检查是否已过期
        if state.turn >= buff.end_turn:
            buffs_to_remove.append(buff)
            state.log(f"⏰ 状态 [{buff.name}] 已结束")
            continue

        # 2. 检查是否已开始生效 (考虑 delay)
        effective_start = buff.start_turn + buff.payload.delay
        if state.turn < effective_start:
            continue

        # 3. 获取当前回合的信号值
        signal = buff.get_signal(state.turn)
        value = signal.at(state.turn)

        # 4. 跳过值为 0 的效果
        if abs(value) < 0.01:
            continue

        # 5. 根据 effect_type 枚举结算效果
        effect_type = buff.payload.effect_type
        int_value = int(value)

        if effect_type == EffectType.POISON:
            # 中毒：扣血
            state.mod_hp(-int_value, f"中毒({buff.name})")
            state.log(f"🤢 [{buff.name}] 造成 {int_value} 点毒伤")

        elif effect_type == EffectType.BURN:
            # 灼烧：扣血
            state.mod_hp(-int_value, f"灼烧({buff.name})")
            state.log(f"� [{buff.name}] 造成 {int_value} 点灼烧伤害")

        elif effect_type == EffectType.DAMAGE:
            # 直接伤害
            state.mod_hp(-int_value, f"伤害({buff.name})")
            state.log(f"� [{buff.name}] 造成 {int_value} 点伤害")

        elif effect_type == EffectType.REGEN:
            # 持续回血
            state.mod_hp(int_value, f"回血({buff.name})")
            state.log(f"💚 [{buff.name}] 恢复 {int_value} 点生命")

        elif effect_type == EffectType.HEAL:
            # 直接治疗
            state.mod_hp(int_value, f"治疗({buff.name})")
            state.log(f"� [{buff.name}] 恢复 {int_value} 点生命")

        elif effect_type == EffectType.BLOCK:
            # 获得护盾
            state.player_block += int_value
            state.log(f"�️ [{buff.name}] 获得 {int_value} 点护甲")

        # 未识别的 effect_type 不做处理，保持可扩展性

    # 6. 移除过期 Buff
    for buff in buffs_to_remove:
        state.active_buffs.remove(buff)
