## Project Overview
**Project Name**: The Pot Can't Stop (锅不能停)
**Type**: Streamlit-based Web Game
**Primary Language**: Python
**Framework**: Streamlit

This project is a text/graphical RPG focusing on cooking and battling. It enforces a strict separation between game logic and UI rendering.

## Architecture

### 1. High-Level Design
*   **Logic (Core)**: Pure Python. Contains all game mechanics, state definitions, and data calculations. **NO** properties of `streamlit` or UI libraries should be imported here.
*   **View (UI)**: Streamlit code. Responsible for rendering the current `State` to the user and capturing input.
*   **Entry Point**: `src/app.py` handles session initialization and high-level routing.

### 2. State Management
*   **Session State**: `st.session_state` is the single source of truth for global states.
*   **Key States**:
    *   `battle_state`: Current status of battle (HP, Time, Buffs).
    *   `inventory`: Player items and ingredients.
    *   `page`: Current active page (Enum: `GamePage`).

### 3. Core Mechanics (Signal System)
The battle system relies on a **Signal Processing** architecture (`src/core/signals.py`).
*   **Philosophy**: Attributes are functions of time ($f(t)$), not static values.
*   **Pipeline**: `Input -> Aggregation -> Resolution -> Integration`.
*   **Time**: Uses **Absolute Time (Ticks)**. Do not store "turns remaining"; store `start_time` and `duration`.

### 4. Cooking System
*   **Tags**: Ingredients have tags (e.g., 'Meat', 'Tech').
*   **Tech**: Cooking uses strategies (`KnifeTech`, `CookTech`) to process tags.

## Directory Structure & Documentation Navigation
Use this map to navigate to the specific documentation for the module you are working on.

*   **[Technical Architecture (02_technology)](./02_technology/README.md)**: $\leftarrow$ **START HERE for Code Structure**
    *   **[Core Logic](./02_technology/core/README.md)**: Battle Mechanics, Signals ($f(t)$).
    *   **[User Interface](./02_technology/ui/README.md)**: Streamlit Rendering, Pages.
    *   **[Content Scripting](./02_technology/content/README.md)**: Narrative Protocols.

## Developer Guidelines for AI

### Code Style
*   **Type Hinting**: Mandatory for all logic functions in `core/`.
*   **Naming**: `PascalCase` for Classes, `snake_case` for functions/variables.
*   **Constants**: Use `UPPER_CASE` and prefer defining them in `enums.py` or inside related classes.

### Safe Coding Practices
*   **State Mutations**: Only mutate state in response to events or defined methods (e.g., `state.next_turn()`).
*   **Imports**: Respect the Logic/UI barrier. `src/core` can NOT import `src/ui`.
*   **Error Handling**: Use `ui_system_msg` for user-facing errors.

### Workflow
1.  **Read Context**: Understand if the request is for Logic (`core`) or UI (`ui`).
2.  **Check Constraints**: Ensure new state variables are initialized in `app.py`.
3.  **Implement**: Follow the "Signal" pattern for battle mechanics.
4.  **Verify**: Ensure imports are correct and no circular dependencies are introduced.

## Key Files Reference
*   `src/core/signals.py`: The mathematics of the battle system.
*   `src/core/mechanics.py`: The implementation of BattleState and specific mechanics.
*   `src/core/flow.py`: Centralized logical page switching.
*   `src/ui/components/`: Reusable UI blocks to keep pages clean.