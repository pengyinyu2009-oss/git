#!/usr/bin/env python3
"""
深度格式化开关电源 Markdown 文件
清理: 页面分隔符、页码噪声、混合内容、残留标记
规范化: 标题层级、列表、段落格式
"""

import re
from pathlib import Path

SRC = Path("/Users/pengyinyu/重要备份/学习资料/开关电源/02-文档库")
OUT = SRC / "02-formatted"
OUT.mkdir(exist_ok=True)


# ───────────────────────────────────────────────
# 第一阶段: 原始文本清理
# ───────────────────────────────────────────────
def phase1_clean_raw(text):
    """去除原始OCR残留"""

    # 1. 移除独立的 !! 页面分隔行
    text = re.sub(r'^(！{3,}|!{3,}|＝{3,})\s*$', '', text, flags=re.MULTILINE)

    # 2. 移除 ~~~ 噪声行
    text = re.sub(r'^~{5,}\s*$', '', text, flags=re.MULTILINE)

    # 3. 移除 ▼/▲/◇ 等单符号行
    text = re.sub(r'^[\▲\▼\◇\○\●\■\□\▶\◀]{1,5}\s*$', '', text, flags=re.MULTILINE)

    # 4. 移除纯页码行: "Page X", "第 X 页", "X", "—— X ——"
    text = re.sub(r'^-{3,10}\s*\d+\s*-{3,10}$', '', text, flags=re.MULTILINE)
    text = re.sub(r'^Page\s*\d+\s*$', '', text, flags=re.MULTILINE | re.IGNORECASE)
    text = re.sub(r'^\d{1,3}\s*$', '', text, flags=re.MULTILINE)  # 纯数字行

    # 5. 移除 "广告" 侵权声明行（重复出现）
    text = re.sub(
        r'^(未经允许|未经许可|版权所有|盗版侵权|本内容|广告匆扰|录播视鼎|录盘视频|网络直播|图文带学|线下培训).{0,30}$',
        '', text, flags=re.MULTILINE
    )
    text = re.sub(
        r'^(.@张飞电子|@张飞电子|张天实战电子|弗天实战电子).{0,30}$',
        '', text, flags=re.MULTILINE
    )
    # 微信公众号行
    text = re.sub(
        r'^.+?(微信公众号|微信公众平台|二维码|扫码关注).+?$',
        '', text, flags=re.MULTILINE
    )
    # 海量电子书广告行
    text = re.sub(
        r'^.+?(海量电源技术电子书|等你下载|实战电邓|图灵网站|图灵电子).+?$',
        '', text, flags=re.MULTILINE
    )

    # 6. 移除封面页乱码行（只保留含中文的行，删除纯乱码）
    lines = text.splitlines()
    cleaned_lines = []
    for line in lines:
        s = line.strip()
        # 跳过: 纯乱码（不含中文和常见ASCII词）
        if s and not re.search(r'[\u4e00-\u9fff]', s) and not re.search(r'[a-zA-Z]{3,}', s):
            # 全是标点/数字/乱码
            if not re.search(r'(精通|开关|电源|设计|基础|电子|电路|原理|分析|技术|第|章)', s):
                continue
        cleaned_lines.append(line)
    text = '\n'.join(cleaned_lines)

    # 7. 移除连续多条空行
    text = re.sub(r'\n{3,}', '\n\n', text)

    return text


