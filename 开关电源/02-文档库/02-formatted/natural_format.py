#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自然格式化：在句子结束处（句号、问号、感叹号）断行
保持句子完整性，只添加段落分隔空行
"""

import re

def split_at_sentence_end(text, max_len=150):
    """在句子结束处断行"""
    chinese_count = len(re.findall(r'[\u4e00-\u9fff]', text))
    if chinese_count <= max_len:
        return [text]
    
    result = []
    chars = list(text)
    current = []
    current_chinese = 0
    
    # 句末标点
    end_marks = ['。', '！', '？', '；', '：']
    # 辅助断点
    soft_marks = ['，', '、', '）', '】', '"', '"']
    
    for char in chars:
        current.append(char)
        if re.match(r'[\u4e00-\u9fff]', char):
            current_chinese += 1
        
        # 检查是否到达最大长度
        if current_chinese >= max_len:
            # 向前找断点
            best_pos = -1
            for j in range(len(current) - 1, max(0, len(current) - 60), -1):
                if current[j] in end_marks + soft_marks:
                    best_pos = j + 1
                    break
            
            if best_pos > max_len * 0.6:
                result.append(''.join(current[:best_pos]))
                current = current[best_pos:]
                current_chinese = len(re.findall(r'[\u4e00-\u9fff]', ''.join(current)))
            elif len(current) > max_len * 1.3:
                # 强制在分号或逗号处断行
                for j in range(len(current) - 1, max(0, len(current) - 30), -1):
                    if current[j] in ['，', '；', '：']:
                        best_pos = j + 1
                        break
                if best_pos > 0:
                    result.append(''.join(current[:best_pos]))
                    current = current[best_pos:]
                    current_chinese = len(re.findall(r'[\u4e00-\u9fff]', ''.join(current)))
    
    if current:
        result.append(''.join(current))
    
    return result

def process_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    lines = content.split('\n')
    result = []
    
    for line in lines:
        stripped = line.strip()
        
        if not stripped:
            result.append('')
            continue
        
        # 特殊行保留
        if (stripped.startswith('```') or stripped.startswith('#') or 
            stripped.startswith('**') or stripped.startswith('|') or
            stripped.startswith('![')):
            result.append(line)
            result.append('')
            continue
        
        chinese_count = len(re.findall(r'[\u4e00-\u9fff]', stripped))
        
        if chinese_count > 150:
            parts = split_at_sentence_end(line, max_len=150)
            for part in parts:
                if part.strip():
                    result.append(part)
                    result.append('')
        else:
            result.append(line)
            result.append('')
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write('\n'.join(result))
    
    with open(filepath, 'r', encoding='utf-8') as f:
        final = f.read()
    
    long_count = sum(1 for l in final.split('\n') 
                    if len(re.findall(r'[\u4e00-\u9fff]', l)) > 150)
    
    print(f"{filepath}: {long_count} 超150汉字行")

for f in ['LLC开关电源设计_上册.md', 'LLC开关电源设计_下册.md', '反激开关电源.md']:
    process_file(f)
