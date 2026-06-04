#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单格式化：只在自然段落处添加空行，不拆分句子
"""

import re

def process_file(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    lines = content.split('\n')
    result = []
    
    for i, line in enumerate(lines):
        stripped = line.strip()
        
        # 空行保留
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
        
        # 检查是否是问答格式（问: ...）
        if re.match(r'^问[：:]\s*', stripped) or re.match(r'^答[：:]\s*', stripped):
            result.append(line)
            result.append('')
            continue
        
        result.append(line)
    
    # 在连续非空行后添加一个空行（形成段落分隔）
    output = []
    for i, line in enumerate(result):
        output.append(line)
        # 如果当前行非空，且下一行也是非空行，则在中间添加空行
        if line.strip() and i + 1 < len(result) and result[i + 1].strip():
            # 检查当前行是否以句末标点结尾
            if line and line[-1] in '。！？；':
                output.append('')
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write('\n'.join(output))
    
    print(f"已处理: {filepath}")

for f in ['LLC开关电源设计_上册.md', 'LLC开关电源设计_下册.md', '反激开关电源.md']:
    process_file(f)
