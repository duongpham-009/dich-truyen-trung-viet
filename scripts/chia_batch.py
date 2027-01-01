#!/usr/bin/env python3
"""Duyệt hồ sơ nhân vật, chia batch tuần tự, kiểm bản dịch, liệt kê đoạn chưa dịch.

  python chia_batch.py ho-so    <du-an/Tên>                      # tạo HO_SO.md; chạy lại để kiểm
  python chia_batch.py chot-ho-so <du-an/Tên> --xac-nhan "<nguyên văn câu người dùng đồng ý>"
  python chia_batch.py tao      <du-an/Tên> [--kich-thuoc 10]
  python chia_batch.py bat-dau  <du-an/Tên> --batch 1
  python chia_batch.py danh-so  <du-an/Tên> --chuong 12          # in raw kèm số đoạn
  python chia_batch.py kiem     <du-an/Tên> [--batch 1] [--lop dich]
  python chia_batch.py hoan-tat <du-an/Tên> --batch 1 --ghi-chu note.md
  python chia_batch.py tong-ket <du-an/Tên> [--lop dich]
  python chia_batch.py cap-nhat-raw <du-an/Tên> --chuong 12      # chỉ khi người dùng tự thay raw

tao và bat-dau chỉ chạy khi người dùng đã duyệt HO_SO.md.
Công cụ không bao giờ sửa raw hay bản dịch. Số đoạn bản dịch được phép khác raw.
"""
import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

HAN = re.compile(r'[㐀-䶿一-鿿]')
CJK = re.compile(r'[，。！？；：、「」『』《》【】（）]|——')
CHAPTER = re.compile(r'chuong_0*(\d+)\.txt$', re.I)
MARK = re.compile(r'^\[(Để trống|Chờ xác nhận tuổi) [–-] raw chương (\d+), đoạn (\d+)(?:[–-](\d+))?: (.+?)\.?\]$')
MARK_LIKE = re.compile(r'\[\s*(để trống|chờ xác nhận tuổi)', re.I)
ASK = 'Chờ xác nhận tuổi'
EDGE = ' \t\r　\ufeff'
MANIFEST = 'batches/manifest.json'
REPORT = 'DOAN_DE_TRONG.md'
PROFILE = 'HO_SO.md'
APPROVAL = 'HO_SO.duyet.json'
SECTIONS = ['Nhật ký đọc raw', 'Dòng thời gian', 'Bảng nhân vật', 'Bảng quan hệ và xưng hô',
            'Thuật ngữ', 'Cần người dùng chốt']
MISMATCH = 'lệch có chủ ý'


def now():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def fail(msg):
    sys.exit('LỖI: ' + msg)


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((text.rstrip() + '\n').encode('utf-8'))


def paragraphs(path):
    """[(số dòng trong file, nội dung)]; đoạn = dòng khác rỗng, chỉ số bắt đầu từ 0."""
    lines = path.read_text(encoding='utf-8-sig').split('\n')
    return [(i, s.strip(EDGE)) for i, s in enumerate(lines, 1) if s.strip(EDGE)]


def digest(path):
    return hashlib.sha256(path.read_bytes().replace(b'\r\n', b'\n')).hexdigest()


def chapters_in(folder):
    out = {}
    for p in folder.glob('chuong_*.txt'):
        m = CHAPTER.fullmatch(p.name)
        if m:
            no = int(m.group(1))
            if no in out:
                fail(f'chương {no} có hai file: {out[no].name}, {p.name}')
            out[no] = p
    return out


def load(root):
    path = root / MANIFEST
    if not path.is_file():
        fail(f'chưa có {path}; chạy lệnh tao trước')
    try:
        return json.loads(path.read_text(encoding='utf-8-sig'))
    except ValueError as e:
        fail(f'manifest hỏng: {path} ({e})')


def save(root, manifest):
    write(root / MANIFEST, json.dumps(manifest, ensure_ascii=False, indent=2))


