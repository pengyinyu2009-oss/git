#!/usr/bin/env python3
"""OCR批量转换扫描版PDF"""
import subprocess, sys, os, re
from pathlib import Path

# 路径配置
PDF_DIR = Path.home() / "重要备份/学习资料/开关电源/书"
OUT_DIR = Path.home() / "重要备份/学习资料/开关电源/02-文档库"
TMP_DIR = Path.home() / "重要备份/学习资料/开关电源/tmp"
TESSERACT = "/opt/homebrew/bin/tesseract"

sys.path.insert(0, '/Users/pengyinyu/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/lib/python3.11/site-packages')
import fitz

os.makedirs(TMP_DIR, exist_ok=True)

# 需要清理的噪音
NOISE_PATTERNS = [
    r'张飞实战电子',
    r'www\.zhangfeidz\.com',
    r'广告勿扰',
    r'电源研发精英圈',
    r'dianyuankaifa',
]

def clean_text(text):
    lines = text.split('\n')
    cleaned = []
    for line in lines:
        line = line.strip()
        if not line: continue
        is_noise = False
        for p in NOISE_PATTERNS:
            if re.search(p, line):
                is_noise = True
                break
        if not is_noise and len(line) > 2:
            cleaned.append(line)
    return '\n\n'.join(cleaned)

def ocr_page(pdf_path, page_num, out_dir):
    """OCR单页"""
    doc = fitz.open(str(pdf_path))
    page = doc[page_num]
    
    # 转图片
    mat = fitz.Matrix(2, 2)
    pix = page.get_pixmap(matrix=mat)
    img_path = out_dir / f"page_{page_num:04d}.png"
    pix.save(str(img_path))
    doc.close()
    
    # OCR
    txt_path = out_dir / f"page_{page_num:04d}"
    subprocess.run([TESSERACT, str(img_path), str(txt_path), 
                   '-l', 'chi_sim', '--psm', '6'], 
                   capture_output=True, text=True)
    
    # 读取结果
    if os.path.exists(str(txt_path) + '.txt'):
        with open(str(txt_path) + '.txt', 'r', encoding='utf-8', errors='ignore') as f:
            text = f.read()
        text = clean_text(text)
        # 清理临时文件
        os.remove(str(txt_path) + '.txt')
        os.remove(str(img_path))
        return text
    return ""

def convert_pdf(name, pdf_path, out_path):
    """转换整个PDF"""
    print(f"开始转换: {name}")
    doc = fitz.open(str(pdf_path))
    total = len(doc)
    print(f"总页数: {total}")
    
    all_text = []
    for i in range(total):
        if i % 50 == 0:
            print(f"  进度: {i}/{total} ({(i/total*100):.1f}%)")
        text = ocr_page(pdf_path, i, TMP_DIR)
        if text and len(text) > 10:
            all_text.append(text)
    
    doc.close()
    
    # 写入Markdown
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(f"# {name}\n\n> 来源: {Path(pdf_path).name}\n\n---\n\n")
        f.write('\n\n'.join(all_text))
    
    size = os.path.getsize(out_path) // 1024
    print(f"✅ 完成: {len(all_text)}/{total}页识别成功, {size}KB")
    return len(all_text)

if __name__ == "__main__":
    tasks = [
        ("反激开关电源全册", PDF_DIR / "反激开关电源全册.pdf", OUT_DIR / "反激开关电源.md"),
        ("LLC开关电源设计_上册", PDF_DIR / "LLC开关电源设计上册.pdf", OUT_DIR / "LLC开关电源设计_上册.md"),
        ("LLC开关电源设计_下册", PDF_DIR / "LLC开关电源设计下册.pdf", OUT_DIR / "LLC开关电源设计_下册.md"),
        ("精通开关电源设计", Path.home() / "重要备份/学习资料/开关电源/书/精通开关电源设计（中文版）.pdf", OUT_DIR / "精通开关电源设计.md"),
    ]
    
    for name, pdf, md in tasks:
        if Path(pdf).exists():
            convert_pdf(name, pdf, md)
        else:
            print(f"⚠️ 找不到: {pdf}")
