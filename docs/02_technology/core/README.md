# Core Logic Architecture (`src/core`)

This directory contains the **Pure Python** game logic. 
**STRICT RULE**: NO `streamlit`, `ui`, or widget imports allowed.

## 1. Battle System: Card-Based Turn Logic
The battle system has been refactored from a real-time simulation to a **Turn-based Card Game** (inspired by Slay the Spire).

### Core Concepts
*   **Turn-Based**: Game progresses in phases (Player Turn -> Enemy Turn). The concept of `time` (seconds) is replaced by `turn` index.
*   **Energy**: The resource for playing cards. Resets every turn.
*   **The Pot (Modifier Stack)**: A central buffer that accumulates effects from **Tech Cards** to be applied to the next **Ingredient Card**.

### The Loop (`mechanics.py`)
1.  **Start Turn**: Draw cards, reset Energy, `clear_pot()`.
2.  **Player Phase**: 
    *   Play **Tech Card** -> Adds `Modifier` to `state.pot`.
    *   Play **Ingredient Card** -> Consumes `state.pot` -> Calculates finalized Tags -> Applies Effect.
    *   Play **Action Card** -> Manipulate State directly (Draw, Energy, Discard).
3.  **End Turn**: Discard hand, Trigger End-of-Turn effects (DoT).
4.  **Enemy Phase**: Boss executes their Declared Intent.

## 2. Card Architecture (`cards.py`)
Everything in the player's deck is a `Card` object.

| Card Type | Base Class | Function | Metadata |
| :--- | :--- | :--- | :--- |
| **Ingredient** | `IngredientCard` | The payload (Damage/Heal). | Contains `List[IngredientTag]`. Base Stats. |
| **Tech** | `TechCard` | The modifier. | Contains `Modifier` effects (e.g., "Remove Negatives", "x2 Damage"). |
| **Action** | `ActionCard` | Utility/Control. | Draw, Energy, Discard, Feed. |

## 3. The Signal System (`signals.py`)
*Status: Retained but Adapted.*

While the game is turn-based, the `Signal` architecture is excellent for calculating complex attribute layers.
*   **Usage**: Calculating finalized values of Tags after modifiers.
*   **Adaptation**: Time `t` now represents `Turn Index`.
*   **Buffs**: Effects like "Poison" are `Signal.decay(start_turn, ...)` or `Signal.rect(...)`.

## 4. Mechanic Implementation (`mechanics.py`)
Holds the `BattleState` and executing logic.

*   **BattleState**: 
    *   `deck`, `hand`, `discard`: Card piles.
    *   `energy`, `max_energy`: Resources.
    *   `pot_modifiers`: List of active modifiers waiting for an ingredient.
    *   `active_buffs`: Long-term status effects on Player/Boss.
*   **Action Resolution**: 
    *   `play_card(state, card, target)`: The main entry point for user interaction.

## 5. Cooking Logic (Simplified)
*   **Old Way**: Select Knife -> Select Heat -> Wait Time -> Eat.
*   **New Way**: Play `Tech Card` (Knife/Heat) -> Play `Ingredient Card` (Eat).
*   The logic of "filtering tags" is now encapsulated in specific Tech Cards (e.g., a "Fillet" card removes negative tags).