def get_batch(manifest, number):
    for b in manifest['batches']:
        if b['id'] == number:
            return b
    fail(f'không có batch {number}')


def folder(root, batch):
    return root / 'batches' / f"batch_{batch['id']:03d}"


def fmt_range(a, b):
    return f'{a}' if a == b else f'{a}–{b}'


def table(section):
    rows = [[c.strip() for c in s.strip().strip('|').split('|')]
            for s in section.splitlines() if s.strip().startswith('|')]
    return [r for r in rows[1:] if not all(re.fullmatch(r':?-+:?', c) for c in r)]


def address_pair(cell):
    """'tôi – cậu' → ('tôi', 'cậu')"""
    m = re.match(r'(.+?)\s+[–-]\s+([^,;(]+)', cell)
    return (m.group(1).strip().lower(), m.group(2).strip().lower()) if m else None


def check_relation(r):
    where = f"bảng quan hệ, '{' / '.join(r[:2])}'"
    if len(r) != 7 or not all(r):
        return [f'{where}: phải đủ 7 cột, không để trống']
    out = []
    if not re.search(r'ch\s*\d+', r[6]):
        out.append(f'{where}: bằng chứng thiếu số chương')
    pair = [x.strip() for x in r[0].split('↔')]
    ab, ba = address_pair(r[3]), address_pair(r[4])
    if len(pair) != 2 or not ab or not ba:
        return out + [f"{where}: cặp ghi 'A ↔ B', xưng hô ghi 'xưng – gọi'"]
    older = r[2].split('(')[0].strip().lower()
    if older not in [x.lower() for x in pair] + ['bằng tuổi', 'không rõ']:
        out.append(f"{where}: cột 'Ai lớn tuổi hơn' ghi đúng tên một người trong cặp, 'bằng tuổi' hoặc 'không rõ'")
    if MISMATCH in r[6].lower():
        return out
    if any(set(x) in ({'anh', 'em'}, {'chị', 'em'}) for x in (ab, ba)) and ab != ba[::-1]:
        out.append(f'{where}: hai chiều không khớp ({r[3]} / {r[4]})')
    for old, young, by_old, by_young in ((*pair, ab, ba), (*pair[::-1], ba, ab)):
        if older == old.lower() and {by_young[0], by_old[1]} & {'anh', 'chị'}:
            out.append(f"{where}: {old} lớn tuổi hơn mà {young} lại được gọi 'anh' hoặc 'chị'")
    return out


def check_profile(root):
    path = root / PROFILE
    if not path.is_file():
        return [f'chưa có {path}; chạy lệnh ho-so']
    text = path.read_text(encoding='utf-8-sig')
    found = dict(re.findall(r'^## (?:\d+\. )?(.+?)[ \t]*\n(.*?)(?=^## |\Z)', text, re.M | re.S))
    out = [f'thiếu mục hoặc mục trống: {s}' for s in SECTIONS if not re.search(r'^\s*[-|]', found.get(s, ''), re.M)]
    if re.search(r'<[^>\n]+>', text):
        out.append('còn chỗ mẫu trong ngoặc nhọn chưa điền')
    read = set()
    for a, b, note in re.findall(r'^- ch\s*(\d+)(?:\s*[-–]\s*(\d+))?\s*:[ \t]*(.*)$', found.get(SECTIONS[0], ''), re.M):
        a, b = int(a), int(b or a)
        if b - a + 1 > 10:
            out.append(f'nhật ký ch {fmt_range(a, b)}: quá 10 chương một dòng')
        if len(note.strip()) < 15:
            out.append(f'nhật ký ch {fmt_range(a, b)}: ghi quá sơ sài')
        read |= set(range(a, b + 1))
    missing = sorted(set(chapters_in(root / 'raw')) - read)
    if missing:
        out.append(f'nhật ký chưa ghi {len(missing)} chương raw: {missing[:12]}')
    people, relations = table(found.get('Bảng nhân vật', '')), table(found.get('Bảng quan hệ và xưng hô', ''))
    if not people:
        out.append('bảng nhân vật trống')
    for r in people:
        if len(r) != 7 or not all(r):
            out.append(f"bảng nhân vật, dòng '{r[0]}': phải đủ 7 cột, không để trống")
        elif not re.search(r'không rõ|người dùng xác nhận|ch\s*\d+', r[4], re.I):
            out.append(f"bảng nhân vật, '{r[1]}': tuổi thiếu căn cứ (số chương, hoặc 'không rõ')")
    if not relations:
        out.append('bảng quan hệ trống')
    for r in relations:
        out += check_relation(r)
    if 'CHỜ CHỐT' in found.get('Cần người dùng chốt', ''):
        out.append('còn mục CHỜ CHỐT chưa có câu trả lời của người dùng')
    return out


