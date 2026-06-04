import re
import os

def format_video_transcript(input_path, output_path):
    """格式化视频课程转录文件"""
    
    with open(input_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    lines = content.split('\n')
    formatted_lines = []
    current_paragraph = []
    
    # 广告横幅模式
    ad_pattern = re.compile(r'^录播.*?(?:网络直播|线下培训).*$', re.MULTILINE)
    
    for line in lines:
        line = line.strip()
        
        # 跳过广告横幅
        if ad_pattern.match(line):
            if current_paragraph:
                paragraph_text = ''.join(current_paragraph)
                if len(paragraph_text) > 20:  # 只保留有实质内容的段落
                    formatted_lines.append(paragraph_text)
                current_paragraph = []
            continue
        
        # 跳过目录行和空行
        if re.match(r'^(第\s*\d+\s*堂?课|[0-9]+$|目录)', line):
            if current_paragraph:
                paragraph_text = ''.join(current_paragraph)
                if len(paragraph_text) > 20:
                    formatted_lines.append(paragraph_text)
                current_paragraph = []
            formatted_lines.append('')  # 空行作为分隔
            continue
        
        # 跳过版权声明
        if '本内容未经允许禁止' in line or '版权归' in line:
            continue
        
        # 跳过非常短的行（可能是OCR噪声）
        if len(line) < 5:
            continue
        
        # 合并短行
        if len(line) < 60:
            # 检查是否是句子的延续
            if current_paragraph:
                last_para = current_paragraph[-1]
                # 如果上一段以标点结尾，说明是完整句子
                if last_para and len(last_para) > 0 and last_para[-1] in '。！？；':
                    paragraph_text = ''.join(current_paragraph)
                    if len(paragraph_text) > 20:
                        formatted_lines.append(paragraph_text)
                    current_paragraph = []
        
        current_paragraph.append(line)
        
        # 如果当前段落足够长，合并它
        if len(''.join(current_paragraph)) > 150:
            paragraph_text = ''.join(current_paragraph)
            formatted_lines.append(paragraph_text)
            current_paragraph = []
    
    # 处理最后一段
    if current_paragraph:
        paragraph_text = ''.join(current_paragraph)
        if len(paragraph_text) > 20:
            formatted_lines.append(paragraph_text)
    
    # 进一步处理：合并相邻的短段落
    merged_lines = []
    for line in formatted_lines:
        if merged_lines and len(line) < 80 and not line.startswith('#') and line.strip():
            # 尝试与前一段合并
            prev = merged_lines[-1]
            if len(prev) > 0 and prev[-1] not in '。！？；：':
                merged_lines[-1] = prev + line
                continue
        merged_lines.append(line)
    
    # 移除连续的空行
    result = []
    prev_empty = False
    for line in merged_lines:
        is_empty = not line.strip()
        if is_empty:
            if not prev_empty:
                result.append(line)
            prev_empty = True
        else:
            result.append(line)
            prev_empty = False
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write('\n\n'.join(result))

# 处理三个视频转录文件
base_dir = '/Users/pengyinyu/重要备份/学习资料/开关电源/02-文档库/02-formatted'
files = [
    'LLC开关电源设计_上册.md',
    'LLC开关电源设计_下册.md', 
    '反激开关电源.md'
]

for f in files:
    input_path = os.path.join(base_dir, f)
    output_path = os.path.join(base_dir, f)
    if os.path.exists(input_path):
        print(f"处理: {f}")
        format_video_transcript(input_path, output_path)
        print(f"  完成: {f}")
    else:
        print(f"  文件不存在: {f}")

print("\n所有文件处理完成！")
