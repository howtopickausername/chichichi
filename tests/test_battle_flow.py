import sys
import os

# 将 src 加入路径以便导入
sys.path.append(os.path.join(os.path.dirname(__file__), '../src'))

from core.cards import Card, CardType
from core.gamedata import get_starter_deck
from core.mechanics import start_battle, start_turn, play_card, end_turn, BattleState
from core.signals import Signal

def print_separator(title=""):
    print(f"\n{'='*20} {title} {'='*20}")

def print_state(state: BattleState):
    print(f"\n[Turn {state.turn}]")
    print(f"HP: {state.player_hp}/{state.player_max_hp} | Block: {state.player_block} | Energy: {state.energy}")
    print(f"Boss HP: {state.boss_hp} | Intent: {state.boss_intent} ({state.boss_next_damage} dmg)")
    print(f"Pot Modifiers: {[m.name for m in state.pot_modifiers]}")
    print(f"Hand ({len(state.hand)}):")
    for idx, card in enumerate(state.hand):
        print(f"  [{idx}] {card.name} ({card.cost}E) {card.type.name} - {card.description}")

def run_simulation():
    print_separator("INITIALIZING BATTLE")
    
    # 1. 准备牌库
    deck = get_starter_deck()
    print(f"Loaded Deck: {len(deck)} cards.")
    
    # 2. 从 mechanic 启动
    state = start_battle(deck)
    print("Battle Started!")
    
    # --- 第 1 回合 ---
    print_separator("ROUND 1")
    print_state(state)
    
    # 假设玩家没有任何操作，空过
    print("\n> Player does nothing...")
    
    end_turn(state)
    # Boss 回合 (T=1 意图是 攻击 15)
    # 理论上玩家应该受到减伤前的 15 伤害
    
    # --- 第 2 回合 ---
    print_separator("ROUND 2 (Result of Round 1)")
    print_state(state)
    
    # 验证 HP 是否下降
    current_hp = state.player_hp
    print(f"Current HP after Boss Attack: {current_hp}")
    if current_hp < 100:
        print("✅ HP Drop Confirmed (Signal Step worked!)")
        # 调试 Signal 结构
        trace = state._hp_signal.explain(state.turn)
        print("HP Signal Trace (Simplified):")
        print(str(trace))
    else:
        print("❌ HP did not drop! Something is wrong.")

    # 模拟玩家出牌
    # 尝试找到一张 技法牌 和一张 食材牌
    tech_idx = -1
    ing_idx = -1
    
    for i, c in enumerate(state.hand):
        if c.type.name == "TECH" and tech_idx == -1: tech_idx = i
        elif c.type.name == "INGREDIENT" and ing_idx == -1: ing_idx = i
    
    if tech_idx != -1:
        print(f"\n> Playing Tech Card: {state.hand[tech_idx].name}")
        play_card(state, tech_idx)
        # 调整索引
        if ing_idx > tech_idx: ing_idx -= 1
        
    if ing_idx != -1:
        print(f"\n> Playing Ingredient Card: {state.hand[ing_idx].name}")
        play_card(state, ing_idx)
    
    print_state(state)
    
    end_turn(state)
    
    # --- 第 3 回合 ---
    print_separator("ROUND 3")
    print_state(state)
    print("Simulation End.")

if __name__ == "__main__":
    run_simulation()
