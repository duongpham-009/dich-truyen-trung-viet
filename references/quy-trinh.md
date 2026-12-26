# Quy trình làm việc

`<skill>` là thư mục chứa `SKILL.md`. Chạy lệnh từ thư mục làm việc của người dùng.

## A. Dịch mới

### A1. Thư mục

```
hop-raw/                    file raw người dùng đưa vào, không sửa, không xoá
du-an/<Tên>/
  raw/chuong_NNN.txt        raw đã tách chương, không sửa
  dich/chuong_NNN.txt       bản dịch
  beta/chuong_NNN.txt       bản nhuận sắc (nếu có làm beta)
  batches/                  manifest, ghi chú và bối cảnh từng batch
  RULESET.md                quy tắc riêng của bộ
  DOAN_DE_TRONG.md          danh sách đoạn để trống và chờ xác nhận tuổi, do lệnh tong-ket tạo
```

Người dùng đã có cách sắp xếp khác thì theo cách của họ. Raw và bản dịch thường có bản quyền: chỉ đưa lên repo riêng tư, và chỉ khi người dùng bảo.

### A2. Chuẩn bị

1. Tách chương: `python <skill>/scripts/tach_chuong.py "hop-raw/<file>.txt" --ten "<Tên Việt>"`.
   - Tự nhận UTF-8, UTF-16, GB18030, Big5. Raw được phép bắt đầu từ chương bất kỳ.
   - Số chương quay về 1 ở mỗi quyển: thêm `--danh-so-lai`.
   - Mỗi file là một chương: đưa nhiều file theo thứ tự và thêm `--moi-file-mot-chuong [--bat-dau N]`.
   - Đọc dòng `CẢNH BÁO` (thiếu số chương, có phiên ngoại nằm trong chương cuối…) và mở vài file để kiểm tra trước khi đi tiếp.
2. Tạo `RULESET.md` từ `templates/RULESET_MAU.md`: bảng tên, xưng hô, ngôi ba, kiểu ngoặc. Ghi rõ mục nào là đoán.
3. Chia batch: `python <skill>/scripts/chia_batch.py tao "du-an/<Tên>" --kich-thuoc 10`. Chương dài thì giảm số chương. Có raw mới, chạy lại `tao`: chương mới được nối thành batch mới, batch cũ giữ nguyên.

### A3. Dịch từng batch

1. `bat-dau --batch N` mở batch và tạo `CONTEXT.md`. Lệnh từ chối nếu batch trước chưa xong.
2. Đọc `RULESET.md`, `CONTEXT.md`, khoảng 40 đoạn cuối của chương trước.
3. Đọc trọn chương raw trước khi dịch: ai nói, ai nghe, điểm nhìn, thứ tự thời gian. Gặp cảnh nóng thì xác định tuổi mọi người tham gia theo `noi-dung-nhay-cam.md`: đủ 18 thì dịch đầy đủ, chưa rõ thì hỏi người dùng, dưới 18 thì để trống.
4. Dịch từng chương theo thứ tự vào `dich/chuong_NNN.txt`. Được gộp, tách đoạn; không được mất ý.
5. Đối chiếu nghĩa với raw từ đầu đến cuối: ai làm gì với ai, phủ định, điều kiện, số liệu, chủ thể bị lược, người nói. Vì không còn đếm đoạn để bắt sót ý, **bước đọc đối chiếu này là bắt buộc**.
6. Đọc lại riêng bản Việt như một độc giả và nhuận sắc. Câu nào có thể đã đổi nghĩa thì so lại raw.
7. `kiem --batch N`:
   - **LỖI** phải sửa: thiếu bản dịch, còn chữ Hán hoặc dấu câu CJK, dòng để trống sai mẫu, raw bị đổi.
   - **CẢNH BÁO** phải mở ra đọc lại: tỉ lệ độ dài lạ, số đoạn lệch nhiều, còn `[CHỜ CHỐT]` hoặc dòng chờ xác nhận tuổi. Có lý do chính đáng thì giữ và nêu trong báo cáo.
8. Viết ghi chú batch: tên mới, xưng hô, thuật ngữ, định dạng, quyết định đã chốt, điểm chưa chắc. Rồi `hoan-tat --batch N --ghi-chu <note.md>`.
9. Báo cáo theo mục E, rồi mới mở batch sau. Còn dòng chờ xác nhận tuổi thì hỏi ngay; trong lúc chờ vẫn được dịch tiếp phần khác. Người dùng trả lời xong thì quay lại dịch các đoạn đó và chạy lại `kiem`. Phát hiện quy tắc mới thì ghi vào ghi chú batch hiện tại; không tự sửa ngược bản đã chốt của batch trước mà nêu đề xuất.

