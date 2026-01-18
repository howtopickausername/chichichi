# REQ-006: 垂直堆叠式战斗顶栏 (Vertical Battle Header)

**Context**: 
为了解决移动端屏幕宽度受限导致的并排布局拥挤问题，同时为未来"多敌人"场景提供良好的扩展性。
设计重新确认：放弃 Header 内部的左右分栏，改为垂直堆叠的“双轨/多轨”布局。

- **状态**: 📅 待开发 (Ready for Dev)
- **优先级**: P1 (High)
- **关联文档**: 
    - `docs/03_experience/2024_Streamlit_Fixed_Header_Guide.md`
    - `requirements/done/REQ_002_compact_battle_layout.md`

---

## 需求详情 (Details)

### 1. 布局重构: 垂直堆叠 (Vertical Stacking)
- **旧设计**: Boss(Right) vs Player(Left) 并排。
- **新设计**: 
    - **Row 1 (Top)**: Boss / Enemies Area
    - **Row 2 (Bottom)**: Player Area
- **优势**: 现在的每个实体拥有 100% 的屏幕宽度，可以完整显示名称、意图和数值，无需缩写。

### 2. 双轨/多轨制 (Twin-Bar System)
为了防止垂直堆叠占用过多屏幕高度（尤其在移动端），必须采用极简设计。

- **高度限制**: 单行高度严格控制在 **36px ~ 42px** 之间。
- **背景即血条 (Background as Health Bar)**:
    - 废弃独立的细条进度条。
    - 使用整行的背景色块（或半高遮罩）直接动态展示 HP 比例。
    - **Visual**: 
        - Enemy Channel: 深红/暗黑渐变背景。
        - Player Channel: 深蓝/暗绿渐变背景。
- **动态扩展 (Future Proof)**:
    - 当敌人数量 > 1 时，Player 栏固定在最下方。
    - 上方的 Enemy 栏依此向上堆叠，或者在敌人过多时自动折叠为 Mini-Bar 模式。

### 3. 内容展示规范
- **Enemy Row**:
    - Left: Icon + Boss Name
    - Center (Background): HP Ratio
    - Right: Intent Icon + Damage Value (高亮)
- **Player Row**:
    - Left: Icon
    - Center (Background): HP Ratio
    - Right: Block (🛡️) + Energy (⚡) (高亮)