def require_approval(root):
    path = root / APPROVAL
    log = json.loads(path.read_text(encoding='utf-8-sig'))['lan_duyet'] if path.is_file() else []
    if not log:
        fail(f'người dùng chưa duyệt {PROFILE}: đọc hết raw, lập hồ sơ (lệnh ho-so), gửi duyệt rồi chạy chot-ho-so')
    if not (root / PROFILE).is_file() or log[-1]['sha256'] != digest(root / PROFILE):
        fail(f'{PROFILE} đã đổi hoặc mất sau khi duyệt: gửi người dùng xem phần đổi rồi chạy lại chot-ho-so')


def check_chapter(no, raw_path, vi_path, sha):
    """Trả về (lỗi, cảnh báo, [(đoạn đầu, đoạn cuối, dòng đầu, dòng cuối, loại, lý do)])."""
    errors, warns, blanks = [], [], []
    if raw_path is None:
        return [f'chương {no}: raw bị mất'], warns, blanks
    if digest(raw_path) != sha:
        errors.append(f'chương {no}: raw đã bị thay đổi so với lúc chia batch')
    if vi_path is None:
        return errors + [f'chương {no}: chưa có bản dịch'], warns, blanks
    raw, vi = paragraphs(raw_path), [s for _, s in paragraphs(vi_path)]
    if not vi:
        return errors + [f'chương {no}: bản dịch trống'], warns, blanks

    covered, body = set(), []
    for i, s in enumerate(vi):
        if not MARK_LIKE.search(s):
            body.append((i, s))
            continue
        m = MARK.match(s)
        if not m:
            errors.append(f'chương {no}: dòng đánh dấu sai mẫu ở đoạn dịch {i}')
            continue
        chap, a = int(m.group(2)), int(m.group(3))
        b = int(m.group(4) or a)
        span = set(range(a, b + 1))
        if chap != no:
            errors.append(f'chương {no}: dòng đánh dấu ghi nhầm thành chương {chap}')
        elif a > b or b >= len(raw):
            errors.append(f'chương {no}: đoạn đánh dấu {fmt_range(a, b)} nằm ngoài raw (0–{len(raw) - 1})')
        elif span & covered:
            errors.append(f'chương {no}: đoạn đánh dấu {fmt_range(a, b)} bị trùng')
        else:
            covered |= span
            blanks.append((a, b, raw[a][0], raw[b][0], m.group(1), m.group(5)))

    han = [i for i, s in body if HAN.search(s)]
    cjk = [i for i, s in body if CJK.search(s)]
    wait = [i for i, s in body if '[CHỜ CHỐT]' in s]
    if han:
        errors.append(f'chương {no}: còn chữ Hán ở đoạn dịch {han[:8]}')
    if cjk:
        errors.append(f'chương {no}: còn dấu câu CJK hoặc —— ở đoạn dịch {cjk[:8]}')
    if wait:
        warns.append(f'chương {no}: còn [CHỜ CHỐT] ở đoạn dịch {wait[:8]}')

    # Phần để trống không tính vào tỉ lệ, để không bị hiểu nhầm là sót ý.
    left = [s for i, (_, s) in enumerate(raw) if i not in covered]
    han_count = sum(len(HAN.findall(s)) for s in left)
    if han_count >= 30:
        ratio = sum(len(s) for _, s in body) / han_count
        if not 2.4 <= ratio <= 5.2:
            hint = 'có thể sót ý' if ratio < 2.4 else 'có thể thêm ý'
            warns.append(f'chương {no}: tỉ lệ độ dài {ratio:.2f} (thường 2.8–4.5), {hint}')
    if len(left) >= 10 and not 0.5 <= len(body) / len(left) <= 2:
        warns.append(f'chương {no}: số đoạn lệch nhiều, raw {len(left)} / dịch {len(body)}')
    return errors, warns, blanks


