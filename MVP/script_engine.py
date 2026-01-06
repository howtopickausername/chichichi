import re
from dataclasses import dataclass
from typing import List, Optional

# --- 数据结构定义 ---

@dataclass
class Block:
    block_type: str  # 'NARRATIVE', 'DIALOGUE', 'ACTION', 'SYSTEM_TRANSITION'
    content: str
    speaker: Optional[str] = None
    action_key: Optional[str] = None # 用于交互按钮的Key

@dataclass
class ScriptState:
    blocks: List[Block]
    current_index: int = 0
    
    @property
    def is_finished(self):
        return self.current_index >= len(self.blocks)

    @property
    def current_block(self):
        if self.is_finished:
            return None
        return self.blocks[self.current_index]

# --- 解析器逻辑 ---

def parse_script(text: str) -> List[Block]:
    """
    将 Markdown 剧本解析为 Block 列表。
    简单规则：
    1. `> ` 开头 -> 对话 (DIALOGUE)
    2. `**角色**: ` 开头 -> 设定当前说话人
    3. `【交互提示】: ` -> 动作按钮 (ACTION)
    4. `【画面切出】` -> 结束/转场 (SYSTEM_TRANSITION)
    5. 其他文本 -> 旁白/描述 (NARRATIVE)
    """
    blocks = []
    lines = text.split('\n')
    
    current_speaker = None
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # 1. 识别说话人标记 "**老黑**:" 或 "**老黑** (状态):"
        speaker_match = re.match(r'\*\*(.+?)\*\*.*:', line)
        if speaker_match:
            potential_speaker = speaker_match.group(1)
            # 过滤掉元数据 Key，例如 "文件类型", "场景", "登场角色" 等
            if potential_speaker in ["文件类型", "场景", "登场角色", "画面"]:
                continue

            current_speaker = potential_speaker
            # 这一行本身可能不包含内容，或者包含第一句对话
            content_part = line.split(':', 1)[1].strip()
            if content_part:
                # 如果冒号后有内容，视为一句对话
                blocks.append(Block('DIALOGUE', content_part, speaker=current_speaker))
            continue
            
        # 2. 识别引用块 "> " (对话内容)
        if line.startswith('> '):
            content = line[2:].strip().strip('"')
            blocks.append(Block('DIALOGUE', content, speaker=current_speaker))
            continue
            
        # 3. 识别交互提示 "【交互提示】: [点击] 拾取"
        if '【交互提示】' in line:
            # 提取动作描述，例如 "点击 [爆炒]" -> "爆炒"
            # 简化处理：直接显示冒号后的内容作为按钮文本
            action_text = line.split(':', 1)[1].strip()
            blocks.append(Block('ACTION', action_text))
            continue
            
        # 4. 识别转场
        if '【画面切出】' in line or 'Logo 显现' in line:
            blocks.append(Block('SYSTEM_TRANSITION', 'END'))
            continue

        # 5. 忽略注释和分割线
        if line.startswith('#') or line.startswith('---') or line.startswith('**['):
            continue
            
        # 6. 剩下的作为旁白 (Narrative)
        blocks.append(Block('NARRATIVE', line))
        
    return blocks

def load_script_from_file(path: str) -> ScriptState:
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    blocks = parse_script(content)
    return ScriptState(blocks=blocks)