# 最佳实践：Streamlit HTML 渲染与组件复用指南

**创建日期**: 2023-10-24
**关键词**: `Streamlit`, `Markdown`, `HTML Rendering`, `Refactoring`, `DRY`, `Common Utilities`

---

## 1. 背景 (Context)
在开发战斗界面 (HUD) 和卡片系统时，为了追求更好的视觉效果，我们需要在 Streamlit 中大量嵌入自定义 HTML/CSS。在此过程中，我们遇到了渲染异常和代码重复的问题。

---

## 2. 踩坑记录 (Pitfalls & Anti-Patterns)

### 🚨 缩进陷阱 (The Indentation Trap)
**现象**: 编写多行 HTML 字符串时，为了保持 Python 代码的整洁，我们通常会保留缩进。
```python
# ❌ 错误示范
html = f"""
    <div style="color: red">
        Error Message
    </div>
"""
st.markdown(html, unsafe_allow_html=True)
```
**结果**: 界面上并没有显示红色的文本，而是显示了一个灰色的**代码块**，内容正是这段 HTML 源码。
**原因**: Markdown 解析器会将 **4个空格以上的缩进** 识别为代码块 (Code Block)。Python 的多行字符串 (`"""..."""`) 会完整保留这些缩进，导致 Streamlit 将其渲染为 `<pre><code>...</code></pre>` 而非 `<div>...</div>`。

### 🚨 复制粘贴的工具函数 (Copy-Paste Utilities)
**现象**: 为了解决上述缩进问题，我们在 `inventory.py` 中编写了一个 `_clean_html` 函数。随后在开发 `card_ui.py` 和 `hud.py` 时，直接复制了这个函数。
**后果**: 项目中存在了 3 份完全相同的代码。当需要修改清理逻辑时，必须同时修改 3 处，一旦遗漏就会产生不一致。这严重违反了 DRY (Don't Repeat Yourself) 原则。

---

## 3. 解决方案与最佳实践 (Solutions & Best Practices)

### ✅ 中央化工具函数 (Centralized Utility) is King
**做法**: 将通用的字符串处理函数提取到核心 UI 库中。
*   **Location**: `src/ui/components/common.py`
*   **Function**: `clean_html(html: str) -> str`

```python
import re

def clean_html(html: str) -> str:
    """
    清理多行字符串中的换行和多余空格。
    1. 防止 Markdown 将缩进解析为代码块。
    2. 压缩 HTML 体积。
    """
    return re.sub(r'\s+', ' ', html).strip()
```

### ✅ 在渲染层保持代码整洁 (Readable Code, Clean Output)
使用 `clean_html` 包装后，我们在 Python 代码中可以随意使用缩进和换行来组织复杂的 HTML 结构，而不必担心渲染问题。

```python
# ✅ 正确示范
from ui.components.common import clean_html

def render_hud():
    # 这里可以使用缩进，代码结构清晰可读
    raw_html = f"""
        <div class="hud-container">
            <div class="hud-title">BOSS</div>
        </div>
    """
    # 渲染前清理
    st.markdown(clean_html(raw_html), unsafe_allow_html=True)
```

### ✅ 视图模型 (View Models)
在重构 `card_ui.py` 时，我们采用了 **View Model** 模式，将复杂的逻辑对象 (`Card`) 转换为纯粹用于渲染的数据对象 (`CardView`)。
*   **优势**: 渲染函数 `get_card_html` 不再包含复杂的 `if-else` 逻辑判断，只负责填充数据，极大降低了 HTML 生成代码的复杂度。

---

## 4. 总结 (Takeaway)

1.  **Streamlit Markdown 对空格敏感**：永远不要直接将带缩进的多行字符串传给 `st.markdown`，除非你想显示代码块。务必使用 `clean_html` 或 `textwrap.dedent` 处理。
2.  **事不过三**：一旦发现同样的辅助函数写了两次，立即将其重构到 `common.py` 或 `utils.py`。
3.  **HTML 归 HTML，逻辑归逻辑**：尽量在 Python 逻辑层把数据处理好（View Model），让 HTML 生成层只做字符串替换。
