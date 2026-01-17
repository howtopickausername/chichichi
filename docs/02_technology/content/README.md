# Content & Scripts (`src/content`)

This directory contains the narrative data and scripted sequences.

## 1. Script Protocol
Scripts should be written as functions that accept a **Context Protocol** rather than importing Streamlit directly. This allows strict control over what a script can do.

### Sample Structure
```python
def intro_sequence(ctx: ScriptContext):
    # Step 1: Dialogue
    ctx.text("Welcome to the kitchen...")
    
    # Step 2: Choice
    if ctx.choice("Pick up the knife", "Leave it"):
        ctx.inventory.add("Knife")
        
    # Step 3: Transition
    ctx.switch_scene("CAMP")
```

## 2. Narrative Data
*   Avoid hardcoding long strings in UI files. Place them here.
*   Use dictionaries or JSON-like structures for conversation trees.

## 3. Extension
*   To add a new cutscene, create a new file `content/scene_name.py`.
*   Register it in the `GameFlow` manager (in `core/flow.py`).
