// ... existing code ...
# SEQ-01: Rule Engine Foundation (极简规则引擎)

- **Status**: 🟡 In Progress
- **Priority**: P0 (High)
- **Dependencies**: None
- **Replaces**: `REQ-20260120-1`, `REQ-005.5`, `REQ-005.6`

---

## 1. Why (The Problem)

### 1.1 Content Scalability Crisis
The current combat logic (in `mechanics.py`) is hard-coded.
- Adding "Spicy food deals extra DoT" requires modifying core logic.
- Implementing "Feeding enemies" requires rewriting target logic.
- Complex card effects (e.g., "Discard 1 to Draw 2") are impossible without changing data structures.

### 1.2 "Magic" Interactions
We want "Chemistry" between tags (e.g., Fire + Oil = Explosion). Implementing this with `if-else` statements will lead to spaghetti code.

## 2. Solution: The Rule Engine

We will implement a lightweight, embedded Rule Engine within `src/core/rules/`. This engine will power the entire game logic, moving away from hard-coded mechanics.

### 2.1 Core Concepts
*   **Context**: A data container holding the current state (Tags in the pot, Time, Targets).
*   **Rule**: A simple object with a `Condition` (When to trigger) and an `Action` (What to do).
*   **Payloads (Side Effects)**: Tech cards can inject "Payloads" into the pot (e.g., "The next ingredient poisons the eater").

## 3. Acceptance Criteria

### 3.1 Components
- [ ] **Context (`src/core/rules/context.py`)**:
    - Must support `tags` (Set[str]), `stats` (Dict), and `payloads` (List[Effect]).
    - Must provide fluent helper methods (e.g., `ctx.has("TAG")`).
- [ ] **Engine (`src/core/rules/engine.py`)**:
    - Can register rules dynamically.
    - Can execute rules based on Priority.
- [ ] **The Library (`src/core/rules/library.py`)**:
    - Implement the `BaseDamageRule`: "If it has damage value, deal damage."
    - Implement a `TagReactionRule`: Demonstrate one tag interacting with another.

### 3.2 Advanced Features (Merged from REQ-005.x)
- [ ] **Payload Support (REQ-005.5)**:
    - Tech cards can add a `Payload` to the Context.
    - Ingredients consume these Payloads when processed.
- [ ] **Composable Effects (REQ-005.6)**:
    - Actions must be composable (e.g., `Sequence([Draw(1), Discard(1)])`).

## 4. Technical Guide (Architecture)

### DSL Design
Use Python's functional features to create a readable DSL:

```python
Rule(
    name="Fermentation",
    condition=lambda ctx: ctx.has("Fermented") and ctx.time > 5,
    action=lambda ctx: ctx.add_modifier(Acidity + 1)
)
```

### Integration Plan
1.  Build Engine.
2.  Write Rules for basic stats (HP, Damage).
3.  Modify `mechanics.py` to delegate calculation to `RuleEngine.evaluate(context)`.
// ... existing code ...
