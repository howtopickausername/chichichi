# 游戏设计文档：营地与整备 (Camp & Deck Building)

**版本**: v0.2 (Card-Based Overhaul)
**状态**: ✅ Approved

## 1. 设计目标
“营地”是玩家的整备站。在这个阶段，核心体验是**牌库构筑 (Deck Building)**。
*   **Old Way**: 做两道菜带进战场。
*   **New Way**: 调整你的牌库（Pantry），决定下一场战斗能抽到什么。

## 2. 营地功能 (Camp Features)

### 2.1 战利品结算 (Looting)
战斗胜利后的第一个环节。
*   **获取食材**: 从击败的怪物身上剥取食材牌（Ingredient Cards）。
    *   *例如*: 击败美杜莎 -> 获得 3 张 [美杜莎蛇肉]。
*   **获取技法**: 偶尔获得稀有的技法牌（Tech Cards）或动作牌（Action Cards）。
    *   *例如*: 在角落找到一本《王刚食谱》 -> 获得 [宽油]。

### 2.2 整理橱柜 (Deck Management)
玩家需要控制牌库的厚度，避免“垃圾牌”稀释了关键 Combo。
*   **丢弃 (Remove)**: 扔掉过期的食材或低效的牌。
    *   *例如*: 扔掉 [发霉的小麦]，因为它只会卡手。
*   **查看牌库**: 无论是食材还是技法，都在这里一览无余。

### 2.3 厨房预处理 (Cooking/Upgrading) - *MVP Optional*
虽然主要烹饪发生在战斗中（通过打牌），但营地可以进行**永久性**的处理。
*   **腌制 (Upgrade)**: 选择一张牌进行强化。
    *   *效果*: 该卡牌数值永久提升，或费用永久-1。
*   **风干 (Transform)**: 将一张食材牌转化为“干货”（保留）。
    *   *效果*: 赋予卡牌 `Retain` 属性（回合结束不弃牌）。

## 3. 游戏流程 (Game Loop)
`Battle (Win)` -> `Loot Screen` -> `Camp (Manage Deck)` -> `Next Battle`

## 4. UI 布局建议
*   **左侧**: 当前牌库列表 (Deck View)。
*   **右侧**: 篝火/操作区。
*   **底部**: "出发" 按钮。

## 5. 开发任务
1.  实现 `Deck` 数据结构（在 `BattleState` 或全局 `GameState` 中）。
2.  实现 `AddCard` / `RemoveCard` 逻辑。
3.  UI: 一个清晰的卡牌浏览界面（Grid Layout）。