# ───────────────────────────────────────────────
# 第二阶段: 页面混合内容（页眉/页脚混入正文）
# ───────────────────────────────────────────────
def phase2_page_noise(text):
    """清理页眉/页脚混入正文造成的噪声"""

    lines = text.splitlines()
    result = []

    for line in lines:
        s = line.strip()

        # 跳过空行
        if not s:
            result.append('')
            continue

        # ── Pattern 1: "N 第X章 ..."  纯页码 + 章节名（无正文）
        # e.g. "2 第1章 开关电源的基本原理"
        m1 = re.match(r'^(\d+)\s+第[一二三四五六七八九十百千万\d]+章.{0,30}$', s)
        if m1 and len(s) < 60:
            # 纯噪声（无正文内容）
            continue

        # ── Pattern 2: 开头页码 + 章节名 + 结尾页码（无正文）
        # e.g. '44 "第2章 DC-DC 变换器设计与磁学基础'
        m2 = re.match(r'^\d+\s+[""\'\"]?第[一二三四五六七八九十百千万\d]+章.{0,60}$', s)
        if m2 and len(s) < 70:
            continue

        # ── Pattern 3: 残留的页码标记（.pe N, .pp N, .ee N）
        # 清理行尾的 .pe N, .pp N, .ee N 等页码标记
        cleaned = re.sub(r'\s+(\.pe|\.pp|\.ee|\.peee)\s+\d+\s*$', '', s)
        # 清理行尾的数字页码
        cleaned = re.sub(r'\s+\d{1,4}\s*$', '', cleaned)
        # 清理末尾乱码（连续非中文/非ASCII词）
        cleaned = re.sub(r'\s+[a-z]{3,}\s+\d+\s*$', '', cleaned)
        result.append(cleaned)
        continue

    return '\n'.join(result)


# ───────────────────────────────────────────────
# 第三阶段: 识别并转换标题
# ───────────────────────────────────────────────
def phase3_headings(text):
    """识别章节标题并转换为 Markdown 标题"""
    lines = text.splitlines()
    result = []

    i = 0
    while i < len(lines):
        line = lines[i]
        s = line.strip()

        # 已经是 Markdown 标题的保留
        if s.startswith('#'):
            result.append(s)
            i += 1
            continue

        # ── 跳过纯噪声
        if not s or len(s) < 3:
            result.append(s)
            i += 1
            continue

        converted = False

        # ── 第X章 标题（最优先）
        ch = re.match(r'^第\s*([一二三四五六七八九十百千万\d]+)\s*章\s*[:：]?\s*(.*)$', s)
        if ch:
            title_text = ch.group(2).strip()
            # 清理标题后面的残留页码
            title_text = re.sub(r'\s+\.pe\s*\d+\s*$', '', title_text)
            title_text = re.sub(r'\s+\d{1,4}\s*$', '', title_text)
            title_text = re.sub(r'\s+[a-z]{2,}\s+\d+\s*$', '', title_text)
            title_text = title_text.strip('。：: ')
            if title_text:
                result.append(f'## 第{ch.group(1)}章 {title_text}')
            else:
                result.append(f'## 第{ch.group(1)}章')
            converted = True

        # ── Chapter X 英文章标题
        elif re.match(r'^Chapter\s+(\d+|[IVXLC]+)\s*[:\-]?\s*(.*)$', s, re.IGNORECASE):
            m = re.match(r'^Chapter\s+(\d+|[IVXLC]+)\s*[:\-]?\s*(.*)$', s, re.IGNORECASE)
            result.append(f"## Chapter {m.group(1)}: {m.group(2).strip()}")
            converted = True

        # ── 节标题: "X.Y 标题"
        elif re.match(r'^(\d+\.\d+)\s+(.+)$', s) and len(s) < 100:
            m = re.match(r'^(\d+\.\d+)\s+(.+)$', s)
            title_text = m.group(2).strip()
            title_text = re.sub(r'\s+\.pe\s*\d+\s*$', '', title_text)
            title_text = re.sub(r'\s+\d{1,4}\s*$', '', title_text)
            result.append(f'### {m.group(1)} {title_text}')
            converted = True

        # ── 小节: "X.Y.Z 标题"
        elif re.match(r'^(\d+\.\d+\.\d+)\s+(.+)$', s) and len(s) < 100:
            m = re.match(r'^(\d+\.\d+\.\d+)\s+(.+)$', s)
            title_text = m.group(2).strip()
            title_text = re.sub(r'\s+\.pe\s*\d+\s*$', '', title_text)
            title_text = re.sub(r'\s+\d{1,4}\s*$', '', title_text)
            result.append(f'#### {m.group(1)} {title_text}')
            converted = True

        # ── 目录条目: "X.Y 标题 ... N"  清理尾部页码
        elif re.match(r'^(\d+\.\d+)\s+\S.*?\s{2,}\d+\s*$', s) or \
             re.match(r'^(\d+\.\d+)\s+\S.*?\.pe\s*\d+\s*$', s):
            # 目录行，清理后保留
            cleaned = re.sub(r'\s+\.{2,}\s*\d+\s*$', '', s)  # ... 108
            cleaned = re.sub(r'\s+\.pe\s*\d+\s*$', '', cleaned)
            cleaned = re.sub(r'\s+\d{1,4}\s*$', '', cleaned)
            if cleaned.strip():
                result.append(cleaned)
            converted = True

        if not converted:
            result.append(line)

        i += 1

    return '\n'.join(result)


