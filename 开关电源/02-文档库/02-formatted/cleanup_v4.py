import re
import os

def cleanup_text(text):
    """深度清理文本"""
    
    # 移除所有广告横幅
    ad_patterns = [
        r'录播视频教程，网络直播课程，图文带学课程，线下培训[课]?',
        r'开关电源系列、硬件电路系列、马达驱动系列、单片机系列、EMC 系列、PCB 系列、电机本体系列、.*',
        r'张天实战电子',
        r'鲜.*实战电子',
        r'弗天实战电子',
        r'全.*实战电子',
        r'僧.*实战电子',
        r'内部资料学习专用',
        r'线上班上课记录',
        r'作者\s*;?\s*.*坚',
        r'本内容未经允许禁止.*所有',
        r'wa\s*te',
        r'蝇.*',
        r'wa.*ET',
        r'僵\).*',
        r'ee\s*鲜',
        r'镭.*',
        r'站.*实战电子',
        r'鲜.*站',
        r'鲜.*灰',
        r'鲜.*划',
        r'僧.*划',
        r'僧.*理工',
        r'理工.*电子',
        r'mm\s*Di\s*MeFT',
        r'CI\s*D',
        r'va\s*BDI',
        r'Yo=下',
        r'-十二',
        r'RI上',
        r'D\s*Trans',
        r'Vo\s*上',
        r'Vin\s*\|',
        r'Yo5',
        r'@-\s*\+\+',
        r'R\s*\|',
        r'!二Ci',
        r'Trans\s*性',
        r'性QI',
        r'ds寄生电容',
        r'ws',
        r'Di\s*利用',
    ]
    
    for pattern in ad_patterns:
        text = re.sub(pattern, '', text)
    
    return text

def smart_merge_lines(lines):
    """智能合并断行"""
    paragraphs = []
    current = []
    
    for line in lines:
        line = line.strip()
        if not line or len(line) < 2:
            if current:
                text = ''.join(current)
                if len(text) > 30:
                    paragraphs.append(text)
                current = []
            continue
        
        # 跳过页码
        if re.match(r'^\d+$', line) and len(line) < 5:
            if current:
                text = ''.join(current)
                if len(text) > 30:
                    paragraphs.append(text)
                current = []
            continue
        
        # 判断是否应该结束当前段落
        if current:
            last = current[-1]
            # 如果上一段以句号/问号/感叹号结尾，且当前行短于阈值，认为是新句子
            if len(last) > 5 and last[-1] in '。！？；' and len(line) < 80:
                # 检查这是否是一个独立的问答
                if re.match(r'^[问答]:', line):
                    text = ''.join(current)
                    if len(text) > 30:
                        paragraphs.append(text)
                    current = [line]
                    continue
                else:
                    text = ''.join(current)
                    if len(text) > 30:
                        paragraphs.append(text)
                    current = []
        
        current.append(line)
    
    if current:
        text = ''.join(current)
        if len(text) > 30:
            paragraphs.append(text)
    
    return paragraphs

def merge_short_paragraphs(paragraphs):
    """合并过短的段落"""
    merged = []
    buffer = ""
    
    for para in paragraphs:
        if len(para) < 50:
            # 尝试与前一段合并
            if merged:
                last = merged[-1]
                if len(last) > 20 and last[-1] not in '。！？；：':
                    merged[-1] = last + para
                    continue
            buffer += para
        else:
            if buffer:
                # 合并累积的短段落
                if merged:
                    merged[-1] += buffer
                else:
                    merged.append(buffer)
                buffer = ""
            merged.append(para)
    
    if buffer and merged:
        merged[-1] += buffer
    elif buffer:
        merged.append(buffer)
    
    return merged

def format_video_file(input_path):
    """格式化视频转录文件"""
    
    with open(input_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 深度清理
    content = cleanup_text(content)
    
    # 按行处理
    lines = content.split('\n')
    
    # 智能合并断行
    paragraphs = smart_merge_lines(lines)
    
    # 合并短段落
    paragraphs = merge_short_paragraphs(paragraphs)
    
    # 最终清理
    final = []
    for p in paragraphs:
        # 清理残留噪声
        p = re.sub(r'^\s*[\|,。，、]+', '', p)
        p = re.sub(r'[\|,。，、]+\s*$', '', p)
        p = re.sub(r'\s+', ' ', p)
        p = p.strip()
        if len(p) > 25:
            final.append(p)
    
    # 组装最终内容
    # 保留标题部分
    result_lines = []
    title_found = False
    source_line = ""
    
    for line in final:
        if not title_found and ('开关电源设计' in line or 'LLC' in line or '反激' in line):
            result_lines.append("# " + line.split('来源')[0].strip())
            title_found = True
            if '来源' in line:
                source_line = "> 来源: xxx.pdf"
                result_lines.append(source_line)
            result_lines.append("")
            result_lines.append("---")
            result_lines.append("")
            continue
        result_lines.append(line)
    
    return '\n\n'.join(result_lines)

# 处理文件
base_dir = '/Users/pengyinyu/重要备份/学习资料/开关电源/02-文档库/02-formatted'
files = ['LLC开关电源设计_上册.md', 'LLC开关电源设计_下册.md', '反激开关电源.md']

for f in files:
    path = os.path.join(base_dir, f)
    if os.path.exists(path):
        print(f"处理: {f}")
        result = format_video_file(path)
        with open(path, 'w', encoding='utf-8') as out:
            out.write(result)
        print(f"  完成")
    else:
        print(f"  文件不存在: {f}")

print("\n处理完成！")
