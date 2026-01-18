# 内容脚本协议与扩展指南 (Content Scripting Protocol)

- **日期**: 2024-05-20 (提取自原 Content 技术文档)
- **领域**: Narrative Design, Scripting, Modding
- **关键字**: `Scripting Protocol`, `Context Protocol`, `Extension Pattern`

---

## 1. 核心设计原则 (Design Principles)

### 1.1 脚本沙盒化 (Sandboxed Scripting)
为了防止叙事脚本破坏游戏核心状态或 UI 结构，所有的内容脚本 **必须** 遵循以下协议：
-   **禁止直接导入 Streamlit**: 脚本不应直接调用 `st.write` 或 `st.button`。
-   **接受上下文协议 (Context Protocol)**: 所有的脚本函数应设计为接受一个 `Context` 对象（通常包含回调函数或受限的状态访问器），而非直接操作全局状态。

**Why?**
-   **安全性**: 防止脚本错误地修改了不该修改的全局状态。
-   **可移植性**: 使得同样的脚本可以在不同的 UI 环境（如 CLI 调试工具或未来的其他前端）中运行。

---

## 2. 扩展模式 (Extension Pattern)

### 2.1 添加新场景 (Adding Scenes)
当需要添加新的过场动画或剧情节点时，请遵循以下步骤：

1.  **创建脚本文件**: 在 `src/content/` 目录下创建新文件（例如 `scene_forest_encounter.py`）。
2.  **定义入口函数**: 编写遵循协议的入口函数。
3.  **注册**: 在 `core/flow.py` 的 `GameFlow` 管理器中注册此场景。

这种**插件式**的架构允许我们在不触碰核心游戏循环代码的情况下，无限扩展游戏内容。

---

## 3. 未来的 Mod 支持
基于上述协议，我们实际上已经为未来的 Mod 系统打好了基础。外部 Mod 作者只需按照我们的 Context Protocol 编写 Python 脚本，即可被游戏引擎安全加载和执行。
