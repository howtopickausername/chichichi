## 1. 核心问题

在 Streamlit 中尝试实现“吸顶效果” (Sticky Header) 时，直接使用 CSS `position: sticky` 往往会失败或表现不稳定。

### 失败原因
1.  **DOM 结构复杂**: Streamlit 自动生成的 HTML 包含大量嵌套的 `div` (如 `stVerticalBlock`, `stAppViewContainer`)。`sticky` 属性生效的前提是父容器具有滚动机制且元素处于流中。Streamlit 的父容器经常被设置为 `overflow: visible` 或类似属性，导致 `sticky` 无效。
2.  **高度计算**: 父容器高度如果未能撑满屏幕，`sticky` 元素在滚动到底部时会随父容器一起滚出视口。

---

## 2. 解决方案：Fixed Position + Spacer

在 Streamlit 中实现稳定的顶部固定栏，最佳实践是使用 `position: fixed` 脱离文档流，并配合一个等高的透明占位符 (Spacer) 占据原有位置。

### 2.1 CSS 实现 (Styles)

```css
/* 1. 固定头部的容器 */
.fixed-header {
    position: fixed;
    top: 3.75rem; /* 关键：避开 Streamlit 原生顶栏 (约 60px) */
    left: 0;
    right: 0;
    z-index: 999; /* 确保层级高于普通内容 */
    
    /* 视觉样式 */
    background: rgba(20, 20, 20, 0.95);
    backdrop-filter: blur(4px); /* 磨砂效果提升质感 */
    box-shadow: 0 4px 10px rgba(0,0,0,0.5);
}

/* 2. 限制内容宽度的容器 (可选，适配宽屏) */
.fixed-header-inner {
    width: 100%;
    max-width: 1200px; /* 与这里保持一致 */
    margin: 0 auto;
    padding: 0 1rem;
}

/* 3. 占位符 (Spacer) */
.header-spacer {
    height: 80px; /* 必须与 header 的视觉高度一致 */
    width: 100%;
    pointer-events: none; /* 防止遮挡点击 */
}
```

### 2.2 Python 渲染实现 (Component)

```python
def render_header():
    # 1. 渲染占位符 (让正文内容不被 header 遮挡)
    st.markdown('<div class="header-spacer"></div>', unsafe_allow_html=True)

    # 2. 渲染固定头部
    html = """
    <div class="fixed-header">
        <div class="fixed-header-inner">
             <!-- Header Content Here -->
             <h3>Boss Status</h3>
        </div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)
```

---

## 3. 避坑指南 (Checklist)

*   [x] **Topic Offset**: `top: 0` 会被 Streamlit 的顶部工具栏 (Deploy/Menu 按钮栏) 遮挡。建议设置 `top: 3rem` ~ `4rem`。
*   [x] **Z-Index**: 确保 `z-index` 足够大 (e.g., 999)，但不要遮挡 Streamlit 的 Modal 或 Toast (通常 > 10000)。
*   [x] **Spacer**: 永远不要忘记 Spacer。否则 Fixed 元素会浮在第一行内容上面，导致内容不可见。
*   [x] **Mobile**: 在移动端检查 `top` 偏移量是否合适，Streamlit 移动端 Header 高度可能不同。

---

## 4. 总结
*   **不要用**: `position: sticky` (除非你能完全控制父容器).
*   **推荐用**: `position: fixed` + `Spacer div`.