# ───────────────────────────────────────────────
# 第四阶段: 列表和段落格式
# ───────────────────────────────────────────────
def phase4_formatting(text):
    """规范化列表和段落"""
    lines = text.splitlines()
    result = []
    prev_empty = True

    for line in lines:
        s = line.strip()

        # 空行原样保留
        if not s:
            result.append('')
            prev_empty = True
            continue

        # 已经是标题
        if s.startswith('#'):
            if not prev_empty:
                result.append('')
            result.append(s)
            prev_empty = False
            continue

        # 无序列表
        bullet = re.match(r'^([●○■□▸▾◆▪︎])\s+(.*)$', s)
        if bullet:
            if not prev_empty:
                result.append('')
            result.append(f'- {bullet.group(2)}')
            prev_empty = False
            continue

        # 有序列表: "① xxx" 或 "（1）xxx"
        ord1 = re.match(r'^([①②③④⑤⑥⑦⑧⑨⑩])\s+(.*)$', s)
        if ord1:
            if not prev_empty:
                result.append('')
            result.append(f'- {ord1.group(2)}')
            prev_empty = False
            continue

        ord2 = re.match(r'^（(\d+)）\s+(.*)$', s)
        if ord2:
            if not prev_empty:
                result.append('')
            result.append(f'{ord2.group(1)}. {ord2.group(2)}')
            prev_empty = False
            continue

        # 纯数字开头的列表（排除已经是标题的行）
        num = re.match(r'^(\d+)\.\s+(.*\S)$', s)
        if num and len(s) < 200 and not re.match(r'^\d+\.\d', s):
            if not prev_empty:
                result.append('')
            result.append(f'{num.group(1)}. {num.group(2)}')
            prev_empty = False
            continue

        # 引用块
        if s.startswith('>'):
            result.append(line)
            prev_empty = False
            continue

        # 代码块
        if s.startswith('    ') or s.startswith('\t'):
            result.append(line)
            prev_empty = False
            continue

        # 分隔线
        if re.match(r'^-{3,}$', s) or re.match(r'^\*{3,}$', s):
            if not prev_empty:
                result.append('')
            result.append('---')
            result.append('')
            prev_empty = True
            continue

        # 普通段落
        result.append(s)
        prev_empty = False

    # 清理末尾连续空行
    while result and result[-1] == '':
        result.pop()

    return '\n'.join(result) + '\n'


def process_file(filepath):
    print(f"  → {filepath.name}", end='', flush=True)

    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
        text = f.read()

    orig_len = len(text)

    text = phase1_clean_raw(text)
    text = phase2_page_noise(text)
    text = phase3_headings(text)
    text = phase4_formatting(text)

    # 文件头确保有标题
    lines = text.splitlines()
    if lines and not lines[0].startswith('#'):
        title = filepath.stem.replace('_', ' ').replace('-', ' ')
        lines = [f'# {title}', ''] + lines
        text = '\n'.join(lines)

    # 确保有来源注释
    has_source = any('来源' in l for l in text.splitlines()[:10])
    if not has_source:
        lines = text.splitlines()
        lines.insert(2, f'\n> 来源: {filepath.name.replace(".md", "")}\n')
        text = '\n'.join(lines)

    out_path = OUT / filepath.name
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(text)

    saved = orig_len - len(text)
    print(f"  {orig_len//1024}KB → {len(text)//1024}KB (清理 {saved//1024}KB)")
    return out_path


def main():
    files = sorted(SRC.glob("*.md"))
    print(f"找到 {len(files)} 个 Markdown 文件，开始深度整理...\n")

    for f in files:
        try:
            process_file(f)
        except Exception as e:
            print(f"  ❌ {f.name}: {e}")

    print(f"\n✅ 完成！输出目录: {OUT}")


if __name__ == '__main__':
    main()
