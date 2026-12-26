#!/usr/bin/env python3
"""Tách raw thành <ra>/<Tên>/raw/chuong_NNN.txt. Không sửa file nguồn.

  python tach_chuong.py "hop-raw/truyen.txt" --ten "Tên Việt"
  python tach_chuong.py "hop-raw/truyen.txt" --danh-so-lai          # số chương quay về 1 ở mỗi quyển
  python tach_chuong.py a.txt b.txt --ten "Tên" --moi-file-mot-chuong --bat-dau 5

Nhận tiêu đề `第12章`, `第十二章`, `第12回/话`, `Chương 12`, `12. Tên`.
Được bắt đầu từ chương bất kỳ. Thiếu số chương thì cảnh báo, không dừng.
Không ghi đè: chương đã có mà nội dung khác thì dừng trước khi ghi bất cứ file nào.
"""
import argparse
import re
import sys
from pathlib import Path

LEAD = r'^[ \t　]*'
# (mẫu, có cho phép nhảy số không). Dạng "12. ..." dễ trùng danh sách trong truyện nên phải liên tục.
PATTERNS = [
    (re.compile(LEAD + r'第[ \t　]*([0-9]+|[零〇一二两三四五六七八九十百千]+)[ \t　]*[章回话話]', re.M), True),
    (re.compile(LEAD + r'Chương[ \t]+([0-9]+)\b', re.M | re.I), True),
    (re.compile(LEAD + r'([0-9]+)[.、．][ \t　]*\S', re.M), False),
]
MAX_GAP = 20
EXTRA = re.compile(LEAD + r'(?:番外|外传|后记|尾声|楔子|序章)[^\n]{0,40}$', re.M)
DIGITS = {c: n for n, c in enumerate('零一二三四五六七八九')}
DIGITS.update({'〇': 0, '两': 2})
UNITS = {'十': 10, '百': 100, '千': 1000}


def number(label):
    if label.isascii():
        return int(label)
    if not any(c in UNITS for c in label):  # 一二三 = 123
        return int(''.join(str(DIGITS[c]) for c in label))
    total = digit = 0
    for ch in label:
        if ch in UNITS:
            total += (digit or 1) * UNITS[ch]
            digit = 0
        else:
            digit = DIGITS[ch]
    return total + digit


def read_text(path):
    data = path.read_bytes()
    encodings = ['utf-16'] if data[:2] in (b'\xff\xfe', b'\xfe\xff') else ['utf-8-sig', 'gb18030', 'big5']
    for enc in encodings:
        try:
            text = data.decode(enc)
        except UnicodeDecodeError:
            continue
        if enc not in ('utf-8-sig', 'utf-16'):
            print(f'{path.name}: đọc theo bảng mã {enc}; mở thử một chương để chắc chữ không lỗi.')
        return text.replace('\r\n', '\n').replace('\r', '\n')
    sys.exit(f'Không đọc được bảng mã của {path}. Hãy lưu lại file dạng UTF-8.')


def find_heads(text, renumber):
    best = []
    for pat, gap_ok in PATTERNS:
        heads = []
        for m in pat.finditer(text):
            n = number(m.group(1))
            if renumber:
                heads.append((len(heads) + 1, m.start()))
            elif not heads or heads[-1][0] < n <= heads[-1][0] + (MAX_GAP if gap_ok else 1):
                heads.append((n, m.start()))
        if len(heads) > len(best):
            best = heads
    return best


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('nguon', nargs='+')
    ap.add_argument('--ten', help='tên truyện (mặc định: tên file, bỏ phần sau dấu _)')
    ap.add_argument('--ra', default='du-an', help='thư mục chứa các dự án (mặc định du-an)')
    ap.add_argument('--danh-so-lai', action='store_true', help='đánh số lại 1, 2, 3… theo thứ tự xuất hiện')
    ap.add_argument('--moi-file-mot-chuong', action='store_true')
    ap.add_argument('--bat-dau', type=int, default=1, help='số chương đầu khi dùng --moi-file-mot-chuong')
    a = ap.parse_args()

    files = [Path(p) for p in a.nguon]
    missing = [str(p) for p in files if not p.is_file()]
    if missing:
        sys.exit('Không thấy file: ' + ', '.join(missing))
    texts = [read_text(p) for p in files]
    head, chapters, warnings = '', [], []
    if a.moi_file_mot_chuong:
        chapters = [(a.bat_dau + i, t) for i, t in enumerate(texts)]
    else:
        text = '\n'.join(texts)
        heads = find_heads(text, a.danh_so_lai)
        if not heads:
            sys.exit('Không nhận ra tiêu đề chương. Raw chỉ có một chương thì dùng --moi-file-mot-chuong --bat-dau N.')
        head = text[:heads[0][1]].strip()
        ends = [pos for _, pos in heads[1:]] + [len(text)]
        chapters = [(n, text[pos:end]) for (n, pos), end in zip(heads, ends)]
        gaps = [f'{x}→{y}' for (x, _), (y, _) in zip(heads, heads[1:]) if y != x + 1]
        if gaps:
            warnings.append('số chương nhảy cóc: ' + ', '.join(gaps))
        for n, body in chapters:
            if EXTRA.search(body.split('\n', 1)[-1]):
                warnings.append(f'chương {n} có dòng giống tiêu đề phiên ngoại/hậu ký; xem có cần tách riêng không')
        sizes = sorted(len(b) for _, b in chapters)
        mid = sizes[len(sizes) // 2]
        odd = [n for n, b in chapters if len(b) > 4 * mid or len(b) < mid / 5]
        if odd:
            warnings.append(f'độ dài lạ ở chương {odd[:12]}; có thể tách sai hoặc sót tiêu đề')

    name = a.ten or files[0].stem.split('_')[0].strip()
    out = Path(a.ra) / name / 'raw'
    todo = []
    for n, body in chapters:
        f = out / f'chuong_{n:03}.txt'
        data = body.strip('\n') + '\n'
        if not f.exists():
            todo.append((f, data))
        elif f.read_text(encoding='utf-8') != data:
            sys.exit(f'{f} đã có và khác nội dung; chưa ghi file nào.')
    out.mkdir(parents=True, exist_ok=True)
    for f, data in todo:
        f.write_bytes(data.encode('utf-8'))
    if head:
        intro = out.parent / 'gioi_thieu_raw.txt'
        if not intro.exists():
            intro.write_bytes((head + '\n').encode('utf-8'))
            print(f'Phần trước chương đầu lưu ở {intro}')
        elif intro.read_text(encoding='utf-8') != head + '\n':
            warnings.append(f'phần trước chương đầu khác với {intro} đã có; không ghi đè, hãy xem lại trong file nguồn')
    print(f'{name}: {len(chapters)} chương ({chapters[0][0]}–{chapters[-1][0]}) → {out} '
          f'(mới {len(todo)}, giữ {len(chapters) - len(todo)})')
    for w in warnings:
        print('CẢNH BÁO: ' + w)


if __name__ == '__main__':
    main()
