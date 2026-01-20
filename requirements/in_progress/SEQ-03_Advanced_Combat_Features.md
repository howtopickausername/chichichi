// ... existing code ...
# SEQ-03: Advanced Combat Features (进阶战斗特性)

- **Status**: ⚪ Pending
- **Priority**: P1 (Medium)
- **Dependencies**: [SEQ-02](./SEQ-02_Nutrient_Combat_System.md)
- **Replaces**: `REQ-005.2`, `REQ-005.3`, `REQ-004`

---

## 1. Why (The Problem)

### 1.1 Unfulfilled Gameplay Promises
- "Feeding" (Feed mechanism) is documented but implemented as a boolean placeholder.
- Bosses are predictable (`turn % 3` logic) and boring.
- Players don't understand the new Tags (need UI guidance).

## 2. Solution: Feature Expansion

Once the core nutrient system is stable (SEQ-02), we will add these layers on top.

## 3. Acceptance Criteria

### 3.1 Feeding Mechanism (REQ-005.2)
- [ ] Implement `ActionCard` for "Feeding".
- [ ] Use Rule Engine to redirect effects:
    - *Rule*: If `Action=Feed`, apply `NegativeTags` to Enemy and `PositiveTags` (Healing) to Enemy.
- [ ] UI must support selecting Enemy as target.

### 3.2 Configurable Boss AI (REQ-005.3)
- [ ] Extract Boss Logic from `mechanics.py` to `src/core/boss_ai/`.
- [ ] Implement AI Patterns: `Cyclic`, `Random`, `Conditional` (e.g., "Enrage if HP < 50%").
- [ ] Support loading Boss config from JSON/YAML.

### 3.3 UI Guidance (REQ-004)
- [ ] **Visual Tags**: Distinct colors/icons for Protein (Red), Fat (Yellow), Carb (White).
- [ ] **Smart Tooltips**: When hovering a card, explain *why* it does what it does (e.g., "Contains Fat -> Grants Shield").
- [ ] **Keyword Highlighting**: Highlight nutrient terms in card descriptions.

## 4. User Story
> As a player, I want to feed a "Rotten Meat" to the Boss. I know it will heal him slightly (Protein), but the Poison (Rotten) will deal more damage over time.
// ... existing code ...
