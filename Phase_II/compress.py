# ===============================
# compress_dataset.py
# ===============================
import os
import shutil
import gzip
import lzma
from zipfile import ZipFile, ZIP_DEFLATED

INPUT_CSV = "final_dataset.csv"          # source file to compress

DO_GZIP = True                           # write final_dataset.csv.gz
DO_ZIP  = False                          # write final_dataset.zip
DO_XZ   = False                          # write final_dataset.csv.xz (slowest, smallest)

# Optional: split the .gz output into chunks (e.g., 100 MB) for easier upload
SPLIT_AFTER_GZIP = False
SPLIT_CHUNK_MB   = 100

# Compression levels: higher = smaller but slower
GZIP_LEVEL = 6        # 1..9 (6 is a good default)
ZIP_LEVEL  = 9        # 0..9
XZ_PRESET  = 6        # 0..9 (or 0..9 + e.g., lzma.PRESET_EXTREME)


# ---------- HELPERS ----------
def _fmt_mb(b): return f"{b/1024/1024:.2f} MB"

def _report(src_path, out_path):
    src = os.path.getsize(src_path)
    dst = os.path.getsize(out_path)
    ratio = (dst / src) if src else 0
    print(f"[OK] {out_path}  ({_fmt_mb(dst)}; ratio {ratio:.3f} of original {_fmt_mb(src)})")

def gzip_file(src_path, dst_path, level=6, chunk_size=1024*1024):
    with open(src_path, "rb") as f_in, gzip.open(dst_path, "wb", compresslevel=level) as f_out:
        shutil.copyfileobj(f_in, f_out, length=chunk_size)

def zip_file(src_path, dst_path, level=9):
    with ZipFile(dst_path, mode="w", compression=ZIP_DEFLATED, compresslevel=level) as zf:
        zf.write(src_path, arcname=os.path.basename(src_path))

def xz_file(src_path, dst_path, preset=6, chunk_size=1024*1024):
    with open(src_path, "rb") as f_in, lzma.open(dst_path, "wb", preset=preset) as f_out:
        shutil.copyfileobj(f_in, f_out, length=chunk_size)

def split_file(path, chunk_mb=100):
    size = os.path.getsize(path)
    chunk_size = chunk_mb * 1024 * 1024
    base = os.path.basename(path)
    part = 1
    with open(path, "rb") as f:
        while True:
            data = f.read(chunk_size)
            if not data:
                break
            out_name = f"{base}.part{part:03d}"
            with open(out_name, "wb") as out:
                out.write(data)
            print(f"[SPLIT] Wrote {out_name} ({_fmt_mb(len(data))})")
            part += 1
    print(f"[SPLIT] {base} -> {part-1} parts (chunk ~{chunk_mb} MB each).")

# ---------- RUN ----------
if __name__ == "__main__":
    if not os.path.exists(INPUT_CSV):
        raise FileNotFoundError(f"{INPUT_CSV} not found")

    print(f"[START] Compressing {INPUT_CSV} ({_fmt_mb(os.path.getsize(INPUT_CSV))})")

    if DO_GZIP:
        gz_path = INPUT_CSV + ".gz"
        gzip_file(INPUT_CSV, gz_path, level=GZIP_LEVEL)
        _report(INPUT_CSV, gz_path)
        if SPLIT_AFTER_GZIP:
            split_file(gz_path, chunk_mb=SPLIT_CHUNK_MB)

    if DO_ZIP:
        zip_path = os.path.splitext(INPUT_CSV)[0] + ".zip"
        zip_file(INPUT_CSV, zip_path, level=ZIP_LEVEL)
        _report(INPUT_CSV, zip_path)

    if DO_XZ:
        xz_path = INPUT_CSV + ".xz"
        xz_file(INPUT_CSV, xz_path, preset=XZ_PRESET)
        _report(INPUT_CSV, xz_path)

    print("[DONE]")
