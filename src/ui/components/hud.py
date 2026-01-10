import random

import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from ui.components.common import ui_system_msg


def create_character_hud_fig(character_data):
    """
    使用 Plotly 创建角色战斗 HUD
    :param character_data: 字典包含角色数据
      Example:
      {
          "name": "Stormsword",
          "class": "Shooter",
          "level": 8,
          "stats": {"物防": 90, "物攻": 80, "法防": 60, "法攻": 40},
          "skills": ["技能1", "技能2", "技能3"]
      }
    """
    
    # 提取数据
    stats = character_data.get("stats", {})
    stat_names = list(stats.keys())[::-1] # 反转以便从上到下显示
    stat_values = list(stats.values())[::-1]
    
    # 创建布局
    # 我们将画布主要分为左右或利用 domain
    # 实际上，为了模拟图中的卡片效果，我们主要绘制右侧的属性部分
    
    fig = make_subplots(
        rows=2, cols=1,
        row_heights=[0.6, 0.4],
        vertical_spacing=0.1,
        specs=[[{"type": "xy"}], [{"type": "xy"}]]
    )

    # --- 1. 属性条形图 (Top Area) ---
    # 颜色映射 (模拟图中的 黄/深黄/褐)
    colors = ['#dba516', '#d48c04', '#b07d10', '#e3b32d'][::-1]
    
    fig.add_trace(go.Bar(
        x=stat_values,
        y=stat_names,
        orientation='h',
        marker=dict(
            color=colors,
            line=dict(width=1, color='#5c4033') # 深褐色边框
        ),
        text=stat_values,
        textposition='outside',
        textfont=dict(family="Arial", size=14, color="#5c4033"),
        hoverinfo='x+y'
    ), row=1, col=1)

    # --- 2. 技能图标 (Bottom Area) ---
    skills = character_data.get("skills", [])
    skill_x = [i for i in range(len(skills))]
    skill_y = [0] * len(skills)
    skill_text = skills
    
    fig.add_trace(go.Scatter(
        x=skill_x,
        y=skill_y,
        mode='markers+text',
        marker=dict(
            symbol='hexagon',
            size=50,
            color=['#ff595e', '#ffca3a', '#8ac926'], # 模拟不同技能颜色
            line=dict(width=3, color='#5c4033')
        ),
        text=skill_text,
        textposition='bottom center',
        textfont=dict(size=14, color="#333"),
        hoverinfo='text'
    ), row=2, col=1)

    # --- 美化布局 (Styling) ---
    fig.update_layout(
        title=dict(
            text=f"📜 档案物品 - LV.{character_data.get('level', 1)}",
            font=dict(size=20, color="#5c4033")
        ),
        plot_bgcolor='rgba(250, 240, 230, 1)', # 仿羊皮纸背景
        paper_bgcolor='rgba(250, 240, 230, 1)',
        showlegend=False,
        width=500,
        height=400,
        margin=dict(l=20, r=20, t=50, b=20)
    )

    # 隐藏坐标轴
    fig.update_xaxes(showgrid=False, showticklabels=False, zeroline=False, range=[0, 120], row=1, col=1)
    fig.update_yaxes(showgrid=False, tickfont=dict(size=14, color="#5c4033"), row=1, col=1)
    
    fig.update_xaxes(showgrid=False, showticklabels=False, zeroline=False, range=[-0.5, 2.5], row=2, col=1)
    fig.update_yaxes(showgrid=False, showticklabels=False, zeroline=False, range=[-1, 1], row=2, col=1)

    # 添加左侧的等级钻石形状 (Annotation)
    fig.add_annotation(
        x=-0.25, y=0.5, xref="paper", yref="paper",
        text=f"LV.{character_data.get('level', 1)}",
        showarrow=False,
        font=dict(size=16, color="#8b0000", family="Impact"),
        bgcolor="#f4e4bc",
        bordercolor="#8b0000",
        borderwidth=2,
        borderpad=5
    )

    return fig

def render(character_data=None):
    # 如果外部没有传入数据，则使用内部的 session_state 管理测试数据
    if character_data is None:
        if 'hud_test_data' not in st.session_state:
            st.session_state.hud_test_data = {
                "name": "Stormsword",
                "class": "Shooter",
                "level": 8,
                "stats": {
                    "物防": 90,
                    "物攻": 80,
                    "法防": 60,
                    "法攻": 40
                },
                "skills": ["燃烧", "地狱火", "贪婪"]
            }
        
        current_data = st.session_state.hud_test_data
        
        # 添加控制按钮
        if st.button("🎲 随机更新属性 (Test)", key="btn_update_hud"):
            current_data["stats"]["物防"] = random.randint(20, 120)
            current_data["stats"]["物攻"] = random.randint(20, 120)
            current_data["stats"]["法防"] = random.randint(20, 100)
            current_data["stats"]["法攻"] = random.randint(20, 100)
            current_data["level"] = random.randint(1, 99)
            st.rerun()
            
        character_data = current_data
    
    col1, col2 = st.columns([1, 1.5])
    
    with col1:
        st.markdown(f"### {character_data['name']}")
        ui_system_msg(character_data['class'], "concept")
        # 这里可以用 st.image 放一个角色图，如果没有就放个占位
        st.image("https://youke3.picui.cn/s1/2026/01/10/6961d6f2a93f9.png", caption="Stormsword")
        
    with col2:
        fig = create_character_hud_fig(character_data)
        # 使用动态key保证刷新，虽然st.plotly_chart通常能检测到fig变化，但显式key更稳健
        st.plotly_chart(fig, width="stretch", config={'staticPlot': True}, key=f"hud_chart_{character_data['stats']['物攻']}")