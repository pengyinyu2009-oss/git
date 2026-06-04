#!/usr/bin/env python3
"""整理开关电源 Markdown 文件格式"""

import re
import os
from pathlib import Path

SRC = Path("/Users/pengyinyu/重要备份/学习资料/开关电源/02-文档库")
OUT = SRC / "02-formatted"

OUT.mkdir(exist_ok=True)

def clean_text(text):
    """清理OCR残留、统一格式"""
    
    # 1. 移除 !! 页面分隔行（不管多少个）
    text = re.sub(r'^!+\s*$.', '', text, flags=re.MULTILINE)
    
    # 2. 移除 Page X / - X - 等纯页码行
    text = re.sub(r'^-{5,}\s*\d+\s*-{5,}$', '', text, flags=re.MULTILINE)
    text = re.sub(r'^Page\s*\d+\s*$', '', text, flags=re.MULTILINE | re.IGNORECASE)
    text = re.sub(r'^\d+\s*$', '', text, flags=re.MULTILINE)
    
    # 3. 移除 ▼ 和 ▲ 等箭头符号行（页面跳转标记）
    text = re.sub(r'^[\▲\▼\▼\◇\○\●\■\□\▶\◀]{1,3}\s*$', '', text, flags=re.MULTILINE)
    
    # 4. 移除零散的大块 !!!!!!!!! 等噪声行（不是段落内）
    text = re.sub(r'\n!{10,}\n', '\n', text)
    
    # 5. 移除连续多条空行，保留最多2个
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    # 6. 去除行首行尾空白
    lines = [line.strip() for line in text.splitlines()]
    text = '\n'.join(lines)
    
    # 7. 段落之间插入空行（单行段落后+空行）
    # 识别：中文段落（非标题、非列表项、非分割线）后换行
    result = []
    prev_was_para = False
    for line in text.splitlines():
        is_empty = (line.strip() == '')
        is_heading = line.startswith('#')
        is_list = re.match(r'^[\-\*]\s', line) or re.match(r'^\d+\.\s', line)
        is_hr = re.match(r'^-{3,}$', line.strip()) or re.match(r'^\*{3,}$', line.strip())
        is_blockquote = line.startswith('>')
        is_code = line.startswith('    ') or line.startswith('\t')
        
        if is_empty:
            result.append('')
            prev_was_para = False
        elif is_heading or is_list or is_hr or is_blockquote or is_code:
            if prev_was_para and result and result[-1] != '':
                result.append('')
            result.append(line)
            prev_was_para = False
        else:
            result.append(line)
            prev_was_para = True
    
    text = '\n'.join(result)
    
    # 8. 再次清理多余空行
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    return text.strip() + '\n'


def format_headings(text):
    """识别并规范化标题"""
    lines = text.splitlines()
    result = []
    
    for line in lines:
        stripped = line.strip()
        
        # 已经是以 # 开头的不动
        if stripped.startswith('#'):
            result.append(stripped)
            continue
        
        # 检测章标题: "第X章 ..." 或 "第 X 部分" 或 "Chapter X"
        ch_match = re.match(r'^第\s*([一二三四五六七八九十百千万\d]+)\s*章\s*[:：]?\s*(.*)$', stripped)
        if ch_match and len(stripped) < 60:
            result.append(f'## {stripped}')
            continue
        
        part_match = re.match(r'^第\s*([一二三四五六七八九十\d]+)\s*部分', stripped)
        if part_match and len(stripped) < 60:
            result.append(f'## {stripped}')
            continue
        
        chap_match = re.match(r'^Chapter\s+(\d+|[IVXLC]+)\s+[:\-]?\s*(.*)$', stripped, re.IGNORECASE)
        if chap_match and len(stripped) < 80:
            result.append(f'## {stripped}')
            continue
        
        # 检测节标题: "X.Y 标题" 或 "X.Y.Z 标题"
        sec_match = re.match(r'^(\d+\.)+\s+\S', stripped)
        if sec_match and len(stripped) < 80:
            # 已有标题的不要重复
            if not any(stripped.startswith('#') for s in result[-3:]):
                result.append(f'### {stripped}')
                continue
        
        # 检测小节: "X.Y 标题"
        subsec_match = re.match(r'^(\d+\.\d+)\s+(.+)$', stripped)
        if subsec_match and len(stripped) < 80:
            result.append(f'### {stripped}')
            continue
        
        # 检测小节: "X.Y.Z"
        subsub_match = re.match(r'^(\d+\.\d+\.\d+)\s+(.+)$', stripped)
        if subsub_match and len(stripped) < 80:
            result.append(f'#### {stripped}')
            continue
        
        result.append(line)
    
    return '\n'.join(result)


