"""
解压 GBK 编码的 zip 文件到指定目录，自动修正乱码文件名。
用法: python3 extract_zip_gbk.py <zip_path> <out_dir>
"""
import sys
import zipfile
from pathlib import Path

# cp437 -> gbk 修正，macOS/Windows zip 默认 cp437，但中文是 GBK
def fix_name(raw: bytes) -> str:
    try:
        return raw.decode('gbk')
    except Exception:
        try:
            return raw.decode('utf-8')
        except Exception:
            return raw.decode('cp437', errors='replace')

def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    zpath = Path(sys.argv[1])
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    print(f"[extract] {zpath} -> {out}")
    fixed_names = 0
    total = 0
    with zipfile.ZipFile(zpath, 'r') as zf:
        for info in zf.infolist():
            total += 1
            raw = info.filename.encode('cp437', errors='replace') if isinstance(info.filename, str) else info.filename
            name = fix_name(raw)
            # 兼容 flag 11 标记 UTF-8
            if info.flag_bits & 0x800:
                name = info.filename
            if name != info.filename:
                fixed_names += 1
            tgt = out / name
            if info.is_dir():
                tgt.mkdir(parents=True, exist_ok=True)
                continue
            tgt.parent.mkdir(parents=True, exist_ok=True)
            with zf.open(info) as src, open(tgt, 'wb') as dst:
                while True:
                    chunk = src.read(1 << 20)
                    if not chunk: break
                    dst.write(chunk)
    print(f"[done] {total} entries, {fixed_names} filenames fixed (GBK)")

if __name__ == "__main__":
    main()