Người dùng không nói số chương: dịch tuần tự cả file; dừng ở quyết định lớn cần họ chốt.

### A4. Kết thúc

`tong-ket` kiểm lại toàn bộ, tạo `DOAN_DE_TRONG.md` và in danh sách đoạn để trống, đoạn chờ xác nhận tuổi. Chép các danh sách đó vào câu trả lời cho người dùng.

## B. Beta / đối soát

- Đọc trọn raw và bản Việt, không chỉ xem các vị trí được liệt kê.
- Chép `dich/` sang `beta/` rồi sửa ở `beta/`, trừ khi người dùng bảo sửa thẳng. Kiểm bằng `kiem --lop beta`.
- Học sở thích của người dùng từ chỗ họ đã tự sửa: so bản trước với bản sau, rút quy tắc, ghi vào `RULESET.md`.
- Được viết lại câu, đổi trật tự vế, gộp, tách đoạn; không thêm, bớt tình tiết.
- Dòng `[Để trống – …]` giữ nguyên. Dòng `[Chờ xác nhận tuổi – …]` chỉ thay khi người dùng đã xác nhận.
- Cảnh nóng của người trưởng thành mà bản cũ cắt hoặc làm nhẹ: dịch bù cho đủ theo raw.
- Xong cả bộ: thêm mục "Quy ước chốt khi đối soát" vào `RULESET.md`.

## C. Audit (chỉ ghi lỗi, không sửa)

- Đọc mọi đoạn, chia lượt 40–60 đoạn để không bị cắt output. Không lấy mẫu, không chỉ tìm bằng từ khoá.
- Mỗi chương một file JSON:

```json
{"chapter": 21, "summary": "1–3 câu nhận xét chung.",
 "issues": [{"raw_seg": 40, "type": "meaning", "severity": "medium",
   "raw_quote": "cụm Hán trích raw", "vi_quote": "cụm Việt trích nguyên văn",
   "explanation": "raw nói gì, bản dịch sai ở đâu", "suggestion": "cụm thay cho vi_quote"}]}
```

- `type`: `meaning`, `omission`, `addition`, `speaker`, `pronoun`, `name_title`, `style`, `format`. Gộp hay tách đoạn không phải là lỗi.
- `severity`: `high` (sai cốt truyện, ngược ý, nhầm người nói), `medium` (sai cục bộ, sót chi tiết, lệch tên hoặc xưng hô), `low` (thiếu sắc thái, câu cứng).
- Tách riêng: lỗi thật, gợi ý văn phong, chưa chắc, lỗi raw. Không trích đoạn thuộc diện để trống.

## D. Giao việc cho subagent (nếu môi trường có và người dùng đồng ý)

- Agent con dùng model tầm trung; phiên chính dùng model mạnh hơn để rà và chốt chỗ khó. Không có subagent thì phiên chính tự làm theo cùng thứ tự.
- Dịch mới thì làm **tuần tự**, chương sau chỉ giao khi chương trước đã được rà, để không mất mạch và lệch xưng hô.
- Lệnh giao gồm: phạm vi chương; file quy tắc phải đọc, **gồm `noi-dung-nhay-cam.md`**; chương trước phải đọc; nơi đọc raw và nơi ghi; lệnh kiểm; danh sách file được sửa; mẫu báo cáo có mục `ĐOẠN ĐỂ TRỐNG` và `CHỜ XÁC NHẬN TUỔI`. Agent con không tự quyết tuổi; phiên chính hỏi người dùng.
- Chỗ khó: vẫn dịch phương án tốt nhất và ghi `CẦN CHỐT: chương/đoạn raw | bản dịch | phương án khác`. Thật sự chưa dịch được thì đặt `[CHỜ CHỐT]`.
- Phiên chính chạy lại kiểm tra, đọc chỗ cảnh báo, chốt, ghi quyết định vào `RULESET.md`, và chuyển nguyên danh sách đoạn để trống cho người dùng.

## E. Báo cáo

- `ĐOẠN ĐỂ TRỐNG:` chương và đoạn raw, tổng số; hoặc "không có".
- `CHỜ XÁC NHẬN TUỔI:` chương, đoạn raw, nhân vật và câu hỏi; hoặc "không có".
- Chương đã xong, kết quả `kiem`, cảnh báo giữ lại và lý do.
- `TÊN MỚI:`, `CẦN CHỐT:` (hoặc "không").
- Chỗ raw thiếu, lỗi chữ, quảng cáo đã bỏ.
- Beta: số đoạn đã sửa và 3–5 ví dụ trước/sau ở đoạn không nhạy cảm.
- Chỉ báo xong khi file đã lưu và kiểm tra không còn LỖI.