def format_lists(text):
    """识别并规范化列表"""
    lines = text.splitlines()
    result = []
    
    for line in lines:
        stripped = line.strip()
        
        # 检测无序列表: 各种符号开头
        bullet_match = re.match(r'^([●○■□▸▾◆▪︎\-\*])\s+(.*)$', stripped)
        if bullet_match and len(stripped) < 200:
            result.append(f'- {bullet_match.group(2)}')
            continue
        
        # 检测有序列表: "1. xxx" 或 "（1）xxx" 或 "① xxx"
        ordered_match = re.match(r'^（(\d+)）\s+(.*)$', stripped)
        if ordered_match and len(stripped) < 200:
            result.append(f'{ordered_match.group(1)}. {ordered_match.group(2)}')
            continue
        
        num_match = re.match(r'^(\d+)[\.、:：]\s+(.*)$', stripped)
        if num_match and len(stripped) < 200:
            # 排除已经是标题的行（可能有 "1.1 xxx" 格式的标题）
            if not re.match(r'^\d+\.\d', stripped):
                result.append(f'{num_match.group(1)}. {num_match.group(2)}')
                continue
        
        result.append(line)
    
    return '\n'.join(result)


def format_tables(text):
    """识别并尝试格式化表格"""
    lines = text.splitlines()
    result = []
    i = 0
    
    while i < len(lines):
        line = lines[i].strip()
        
        # 检测可能的表格行（包含 | 或多个 \t 分隔）
        if '|' in line or '\t' in line:
            table_lines = []
            # 收集连续的表格行
            while i < len(lines) and ('|' in lines[i] or '\t' in lines[i]):
                table_lines.append(lines[i].strip())
                i += 1
            
            if len(table_lines) >= 2:
                # 统一用 | 分隔
                normalized = []
                for tl in table_lines:
                    if '\t' in tl and '|' not in tl:
                        tl = ' | '.join(tl.split('\t'))
                    normalized.append(tl)
                
                # 检查是否是分隔行
                real_rows = [r for r in normalized if not re.match(r'^[\|\-\s:]+$', r)]
                if len(real_rows) >= 1:
                    # 简化表格：去掉多余空格
                    for row in normalized:
                        # 清理单元格内的多余空格
                        cleaned = ' | '.join(cell.strip() for cell in row.split('|'))
                        result.append(cleaned)
                    continue
        
        result.append(line)
        i += 1
    
    return '\n'.join(result)


def process_file(filepath):
    """处理单个文件"""
    print(f"  处理: {filepath.name}")
    
    with open(filepath, 'r', encoding='utf-8') as f:
        text = f.read()
    
    original_len = len(text)
    
    # 执行各项清理
    text = clean_text(text)
    text = format_tables(text)
    text = format_lists(text)
    text = format_headings(text)
    
    # 确保文件开头有标题
    lines = text.splitlines()
    if lines and not lines[0].startswith('#'):
        # 在第一行插入文件标题
        title = filepath.stem.replace('_', ' ')
        text = f'# {title}\n\n{text}'
    
    cleaned_len = len(text)
    saved = original_len - cleaned_len
    
    out_path = OUT / filepath.name
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(text)
    
    print(f"    {filepath.name}: {original_len//1024}KB → {cleaned_len//1024}KB (清理 {saved//1024}KB)")
    return out_path


def main():
    files = sorted(SRC.glob("*.md"))
    print(f"找到 {len(files)} 个 Markdown 文件，开始整理...\n")
    
    for f in files:
        try:
            process_file(f)
        except Exception as e:
            print(f"  ❌ {f.name}: {e}")
    
    print(f"\n✅ 完成！输出目录: {OUT}")


if __name__ == '__main__':
    main()
