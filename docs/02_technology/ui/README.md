# UI Architecture (`src/ui`)

This directory handles all **Streamlit** interactions and rendering.
**Role**: View Layer (MVC). Reads `st.session_state`, calls `core` logic, updates `st.session_state`.

## 1. Page Structure (`pages/`)
Each file (e.g., `battle.py`, `camp.py`) corresponds to a `GamePage` enum state.

*   **Pattern**:
    ```python
    def render_page():
        # 1. Read State
        state = st.session_state.battle_state
        
        # 2. Render Components
        render_hud(state)
        
        # 3. Handle Input
        if st.button("Attack"):
            # 4. Call Core Logic & Rerun
            state.apply_damage(...)
            st.rerun()
    ```

## 2. Components (`components/`)
Reusable UI blocks. 
*   `ui_system_msg(msg, type)`: Standard way to show feedback.
*   `health_bar(current, max)`: Visualizes stats.

## 3. Styling (`styles.py`)
Centralized CSS injection.
*   Call `load_css()` at `app.py` startup.
*   Use standard Streamlit classes or injected HTML classes.

## 4. State Safety
*   Never initialize complex state (like `BattleState`) inside a page render function. It must exist before rendering (init in `app.py`).
