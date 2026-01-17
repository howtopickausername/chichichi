# REQ-001: Hand Card UI Optimization (手牌UI重构)

**Status**: 🚧 Designing / In Progress
**Owner**: Product Manager (AI) & User
**Created**: 2023-10-27

## 1. Background & Goals
Current hand card UI lacks visual hierarchy and clear differentiation between card types (Ingredients vs. Techniques). Players struggle to quickly identify card costs and effects.

**Goal**: Refactor the UI component for cards to improve readability (affordance), consistency, and visual appeal.

## 2. Requirements Detail

### 2.1. Visual Differentiation (Type Distinction)
*   **Problem**: High cognitive load to distinguish between `Technique` (Red/Offensive) and `Ingredient` (Green/Resource) cards due to similar dark backgrounds.
*   **Requirement**:
    *   Introduce distinct visual structures (e.g., colored Headers or borders/textures).
    *   **Technique Cards**: Suggestion -> Dynamic/Metal/Scroll texture or Red/Orange header.
    *   **Ingredient Cards**: Suggestion -> Organic/Wood texture or Green/Brown header.
    *   *Constraint*: Must fit within the existing dark theme but provide instant recognition.

### 2.2. Functional Layout Standardization
*   **Problem**: "Effect" descriptions are inconsistent. Techniques mix effects with flavor text; Ingredients have separate tag boxes.
*   **Requirement**:
    *   **Header**: Card Name + Cost Icon.
    *   **Image Area**: Centered visual.
    *   **Flavor Text Area**: Smaller font/Different color (Grey), purely for narrative.
    *   **Functional/Effect Area (Standardized)**:
        *   Both card types must have a dedicated "Stats stick" or "Effect Box" at the bottom part.
        *   Techniques: Display "Damage Multiplier", "Buffs" as structured data, not just text.
        *   Ingredients: Keep Tag display but align style with Techniques.

### 2.3. Cost & Resource Indicators
*   **Problem**: Text-based "Energy: 2" is hard to read. No cost indication on the card face for Ingredients.
*   **Requirement**:
    *   **Unified Symbol**: Use **⚡ (Lightning Bolt)** for ALL energy/action costs.
    *   **Position**: Top-Left or Top-Right corner (prominent).
    *   **Logic**:
        *   Technique: Display ⚡[Cost] (e.g., ⚡2).
        *   Ingredient: Display ⚡1 (Standard play cost) or specific cost if different.

## 3. Implementation Plan (Technical Draft)
*   [x] Locate `src/ui/` card rendering components.
*   [x] Refactor Streamlit layout (Containers/Columns) for the card component.
    *   *Implementation Note*: Modified `src/ui/components/card_ui.py`. Introduced `header_color` and flexbox layout.
*   [x] Implement CSS styling (if custom CSS is used) or Streamlit native elements to achieve the hierarchy.
    *   *Implementation Note*: Used inline CSS within `get_card_html` to create headers, bodies, and footers.
*   [x] Verify data binding: Ensure "Cost" property is passed correctly to the UI from the logic layer.
    *   *Implementation Note*: Added `cost_text` field to `CardView`.

## 4. Discussion Log
*   *2023-10-27*: Decided to unify cost icon to `⚡` for both card types to reduce learning curve.
*   *2023-10-27*: Completed implementation of `CardView` and HTML generation logic. Unified layout structure for all card types.