def check(root, manifest, numbers, layer):
    raw, vi = chapters_in(root / 'raw'), chapters_in(root / layer)
    errors, warns, blanks = [], [], {}
    for no in numbers:
        e, w, b = check_chapter(no, raw.get(no), vi.get(no), manifest['raw_sha256'][str(no)])
        errors += e
        warns += w
        if b:
            blanks[no] = sorted(b)
    return errors, warns, blanks


def list_marks(title, reason, blanks, kind, with_note):
    picked = {no: [x for x in items if x[4] == kind] for no, items in sorted(blanks.items())}
    picked = {no: items for no, items in picked.items() if items}
    if not picked:
        return [f'{title}: không có.']
    total = sum(x[1] - x[0] + 1 for items in picked.values() for x in items)
    out = [f'{title}: {total} đoạn raw, {len(picked)} chương. {reason}']
    for no, items in picked.items():
        out.append(f'- Chương {no}: ' + '; '.join(
            f'đoạn {fmt_range(a, b)} (dòng {fmt_range(la, lb)} trong raw)' + (f', {note}' if with_note else '')
            for a, b, la, lb, _, note in items))
    return out


def blank_summary(blanks):
    return list_marks('ĐOẠN ĐỂ TRỐNG', 'Không dịch vì có nội dung nhạy cảm liên quan trẻ em; raw vẫn giữ nguyên.',
                      blanks, 'Để trống', False) + [''] + \
        list_marks('CHỜ XÁC NHẬN TUỔI', 'Cần người dùng cho biết tuổi nhân vật trước khi dịch.', blanks, ASK, True)


def show(errors, warns, blanks):
    for w in warns:
        print('CẢNH BÁO: ' + w)
    print('\n'.join(blank_summary(blanks)))
    if blanks:
        print('→ PHẢI báo các danh sách này cho người dùng trong câu trả lời; đoạn chờ xác nhận tuổi thì phải hỏi.')
    if errors:
        print('\n'.join('LỖI: ' + e for e in errors))
        sys.exit(1)


def cmd_ho_so(a):
    root = Path(a.du_an)
    if not chapters_in(root / 'raw'):
        fail(f'không có raw/chuong_NNN.txt trong {root}')
    path = root / PROFILE
    if not path.exists():
        sample = Path(__file__).resolve().parent.parent / 'templates' / 'HO_SO_MAU.md'
        write(path, sample.read_text(encoding='utf-8-sig').replace('<Tên truyện>', root.resolve().name))
        print(f'Đã tạo {path}. Đọc hết raw rồi điền; chưa được dịch.')
        return
    problems = check_profile(root)
    if problems:
        print('\n'.join('- ' + x for x in problems))
        fail('hồ sơ chưa đủ')
    print('HỒ SƠ: ĐỦ. Gửi người dùng duyệt; có trả lời mới chạy chot-ho-so.')


