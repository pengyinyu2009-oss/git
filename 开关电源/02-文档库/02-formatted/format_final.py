import re
import os

def format_video_transcript(input_path, output_path):
    """最终格式化版本"""
    
    with open(input_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 移除所有广告横幅和版权信息
    ad_patterns = [
        r'录播视频教程，网络直播课程，图文带学课程，线下培训[课]?',
        r'开关电源系列、硬件电路系列、马达驱动系列、单片机系列、EMC 系列、PCB 系列、电机本体系列、.*系列',
        r'张天实战电子',
        r'鲜.*实战电子',
        r'弗天实战电子',
        r'全.*实战电子',
        r'僧.*实战电子',
        r'本内容未经允许禁止.*所有',
        r'内部资料学习专用',
        r'线上班上课记录',
        r'作者\s*;?\s*效城坚',
        r'作者\s*;?\s*张飞',
        r'鲜 半厌实怀电子',
        r'全 并实上电子',
        r'弗天实战电子',
        r'wa\s*te',
        r'蝇.*鲜',
        r'wa.*ET',
        r'僵\).*实战电子',
        r'开其电源系列',
        r'镭.*实战电子',
        r'站.*实战电子',
        r'鲜.*站实战电子',
        r'鲜.*灰实战电子',
        r'鲜.*划式实战电子',
        r'僧.*划式实战电子',
        r'僧.*划式实线电子',
        r'镭.*划式实上电子',
        r'僧 理工实上电子',
        r'ee\s*鲜',
        r'鲜 间开实战电子',
        r'僧.*理工实战电子',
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
        r'Di\s*利用反激',
        r'人|2|',
        r'人2|',
        r'二.*式下',
        r'人下',
        r'te\s*FTon',
        r'汪',
        r'如全',
        r'四全',
        r'eo\s*ee',
        r'ee\s*ee',
        r'全 CC',
        r'DCM工作各式',
        r'二\s*orVbus',
        r'1\s*Vt',
        r'1DCM工',
        r'FTon',
        r'Tof',
        r'Ton\|',
        r'1\s*FTon',
        r'二Toff',
        r'Tofr',
        r'加1',
        r'四FTon',
        r'一一To',
        r'一一Tof',
        r'一一一To',
        r'一一一Tof',
        r'Tt\|',
        r'1\s*\|',
        r'\|',
        r'\[\s*\|',
        r'\|',
        r'\|\s*1',
        r'1\s*\|',
        r'1信人',
        r'1FTon',
        r'\|\s*\|',
        r'1\[',
        r'\[',
        r'\|',
        r'有\s*\|',
        r'有 站',
        r'1DCM',
        r'DCM工',
        r'ee1',
        r'1\[',
        r'\[',
        r'\[\s*1',
        r'1\[',
        r'\[\s*\]',
        r'\[',
        r'1信',
        r'FTon:',
        r'Tof-:',
        r'FTon二',
        r'Tor',
        r'人 下',
        r'te',
        r'录揪视烦教程',
        r'录盘视频教程',
        r'问：\s*$',
        r'答：\s*$',
        r'问答：\s*$',
        r'答',
    ]
    
    for pattern in ad_patterns:
        content = re.sub(pattern, '', content)
    
    # 清理残留的噪声字符
    content = re.sub(r'\s+', ' ', content)
    content = re.sub(r'\n{3,}', '\n\n', content)
    
    # 按行处理
    lines = content.split('\n')
    formatted_lines = []
    current_paragraph = []
    
    for line in lines:
        line = line.strip()
        
        # 跳过非常短的行
        if len(line) < 5:
            if current_paragraph:
                paragraph_text = ''.join(current_paragraph)
                if len(paragraph_text) > 40:
                    formatted_lines.append(paragraph_text)
                current_paragraph = []
            continue
        
        # 跳过纯数字行（页码）
        if re.match(r'^\d+$', line):
            if current_paragraph:
                paragraph_text = ''.join(current_paragraph)
                if len(paragraph_text) > 40:
                    formatted_lines.append(paragraph_text)
                current_paragraph = []
            continue
        
        # 跳过包含大量噪声的行
        noise_ratio = sum(1 for c in line if c in '，。、；：') / max(len(line), 1)
        if noise_ratio > 0.5 and len(line) < 20:
            continue
        
        # 合并短行
        if len(line) < 100:
            if current_paragraph and len(current_paragraph[-1]) > 0:
                last = current_paragraph[-1]
                if last[-1] in '。！？；：' and len(''.join(current_paragraph)) > 60:
                    paragraph_text = ''.join(current_paragraph)
                    formatted_lines.append(paragraph_text)
                    current_paragraph = []
        
        current_paragraph.append(line)
        
        # 段落足够长就输出
        if len(''.join(current_paragraph)) > 200:
            paragraph_text = ''.join(current_paragraph)
            formatted_lines.append(paragraph_text)
            current_paragraph = []
    
    # 处理最后一段
    if current_paragraph:
        paragraph_text = ''.join(current_paragraph)
        if len(paragraph_text) > 40:
            formatted_lines.append(paragraph_text)
    
    # 合并相邻短段落
    merged_lines = []
    for line in formatted_lines:
        line = line.strip()
        if not line or len(line) < 10:
            continue
        if merged_lines and len(line) < 120:
            prev = merged_lines[-1]
            if len(prev) > 0 and prev[-1] not in '。！？；：':
                merged_lines[-1] = prev + line
                continue
        merged_lines.append(line)
    
    # 清理残留的OCR噪声
    final_lines = []
    for line in merged_lines:
        # 移除行首尾的噪声字符
        line = re.sub(r'^[^\u4e00-\u9fa5a-zA-Z]+', '', line)
        line = re.sub(r'[^\u4e00-\u9fa5a-zA-Z]+$', '', line)
        line = line.strip()
        if len(line) > 30:
            final_lines.append(line)
    
    # 移除连续空行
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
