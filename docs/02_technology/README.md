# Technology & Architecture (`02_technology`)

This directory is intended for technical specifications, code standards, and implementation details.

## Directory Structure & Documentation Navigation
Use this map to navigate to the specific documentation for the module you are working on.

*   **[Core Logic (src/core)](./core/README.md)**: $\leftarrow$ **READ THIS for Battle Mechanics, Stats, & Signals**.
    *   Contains: Battle Signals ($f(t)$), Game Flow, Data Enums, Cooking Logic.
    *   *Rule*: Pure Python only. No Streamlit.
*   **[User Interface (src/ui)](./ui/README.md)**: $\leftarrow$ **READ THIS for Display, Pages, & Input**.
    *   Contains: Page Rendering, Reusable Components, Styling.
    *   *Rule*: Streamlit only. Reads state, dispatches actions.
*   **[Content & Scripts (src/content)](./content/README.md)**:
    *   Contains: Narrative scripts, Intro sequences.

## Planning & Workflows
*   **Architecture**: Diagrams and explanations of the Streamlit + Python logic separation.
*   **API Specs**: Signatures for core modules (Battle, Cooking, UI).
*   **Workflows**: Developer guides for testing and deployment.