def cmd_chot_ho_so(a):
    root = Path(a.du_an)
    problems = check_profile(root)
    if problems:
        print('\n'.join('- ' + x for x in problems))
        fail('hồ sơ chưa đủ, chưa thể chốt')
    if not a.xac_nhan.strip():
        fail('--xac-nhan phải là nguyên văn câu người dùng đồng ý')
    path = root / APPROVAL
    log = json.loads(path.read_text(encoding='utf-8-sig'))['lan_duyet'] if path.is_file() else []
    log.append({'sha256': digest(root / PROFILE), 'luc': now(), 'xac_nhan': a.xac_nhan.strip()})
    write(path, json.dumps({'lan_duyet': log}, ensure_ascii=False, indent=2))
    print('Đã chốt hồ sơ. Được phép chia batch và dịch.')


def cmd_tao(a):
    root = Path(a.du_an)
    raw = chapters_in(root / 'raw')
    if not raw:
        fail(f'không có raw/chuong_NNN.txt trong {root}')
    if a.kich_thuoc < 1:
        fail('--kich-thuoc phải lớn hơn 0')
    if (root / MANIFEST).exists():
        manifest = load(root)
    else:
        manifest = {'version': 1, 'project': root.resolve().name, 'created': now(), 'raw_sha256': {}, 'batches': []}
    new = [n for n in sorted(raw) if str(n) not in manifest['raw_sha256']]
    if not new:
        print('Không có chương mới; manifest giữ nguyên.')
        return
    require_approval(root)
    problems = check_profile(root)  # raw gửi thêm sau khi duyệt thì nhật ký còn thiếu chương
    if problems:
        print('\n'.join('- ' + x for x in problems))
        fail('hồ sơ chưa theo kịp raw: đọc chương mới, bổ sung hồ sơ rồi gửi người dùng duyệt lại')
    first = len(manifest['batches']) + 1
    for i in range(0, len(new), a.kich_thuoc):
        manifest['batches'].append(
            {'id': len(manifest['batches']) + 1, 'chapters': new[i:i + a.kich_thuoc], 'status': 'pending'})
    for n in new:
        manifest['raw_sha256'][str(n)] = digest(raw[n])
    save(root, manifest)
    print(f"Đã chia {len(new)} chương vào batch {fmt_range(first, len(manifest['batches']))}.")


def cmd_bat_dau(a):
    root = Path(a.du_an)
    manifest = load(root)
    cur = get_batch(manifest, a.batch)
    if cur['status'] == 'done':
        print(f'Batch {a.batch} đã xong, không mở lại.')
        return
    prior = [b for b in manifest['batches'] if b['id'] < a.batch]
    unfinished = [b['id'] for b in prior if b['status'] != 'done']
    if unfinished:
        fail(f'batch trước chưa xong: {unfinished}')
    require_approval(root)
    profile = re.sub(r'^#', '###', (root / PROFILE).read_text(encoding='utf-8-sig').strip(), flags=re.M)
    parts = [f'# Bối cảnh cho batch {a.batch:03d}\n\n'
             'Tên, tuổi, quan hệ, xưng hô theo hồ sơ dưới đây; ghi chú batch không được đổi hồ sơ. '
             'Các mục khác mâu thuẫn thì ghi chú sau thắng ghi chú trước.',
             '## Hồ sơ người dùng đã duyệt\n\n' + profile]
    for b in prior:
        note = folder(root, b) / 'NOTES.md'
        if not note.is_file():
            fail(f"batch {b['id']} thiếu NOTES.md")
        parts.append(f"## Ghi chú batch {b['id']:03d}\n\n" + note.read_text(encoding='utf-8-sig').strip())
    context = folder(root, cur) / 'CONTEXT.md'
    write(context, '\n\n'.join(parts))
    cur['status'] = 'in_progress'
    cur.setdefault('started', now())
    save(root, manifest)
    print(f"Batch {a.batch}: chương {', '.join(map(str, cur['chapters']))}")
    print(f"Đọc trước: {context}\nGhi bản dịch vào: {root / 'dich'}")


def cmd_danh_so(a):
    path = chapters_in(Path(a.du_an) / 'raw').get(a.chuong)
    if path is None:
        fail(f'không có raw chương {a.chuong}')
    for i, (_, s) in enumerate(paragraphs(path)):
        print(f'{i}\t{s}')


