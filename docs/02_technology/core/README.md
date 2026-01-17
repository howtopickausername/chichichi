# Core Logic Architecture (`src/core`)

This directory contains the **Pure Python** game logic. 
**STRICT RULE**: NO `streamlit`, `ui`, or widget imports allowed.

## 1. The Signal System (`signals.py`)
The heart of the battle system. Attributes are not static; they are aggregated from sources over time.

### Pipeline
1.  **Sources**: `Buff` objects or Base Stats.
2.  **Signals**: Sources emit `Signal` objects (e.g., `Signal.rect(value, start, duration)`).
3.  **Aggregation**: `Signal.aggregate(signals, t)` calculates the net value at time `t`.
    *   Example: `Attack(t) = Base + Buff_A(t) + Buff_B(t)`
4.  **Resolution**: Logic determines the effect (Damage, Heal) based on aggregated values.

### Key Classes
*   `Signal`: Functional representation of values over time. Supports operators.
*   `Buff`: A container for Signals (e.g., "Poison" is a Buff emitting a negative HP signal).

## 2. Mechanic Implementation (`mechanics.py`)
Holds the `BattleState` and executing logic.

*   **BattleState**: The Data Class holding HP, Time, List[Buff].
*   **Time**: `state.time` is absolute. Increments via game loops.
*   **Action Resolution**: Methods here take inputs and return **Result Logs**, they do NOT render text.

## 3. Cooking Logic
*   **Ingredients**: Have `IngredientTag`s.
*   **Process**: `process_ingredient(ingredient, knife, heat)` -> `Result`.
*   **Tags**: Logic checks tags to determine success (e.g., "Meat" needs "Chopping").
