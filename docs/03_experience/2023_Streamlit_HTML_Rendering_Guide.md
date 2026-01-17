# Streamlit HTML 渲染技术指南 (Streamlit HTML Rendering Guide)

**关键词**: `Streamlit`, `HTML/CSS`, `Rendering`, `Markdown`, `Pitfalls`

---

## 1. 核心问题

在 Streamlit 中使用 `st.markdown(..., unsafe_allow_html=True)` 嵌入自定义 HTML 时，如果不注意 Python 多行字符串与 Markdown 解析器的交互，很容易遇到渲染异常。

---

## 2. 缩进陷阱 (The Indentation Trap)

### 现象
在 Python 代码中，为了保持代码整洁，我们通常会对多行字符串进行缩进：

```python
# ❌ 错误示范：导致渲染错误
def render_error_msg():
    html = f"""
        <div style="color: red">
            Critical Error
        </div>
    """
    st.markdown(html, unsafe_allow_html=True)
```

**结果**: 界面上显示为一个灰色的**代码块** `<pre><code>...</code></pre>`，而不是红色的文本。

### 原因
Markdown 解析器会将 **4个空格以上的缩进** 识别为代码块 (Code Block)。Python 的三引号字符串 (`"""..."""`) 会完整保留这些缩进，导致 Streamlit 接收到的字符串实际上包含了前导空格，从而触发 Markdown 的代码块语法。

---

## 3. 解决方案 (Solutions)

### 3.1 核心工具函数：`clean_html`

为了解决上述问题，同时压缩 HTML 体积，我们应在所有 HTML 渲染前调用清理函数。

**位置**: `src/ui/components/common.py`

```python
import re

def clean_html(html: str) -> str:
    """
    清理多行字符串中的换行和多余空格。
    1. 防止 Markdown 将缩进解析为代码块。
    2. 压缩 HTML 体积。
    """
    # 将所有连续的空白字符（包括换行符）替换为单个空格
    return re.sub(r'\s+', ' ', html).strip()
```

### 3.2 正确用法

在渲染层代码中，你可以自由使用缩进以保持 Python 代码的可读性，只需在传递给 `st.markdown` 之前包裹 `clean_html`。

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

---

## 4. CSS 作用域管理

Streamlit 的 CSS 是全局的。为了避免组件间的样式污染，建议采用 BEM (Block Element Modifier) 命名法或为组件 ID 添加特定前缀。

*   **Bad**: `.title { ... }` (影响全局所有标题)
*   **Good**: `.card-component .card-title { ... }` (限制在卡片组件内)