def cmd_kiem(a):
    root = Path(a.du_an)
    manifest = load(root)
    batches = manifest['batches'] if a.batch is None else [get_batch(manifest, a.batch)]
    numbers = [n for b in batches for n in b['chapters']]
    show(*check(root, manifest, numbers, a.lop))
    print(f'KIỂM MÁY: ĐẠT ({len(numbers)} chương). Vẫn phải tự đối chiếu nghĩa với raw.')


def cmd_hoan_tat(a):
    root = Path(a.du_an)
    manifest = load(root)
    batch = get_batch(manifest, a.batch)
    if batch['status'] != 'in_progress':
        fail(f'batch {a.batch} chưa được mở bằng bat-dau hoặc đã xong')
    note = Path(a.ghi_chu)
    text = note.read_text(encoding='utf-8-sig').strip() if note.is_file() else ''
    if not text:
        fail(f'file ghi chú trống hoặc không có: {note}')
    errors, warns, blanks = check(root, manifest, batch['chapters'], 'dich')
    show(errors, warns, blanks)
    write(folder(root, batch) / 'NOTES.md', text)
    batch.update(status='done', completed=now(), warnings=warns)
    save(root, manifest)
    print(f'Batch {a.batch}: đã chốt.')


def cmd_tong_ket(a):
    root = Path(a.du_an)
    manifest = load(root)
    numbers = sorted(n for b in manifest['batches'] for n in b['chapters'])
    pending = [b['id'] for b in manifest['batches'] if b['status'] != 'done']
    if pending:
        print(f'CẢNH BÁO: batch chưa xong: {pending}; chỉ tổng kết các chương đã có bản dịch.')
        have = chapters_in(root / a.lop)
        numbers = [n for n in numbers if n in have]
    errors, warns, blanks = check(root, manifest, numbers, a.lop)
    write(root / REPORT, '# Đoạn chưa dịch\n\n' + '\n'.join(blank_summary(blanks)))
    print(f'Đã ghi {root / REPORT}')
    show(errors, warns, blanks)
    print(f'TỔNG KẾT: {len(numbers)} chương đạt kiểm máy.')


def cmd_cap_nhat_raw(a):
    root = Path(a.du_an)
    manifest = load(root)
    path = chapters_in(root / 'raw').get(a.chuong)
    if path is None or str(a.chuong) not in manifest['raw_sha256']:
        fail(f'chương {a.chuong} không có trong raw hoặc manifest')
    manifest['raw_sha256'][str(a.chuong)] = digest(path)
    save(root, manifest)
    print(f'Đã ghi nhận raw mới của chương {a.chuong}. Đối chiếu lại bản dịch và số đoạn để trống của chương này.')


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)

    def command(name, fn):
        p = sub.add_parser(name)
        p.add_argument('du_an')
        p.set_defaults(fn=fn)
        return p

    command('ho-so', cmd_ho_so)
    command('chot-ho-so', cmd_chot_ho_so).add_argument('--xac-nhan', required=True)
    command('tao', cmd_tao).add_argument('--kich-thuoc', type=int, default=10)
    command('bat-dau', cmd_bat_dau).add_argument('--batch', type=int, required=True)
    command('danh-so', cmd_danh_so).add_argument('--chuong', type=int, required=True)
    p = command('kiem', cmd_kiem)
    p.add_argument('--batch', type=int)
    p.add_argument('--lop', default='dich')
    p = command('hoan-tat', cmd_hoan_tat)
    p.add_argument('--batch', type=int, required=True)
    p.add_argument('--ghi-chu', required=True)
    command('tong-ket', cmd_tong_ket).add_argument('--lop', default='dich')
    command('cap-nhat-raw', cmd_cap_nhat_raw).add_argument('--chuong', type=int, required=True)
    a = ap.parse_args()
    a.fn(a)


if __name__ == '__main__':
    main()
