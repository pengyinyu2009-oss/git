import re
import os

def format_video_transcript(input_path, output_path):
    """更彻底地格式化视频课程转录文件"""
    
    with open(input_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 第一步：移除所有广告横幅
    ad_patterns = [
        r'录播视频教程，网络直播课程，图文带学课程，线下培训[课]?',
        r'开关电源系列、硬件电路系列、马达驱动系列、单片机系列、EMC 系列、PCB 系列、电机本体系列、.*系列',
        r'张天实战电子',
        r'鲜.开实战电子',
        r'弗天实战电子',
        r'全.*实战电子',
        r'僧.*实战电子',
        r'张.*实战电子',
        r'wa\s*te',
        r'鲜.*站实战电子',
        r'鲜.*灰实战电子',
        r'镭.*实战电子',
        r'蝇.*鲜',
        r'wa.*ET',
        r'站.*实战电子',
        r'镭.*站实战电子',
        r'鲜.*划式实战电子',
        r'镭.*划式实上电子',
        r'僧.*划式实战电子',
        r'僧.*划式实线电子',
        r'僵\).*实战电子',
        r'全.*划式实战电子',
        r'开关电源系列.*系列',
        r'本内容未经允许禁止.*所有',
    ]
    
    for pattern in ad_patterns:
        content = re.sub(pattern, '', content)
    
    # 第二步：按行处理
    lines = content.split('\n')
    formatted_lines = []
    current_paragraph = []
    
    for line in lines:
        line = line.strip()
        
        # 跳过版权声明
        if '本内容未经允许禁止' in line or '版权归' in line:
            continue
        
        # 跳过非常短的行
        if len(line) < 3:
            if current_paragraph:
                paragraph_text = ''.join(current_paragraph)
                if len(paragraph_text) > 30:
                    formatted_lines.append(paragraph_text)
                current_paragraph = []
            continue
        
        # 跳过页码
        if re.match(r'^\d+$', line):
            if current_paragraph:
                paragraph_text = ''.join(current_paragraph)
                if len(paragraph_text) > 30:
                    formatted_lines.append(paragraph_text)
                current_paragraph = []
            continue
        
        # 合并短行
        if len(line) < 80:
            # 检查是否以标点结尾，可以作为完整句子
            if current_paragraph and len(current_paragraph[-1]) > 0:
                last = current_paragraph[-1]
                if last[-1] in '。！？；：' and len(''.join(current_paragraph)) > 50:
                    paragraph_text = ''.join(current_paragraph)
                    formatted_lines.append(paragraph_text)
                    current_paragraph = []
                    continue
        
        current_paragraph.append(line)
        
        # 段落足够长就输出
        if len(''.join(current_paragraph)) > 180:
            paragraph_text = ''.join(current_paragraph)
            formatted_lines.append(paragraph_text)
            current_paragraph = []
    
    # 处理最后一段
    if current_paragraph:
        paragraph_text = ''.join(current_paragraph)
        if len(paragraph_text) > 30:
            formatted_lines.append(paragraph_text)
    
    # 第三步：合并相邻短段落
    merged_lines = []
    for line in formatted_lines:
        line = line.strip()
        if not line:
            continue
        if merged_lines and len(line) < 100:
            prev = merged_lines[-1]
            if len(prev) > 0 and prev[-1] not in '。！？；：':
                merged_lines[-1] = prev + line
                continue
        merged_lines.append(line)
    
    # 第四步：清理段落内容
    final_lines = []
    for line in merged_lines:
        # 清理残留的广告词
        line = re.sub(r'鲜|站|划|灰|天|实战电子', '', line)
        line = line.strip()
        if len(line) > 20:
            final_lines.append(line)
    
    # 第五步：移除连续空行
    result = []
    prev_empty = False
    for line in final_lines:
        is_empty = not line.strip()
        if is_empty:
            if not prev_empty:
                result.append('')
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
    if os.path.exists(input_path):
        print(f"处理: {f}")
        format_video_transcript(input_path, input_path)
        print(f"  完成: {f}")
    else:
        print(f"  文件不存在: {f}")

print("\n所有文件处理完成！")
