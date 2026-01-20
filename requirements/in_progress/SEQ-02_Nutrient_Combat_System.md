// ... existing code ...
# SEQ-02: Nutrient Combat System (基于营养学的战斗法则)

- **Status**: ⚪ Pending
- **Priority**: P0 (High)
- **Dependencies**: [SEQ-01](./SEQ-01_Rule_Engine_Foundation.md)
- **Replaces**: `REQ-000`, `REQ-001`, `REQ-002`, `REQ-005.4`

---

## 1. Why (The Problem)

### 1.1 Lack of Identity
The game currently feels like a generic card battler. "Meat" is just "+Attack". We need to implement the "Macronutrient Physics" to make it unique.

### 1.2 Inconsistent HP Logic (REQ-005.4)
Player HP uses Signals (complex), Boss HP uses Integers (simple). This tech debt must be resolved when we rewrite the damage formula.

## 2. Solution: The Nutrient Rules

We will use the **Rule Engine (SEQ-01)** to implement the following physics:
*   **Protein**: Adds Damage / Healing.
*   **Fat**: Adds Block / Resistance.
*   **Carb**: Ads Energy / Card Draw / Speed.
*   **Fiber**: Cleanses Debuffs / Cycles Cards.

## 3. Acceptance Criteria

### 3.1 Tag System Overhaul (REQ-001)
- [ ] Define `TAG_PROTEIN`, `TAG_FAT`, `TAG_CARB`, `TAG_FIBER`.
- [ ] Implement Rules for each tag in `src/core/rules/library.py`.
    - *Example*: `Rule_Fat`: If `TAG_FAT` exists, convert `BaseValue` into `BlockSignal`.
- [ ] Remove legacy tags (`Simple Defense`, etc.).

### 3.2 Card Restructure (REQ-002)
- [ ] **Pork Series (Protein/Fat)**:
    - `Ribs`: High Damage.
    - `Pork Belly`: Balanced Damage + Block.
    - `Lard`: Pure Block.
- [ ] **Staple Series (Carb)**:
    - `Rice`: Energy Gain / Draw.
- [ ] **Vegetable Series (Fiber)**:
    - `Cabbage`: Cleanse / Defense.

### 3.3 Unified HP System (REQ-005.4)
- [ ] Refactor Boss HP to use `Signal` (just like Player HP).
- [ ] Ensure all damage rules output `DamageSignal` (which affects the HP Signal over time).

## 4. User Story
> As a player, when I play "Pork Belly" (Fat + Protein), I expect to see my character gain both a Shield and deal Damage, because I understand that Fat protects and Protein builds muscle.
// ... existing code ...
